// Static AST and type-checked audit for WBC-DET-1 and WBC-DET-2.
package main

import (
	"crypto/sha256"
	"encoding/json"
	"fmt"
	"go/ast"
	"go/importer"
	"go/parser"
	"go/token"
	"go/types"
	"io"
	"os"
	"path/filepath"
	"reflect"
	"sort"
	"strconv"
	"strings"
)

type pkg struct {
	Dir, ImportPath, Name, Export, ForTest       string
	GoFiles, CgoFiles, TestGoFiles, XTestGoFiles []string
	DepOnly                                      bool
}

type diagnostic struct {
	Code      string   `json:"code"`
	Level     string   `json:"level"`
	Message   string   `json:"message"`
	Locations []string `json:"locations"`
	RuleIDs   []string `json:"rule_ids"`
}

type report struct {
	Diagnostics []diagnostic `json:"diagnostics"`
	Gaps        []string     `json:"gaps"`
}

type fieldKey struct {
	pkgPath    string
	structName string
	fieldName  string
}

func (k fieldKey) label() string {
	return k.structName + "." + k.fieldName
}

type fieldMeta struct {
	allowExternal bool
	serExcluded   bool
	exported      bool
}

type dropSite struct {
	pkgPath string
	loc     string
}

type auditor struct {
	root       string
	goarch     string
	set        *token.FileSet
	allPkgs    map[string]*pkg
	modulePkgs map[string]*pkg

	fields            map[fieldKey]*fieldMeta
	deserializedTypes map[string]bool // pkgPath + "." + structName
	prodCondReads     map[fieldKey][]string
	prodWrites        map[fieldKey][]string
	testWrites        map[fieldKey][]string

	overflowTestedPkgs map[string]bool
	pendingDrops       []dropSite
	diagnostics        []diagnostic
	gaps               []string
}

func newAuditor(root, goarch string) *auditor {
	return &auditor{
		root:               root,
		goarch:             goarch,
		set:                token.NewFileSet(),
		allPkgs:            map[string]*pkg{},
		modulePkgs:         map[string]*pkg{},
		fields:             map[fieldKey]*fieldMeta{},
		deserializedTypes:  map[string]bool{},
		prodCondReads:      map[fieldKey][]string{},
		prodWrites:         map[fieldKey][]string{},
		testWrites:         map[fieldKey][]string{},
		overflowTestedPkgs: map[string]bool{},
	}
}

func (a *auditor) relPos(pos token.Pos) string {
	p := a.set.PositionFor(pos, false)
	if p.Filename == "" {
		return ""
	}
	rel, err := filepath.Rel(a.root, p.Filename)
	if err != nil {
		rel = p.Filename
	}
	return fmt.Sprintf("%s:%d:%d", filepath.ToSlash(rel), p.Line, p.Column)
}

func (a *auditor) readInventory(path, checksum string) error {
	input, err := os.Open(path)
	if err != nil {
		return err
	}
	defer input.Close()
	hash := sha256.New()
	decoder := json.NewDecoder(io.TeeReader(input, hash))
	for {
		var p pkg
		err := decoder.Decode(&p)
		if err == io.EOF {
			break
		}
		if err != nil {
			return err
		}
		a.allPkgs[p.ImportPath] = &p
		generatedMain := p.Name == "main" && len(p.GoFiles) == 1 && filepath.IsAbs(p.GoFiles[0])
		if generatedMain {
			continue
		}
		if p.ForTest != "" {
			continue
		}
		if !p.DepOnly {
			a.modulePkgs[p.ImportPath] = &p
		}
	}
	if fmt.Sprintf("%x", hash.Sum(nil)) != checksum {
		return fmt.Errorf("Go package inventory differs from the recorded selection digest")
	}
	return nil
}

func (a *auditor) makeImporter(forTest string) types.Importer {
	return importer.ForCompiler(a.set, "gc", func(path string) (io.ReadCloser, error) {
		if forTest != "" {
			if tp := a.allPkgs[path+" ["+forTest+".test]"]; tp != nil && tp.Export != "" {
				return os.Open(tp.Export)
			}
		}
		p := a.allPkgs[path]
		if p == nil || p.Export == "" {
			return nil, fmt.Errorf("missing export data for %s", path)
		}
		return os.Open(p.Export)
	})
}

func (a *auditor) parseFiles(dir string, names []string) ([]*ast.File, error) {
	files := make([]*ast.File, 0, len(names))
	for _, name := range names {
		f, err := parser.ParseFile(a.set, filepath.Join(dir, name), nil, parser.ParseComments)
		if err != nil {
			return nil, err
		}
		files = append(files, f)
	}
	return files, nil
}

func (a *auditor) typeCheck(importPath string, files []*ast.File, forTest string) (*types.Info, error) {
	sizes := types.SizesFor("gc", a.goarch)
	if sizes == nil {
		return nil, fmt.Errorf("cannot resolve type sizes for target %s", a.goarch)
	}
	info := &types.Info{
		Types:      map[ast.Expr]types.TypeAndValue{},
		Defs:       map[*ast.Ident]types.Object{},
		Uses:       map[*ast.Ident]types.Object{},
		Selections: map[*ast.SelectorExpr]*types.Selection{},
	}
	cfg := types.Config{
		Sizes:    sizes,
		Importer: a.makeImporter(forTest),
	}
	_, err := cfg.Check(importPath, a.set, files, info)
	return info, err
}

func hasAllowComment(groups []*ast.CommentGroup, tokenText string) bool {
	for _, g := range groups {
		if g == nil {
			continue
		}
		for _, c := range g.List {
			if strings.Contains(strings.ToLower(c.Text), tokenText) {
				return true
			}
		}
	}
	return false
}

func hasLineOrPrecedingAllow(file *ast.File, fset *token.FileSet, pos token.Pos, end token.Pos, allow string) bool {
	startLine := fset.PositionFor(pos, false).Line
	endLine := fset.PositionFor(end, false).Line
	for _, g := range file.Comments {
		gStart := fset.PositionFor(g.Pos(), false).Line
		gEnd := fset.PositionFor(g.End(), false).Line
		if (gStart >= startLine-1 && gStart <= endLine) || (gEnd >= startLine-1 && gEnd <= endLine) {
			if hasAllowComment([]*ast.CommentGroup{g}, allow) {
				return true
			}
		}
	}
	return false
}

func isSerializationExcluded(tagLit *ast.BasicLit) bool {
	if tagLit == nil {
		return false
	}
	unquoted, err := strconv.Unquote(tagLit.Value)
	if err != nil {
		return false
	}
	st := reflect.StructTag(unquoted)
	for _, key := range []string{"json", "yaml", "toml", "xml", "db", "env", "mapstructure"} {
		val := st.Get(key)
		if val == "-" || strings.HasPrefix(val, "-,") {
			return true
		}
	}
	return false
}

func (a *auditor) collectStructDecls(pkgPath string, file *ast.File) {
	for _, decl := range file.Decls {
		gen, ok := decl.(*ast.GenDecl)
		if !ok || gen.Tok != token.TYPE {
			continue
		}
		for _, spec := range gen.Specs {
			ts, ok := spec.(*ast.TypeSpec)
			if !ok {
				continue
			}
			st, ok := ts.Type.(*ast.StructType)
			if !ok || st.Fields == nil {
				continue
			}
			structAllow := hasAllowComment([]*ast.CommentGroup{gen.Doc, ts.Doc, ts.Comment}, "wbc:allow external-config")
			for _, f := range st.Fields.List {
				fieldAllow := structAllow || hasAllowComment([]*ast.CommentGroup{f.Doc, f.Comment}, "wbc:allow external-config")
				serExcluded := isSerializationExcluded(f.Tag)
				for _, name := range f.Names {
					key := fieldKey{pkgPath: pkgPath, structName: ts.Name.Name, fieldName: name.Name}
					a.fields[key] = &fieldMeta{
						allowExternal: fieldAllow,
						serExcluded:   serExcluded,
						exported:      ast.IsExported(name.Name),
					}
				}
			}
		}
	}
}

func unwrapPtr(t types.Type) types.Type {
	for {
		p, ok := t.(*types.Pointer)
		if !ok {
			return t
		}
		t = p.Elem()
	}
}

func namedStruct(t types.Type) (*types.Named, *types.Struct) {
	t = unwrapPtr(t)
	named, ok := t.(*types.Named)
	if !ok {
		return nil, nil
	}
	st, ok := named.Underlying().(*types.Struct)
	if !ok {
		return nil, nil
	}
	return named, st
}

func (a *auditor) fieldKeyFromSelection(sel *types.Selection) (fieldKey, bool) {
	if sel == nil || sel.Kind() != types.FieldVal {
		return fieldKey{}, false
	}
	cur := unwrapPtr(sel.Recv())
	idx := sel.Index()
	var owner *types.Named
	for i, fi := range idx {
		if n, ok := cur.(*types.Named); ok {
			owner = n
			cur = n.Underlying()
		}
		st, ok := cur.(*types.Struct)
		if !ok || fi < 0 || fi >= st.NumFields() {
			return fieldKey{}, false
		}
		if i == len(idx)-1 {
			if owner == nil || owner.Obj() == nil || owner.Obj().Pkg() == nil {
				return fieldKey{}, false
			}
			pkgPath := owner.Obj().Pkg().Path()
			if _, ok := a.modulePkgs[pkgPath]; !ok {
				return fieldKey{}, false
			}
			return fieldKey{
				pkgPath:    pkgPath,
				structName: owner.Obj().Name(),
				fieldName:  st.Field(fi).Name(),
			}, true
		}
		cur = unwrapPtr(st.Field(fi).Type())
	}
	return fieldKey{}, false
}

func (a *auditor) recordWrite(key fieldKey, pos token.Pos, isTest bool) {
	loc := a.relPos(pos)
	if isTest {
		a.testWrites[key] = append(a.testWrites[key], loc)
	} else {
		a.prodWrites[key] = append(a.prodWrites[key], loc)
	}
}

func (a *auditor) scanFieldWrites(file *ast.File, info *types.Info, isTest bool) {
	recordSelector := func(expr ast.Expr) {
		sel, ok := ast.Unparen(expr).(*ast.SelectorExpr)
		if !ok {
			return
		}
		if key, ok := a.fieldKeyFromSelection(info.Selections[sel]); ok {
			a.recordWrite(key, sel.Sel.Pos(), isTest)
		}
	}

	ast.Inspect(file, func(n ast.Node) bool {
		switch node := n.(type) {
		case *ast.AssignStmt:
			for _, lhs := range node.Lhs {
				recordSelector(lhs)
			}
		case *ast.IncDecStmt:
			recordSelector(node.X)
		case *ast.UnaryExpr:
			if node.Op == token.AND {
				recordSelector(node.X)
			}
		case *ast.CompositeLit:
			tv, ok := info.Types[node]
			if !ok || tv.Type == nil {
				return true
			}
			named, st := namedStruct(tv.Type)
			if named == nil || named.Obj() == nil || named.Obj().Pkg() == nil {
				return true
			}
			pkgPath := named.Obj().Pkg().Path()
			if _, ok := a.modulePkgs[pkgPath]; !ok {
				return true
			}
			for i, elt := range node.Elts {
				if kv, ok := elt.(*ast.KeyValueExpr); ok {
					if ident, ok := kv.Key.(*ast.Ident); ok {
						key := fieldKey{pkgPath: pkgPath, structName: named.Obj().Name(), fieldName: ident.Name}
						a.recordWrite(key, ident.Pos(), isTest)
					}
				} else if i < st.NumFields() {
					key := fieldKey{pkgPath: pkgPath, structName: named.Obj().Name(), fieldName: st.Field(i).Name()}
					a.recordWrite(key, elt.Pos(), isTest)
				}
			}
		case *ast.CallExpr:
			if !isTest {
				a.checkDeserializeCall(node, info)
			}
		}
		return true
	})
}

func (a *auditor) markDeserializedType(t types.Type, seen map[types.Type]bool) {
	if t == nil || seen[t] {
		return
	}
	seen[t] = true
	switch u := t.(type) {
	case *types.Pointer:
		a.markDeserializedType(u.Elem(), seen)
	case *types.Slice:
		a.markDeserializedType(u.Elem(), seen)
	case *types.Array:
		a.markDeserializedType(u.Elem(), seen)
	case *types.Map:
		a.markDeserializedType(u.Elem(), seen)
	case *types.Named:
		if u.Obj() != nil && u.Obj().Pkg() != nil {
			pkgPath := u.Obj().Pkg().Path()
			if _, ok := a.modulePkgs[pkgPath]; ok {
				if st, ok := u.Underlying().(*types.Struct); ok {
					a.deserializedTypes[pkgPath+"."+u.Obj().Name()] = true
					for i := 0; i < st.NumFields(); i++ {
						a.markDeserializedType(st.Field(i).Type(), seen)
					}
				}
			}
		}
	case *types.Struct:
		for i := 0; i < u.NumFields(); i++ {
			a.markDeserializedType(u.Field(i).Type(), seen)
		}
	}
}

func (a *auditor) checkDeserializeCall(call *ast.CallExpr, info *types.Info) {
	name := calledFuncName(call.Fun)
	lower := strings.ToLower(name)
	if !strings.Contains(lower, "unmarshal") && !strings.Contains(lower, "decode") && lower != "scan" {
		return
	}
	for _, arg := range call.Args {
		tv, ok := info.Types[arg]
		if !ok || tv.Type == nil {
			continue
		}
		if _, isPtr := tv.Type.(*types.Pointer); isPtr {
			a.markDeserializedType(tv.Type, map[types.Type]bool{})
		}
	}
}

func calledFuncName(fun ast.Expr) string {
	switch f := ast.Unparen(fun).(type) {
	case *ast.Ident:
		return f.Name
	case *ast.SelectorExpr:
		return f.Sel.Name
	case *ast.IndexExpr:
		return calledFuncName(f.X)
	case *ast.IndexListExpr:
		return calledFuncName(f.X)
	}
	return ""
}

func (a *auditor) scanProdCondReads(file *ast.File, info *types.Info) {
	for _, decl := range file.Decls {
		fn, ok := decl.(*ast.FuncDecl)
		if !ok || fn.Body == nil {
			continue
		}
		a.scanBlockCondReads(fn.Body, info)
	}
}

func (a *auditor) scanBlockCondReads(body *ast.BlockStmt, info *types.Info) {
	// Map local variables to field reads in their initializer/RHS for 1-hop conditional dataflow.
	localFields := map[types.Object][]struct {
		key fieldKey
		pos token.Pos
	}{}

	collectExprFields := func(expr ast.Expr) []struct {
		key fieldKey
		pos token.Pos
	} {
		var found []struct {
			key fieldKey
			pos token.Pos
		}
		var walk func(n ast.Node)
		walk = func(n ast.Node) {
			if n == nil {
				return
			}
			if sel, ok := n.(*ast.SelectorExpr); ok {
				if key, ok := a.fieldKeyFromSelection(info.Selections[sel]); ok {
					found = append(found, struct {
						key fieldKey
						pos token.Pos
					}{key: key, pos: sel.Sel.Pos()})
					// Do not record intermediate container fields along a selector chain like req.Options.EnableFeature.
					return
				}
			}
			ast.Inspect(n, func(child ast.Node) bool {
				if child == n {
					return true
				}
				walk(child)
				return false
			})
		}
		walk(expr)
		return found
	}

	recordCondExpr := func(expr ast.Expr) {
		if expr == nil {
			return
		}
		var walk func(n ast.Node)
		walk = func(n ast.Node) {
			if n == nil {
				return
			}
			switch node := n.(type) {
			case *ast.SelectorExpr:
				if key, ok := a.fieldKeyFromSelection(info.Selections[node]); ok {
					a.prodCondReads[key] = append(a.prodCondReads[key], a.relPos(node.Sel.Pos()))
					// Stop descending into container hops like req.Options when recording req.Options.EnableFeature.
					return
				}
			case *ast.Ident:
				if obj := info.Uses[node]; obj != nil {
					for _, ref := range localFields[obj] {
						a.prodCondReads[ref.key] = append(a.prodCondReads[ref.key], a.relPos(ref.pos))
					}
				}
				return
			}
			ast.Inspect(n, func(child ast.Node) bool {
				if child == n {
					return true
				}
				walk(child)
				return false
			})
		}
		walk(expr)
	}

	ast.Inspect(body, func(n ast.Node) bool {
		switch node := n.(type) {
		case *ast.AssignStmt:
			if len(node.Lhs) == len(node.Rhs) {
				for i, lhs := range node.Lhs {
					ident, ok := lhs.(*ast.Ident)
					if !ok || ident.Name == "_" {
						continue
					}
					obj := info.Defs[ident]
					if obj == nil {
						obj = info.Uses[ident]
					}
					if obj == nil {
						continue
					}
					if refs := collectExprFields(node.Rhs[i]); len(refs) > 0 {
						localFields[obj] = append(localFields[obj], refs...)
					}
				}
			}
		case *ast.ValueSpec:
			if len(node.Names) == len(node.Values) {
				for i, ident := range node.Names {
					if ident.Name == "_" {
						continue
					}
					if obj := info.Defs[ident]; obj != nil {
						if refs := collectExprFields(node.Values[i]); len(refs) > 0 {
							localFields[obj] = append(localFields[obj], refs...)
						}
					}
				}
			}
		case *ast.IfStmt:
			recordCondExpr(node.Cond)
		case *ast.ForStmt:
			recordCondExpr(node.Cond)
		case *ast.SwitchStmt:
			recordCondExpr(node.Tag)
		case *ast.CaseClause:
			for _, expr := range node.List {
				recordCondExpr(expr)
			}
		}
		return true
	})
}

func isErrorType(t types.Type) bool {
	if t == nil {
		return false
	}
	return t.String() == "error" || types.Implements(t, types.Universe.Lookup("error").Type().Underlying().(*types.Interface))
}

func hasErrMethod(t types.Type) bool {
	if t == nil {
		return false
	}
	checkSet := func(ms *types.MethodSet) bool {
		sel := ms.Lookup(nil, "Err")
		if sel == nil {
			return false
		}
		sig, ok := sel.Type().(*types.Signature)
		if !ok || sig.Params().Len() != 0 || sig.Results().Len() != 1 {
			return false
		}
		return isErrorType(sig.Results().At(0).Type())
	}
	if checkSet(types.NewMethodSet(t)) {
		return true
	}
	if _, isPtr := t.(*types.Pointer); !isPtr {
		return checkSet(types.NewMethodSet(types.NewPointer(t)))
	}
	return false
}

func isSubscribeCall(call *ast.CallExpr) (string, bool) {
	name := calledFuncName(call.Fun)
	if strings.HasPrefix(name, "Subscribe") {
		return name, true
	}
	return "", false
}

func callResultTypes(call *ast.CallExpr, info *types.Info) []types.Type {
	tv, ok := info.Types[call]
	if !ok || tv.Type == nil {
		return nil
	}
	if tuple, ok := tv.Type.(*types.Tuple); ok {
		out := make([]types.Type, tuple.Len())
		for i := 0; i < tuple.Len(); i++ {
			out[i] = tuple.At(i).Type()
		}
		return out
	}
	return []types.Type{tv.Type}
}

func isEmptyStructChan(t types.Type) bool {
	if t == nil {
		return false
	}
	ch, ok := t.Underlying().(*types.Chan)
	if !ok {
		return false
	}
	st, ok := ch.Elem().Underlying().(*types.Struct)
	return ok && st.NumFields() == 0
}

func (a *auditor) collectErrCheckingFuncs(files []*ast.File, info *types.Info, out map[string]bool) {
	for _, file := range files {
		for _, decl := range file.Decls {
			fn, ok := decl.(*ast.FuncDecl)
			if !ok || fn.Body == nil || fn.Type.Params == nil {
				continue
			}
			fnObj, ok := info.Defs[fn.Name].(*types.Func)
			if !ok || fnObj == nil {
				continue
			}
			params := map[types.Object]bool{}
			for _, field := range fn.Type.Params.List {
				for _, name := range field.Names {
					if obj := info.Defs[name]; obj != nil && hasErrMethod(obj.Type()) {
						params[obj] = true
					}
				}
			}
			if len(params) == 0 {
				continue
			}
			ast.Inspect(fn.Body, func(n ast.Node) bool {
				call, ok := n.(*ast.CallExpr)
				if !ok {
					return true
				}
				sel, ok := ast.Unparen(call.Fun).(*ast.SelectorExpr)
				if !ok || sel.Sel.Name != "Err" {
					return true
				}
				if ident, ok := ast.Unparen(sel.X).(*ast.Ident); ok {
					if params[info.Uses[ident]] {
						out[fnObj.FullName()] = true
						return false
					}
				}
				return true
			})
		}
	}
}

func (a *auditor) scanDet2(pkgPath string, file *ast.File, info *types.Info, errCheckers map[string]bool) {
	for _, decl := range file.Decls {
		fn, ok := decl.(*ast.FuncDecl)
		if !ok || fn.Body == nil {
			continue
		}
		a.scanFuncDet2(pkgPath, file, fn.Body, info, errCheckers)
	}
}

func (a *auditor) scanFuncDet2(pkgPath string, file *ast.File, body *ast.BlockStmt, info *types.Info, errCheckers map[string]bool) {
	type subVar struct {
		obj      types.Object
		name     string
		callName string
		loc      string
		checked  bool
		consumed bool
		escaped  bool
	}
	subs := map[types.Object]*subVar{}

	ast.Inspect(body, func(n ast.Node) bool {
		switch node := n.(type) {
		case *ast.ExprStmt:
			if call, ok := ast.Unparen(node.X).(*ast.CallExpr); ok {
				if name, ok := isSubscribeCall(call); ok {
					res := callResultTypes(call, info)
					if len(res) > 0 && isErrorType(res[len(res)-1]) {
						if !hasLineOrPrecedingAllow(file, a.set, node.Pos(), node.End(), "wbc:allow lossy-telemetry") {
							loc := a.relPos(call.Pos())
							a.diagnostics = append(a.diagnostics, diagnostic{
								Code:      "WBC-DET-2",
								Level:     "error",
								Message:   fmt.Sprintf("Ignored error return from %s at %s. Handle the subscription error or annotate with '// wbc:allow lossy-telemetry'.", name, loc),
								Locations: []string{loc},
								RuleIDs:   []string{"ERR-02", "CONC-02"},
							})
						}
					}
				}
			}
		case *ast.AssignStmt:
			if len(node.Rhs) == 1 {
				if call, ok := ast.Unparen(node.Rhs[0]).(*ast.CallExpr); ok {
					if name, ok := isSubscribeCall(call); ok {
						res := callResultTypes(call, info)
						allowed := hasLineOrPrecedingAllow(file, a.set, node.Pos(), node.End(), "wbc:allow lossy-telemetry")
						if len(res) >= 1 && len(node.Lhs) == len(res) {
							errIdx := len(res) - 1
							if isErrorType(res[errIdx]) {
								if ident, ok := node.Lhs[errIdx].(*ast.Ident); ok && ident.Name == "_" && !allowed {
									loc := a.relPos(call.Pos())
									a.diagnostics = append(a.diagnostics, diagnostic{
										Code:      "WBC-DET-2",
										Level:     "error",
										Message:   fmt.Sprintf("Ignored error return from %s at %s. Handle the subscription error or annotate with '// wbc:allow lossy-telemetry'.", name, loc),
										Locations: []string{loc},
										RuleIDs:   []string{"ERR-02", "CONC-02"},
									})
								}
							}
							if hasErrMethod(res[0]) && !allowed {
								if ident, ok := node.Lhs[0].(*ast.Ident); ok && ident.Name != "_" {
									obj := info.Defs[ident]
									if obj == nil {
										obj = info.Uses[ident]
									}
									if obj != nil {
										subs[obj] = &subVar{
											obj:      obj,
											name:     ident.Name,
											callName: name,
											loc:      a.relPos(call.Pos()),
										}
									}
								}
							}
						}
					}
				}
			}
		case *ast.SelectStmt:
			if node.Body == nil {
				return true
			}
			var hasDataSend bool
			var hasDefault bool
			var defaultClause *ast.CommClause
			for _, stmt := range node.Body.List {
				cc, ok := stmt.(*ast.CommClause)
				if !ok {
					continue
				}
				if cc.Comm == nil {
					hasDefault = true
					defaultClause = cc
					continue
				}
				if send, ok := cc.Comm.(*ast.SendStmt); ok {
					tv := info.Types[send.Chan]
					// Coalescing wakeup signals (chan struct{} with empty default) are not data drops.
					if isEmptyStructChan(tv.Type) {
						continue
					}
					hasDataSend = true
				}
			}
			if hasDataSend && hasDefault {
				if !hasLineOrPrecedingAllow(file, a.set, node.Pos(), node.End(), "wbc:allow lossy-telemetry") &&
					!hasLineOrPrecedingAllow(file, a.set, defaultClause.Pos(), defaultClause.End(), "wbc:allow lossy-telemetry") {
					a.pendingDrops = append(a.pendingDrops, dropSite{
						pkgPath: pkgPath,
						loc:     a.relPos(node.Pos()),
					})
				}
			}
		}
		return true
	})

	if len(subs) == 0 {
		return
	}

	// Second pass over body to check whether each local subscription calls .Err() or escapes.
	ast.Inspect(body, func(n ast.Node) bool {
		switch node := n.(type) {
		case *ast.CallExpr:
			if sel, ok := ast.Unparen(node.Fun).(*ast.SelectorExpr); ok {
				if ident, ok := ast.Unparen(sel.X).(*ast.Ident); ok {
					if obj := info.Uses[ident]; obj != nil {
						if sv, ok := subs[obj]; ok {
							switch sel.Sel.Name {
							case "Err":
								sv.checked = true
							case "Close", "Unsubscribe", "Stop", "Cancel", "Events", "Chan", "Channel", "Messages", "Next", "Recv", "Read", "Stream", "Updates":
								sv.consumed = true
							}
						}
					}
				}
			}
			var calleeName string
			switch f := ast.Unparen(node.Fun).(type) {
			case *ast.Ident:
				if fn, ok := info.Uses[f].(*types.Func); ok {
					calleeName = fn.FullName()
				}
			case *ast.SelectorExpr:
				if fn, ok := info.Uses[f.Sel].(*types.Func); ok {
					calleeName = fn.FullName()
				}
			}
			for _, arg := range node.Args {
				if ident, ok := ast.Unparen(arg).(*ast.Ident); ok {
					if obj := info.Uses[ident]; obj != nil {
						if sv, ok := subs[obj]; ok {
							if calleeName != "" && errCheckers[calleeName] {
								sv.checked = true
							} else {
								sv.escaped = true
							}
						}
					}
				}
			}
		case *ast.ReturnStmt:
			for _, res := range node.Results {
				if ident, ok := ast.Unparen(res).(*ast.Ident); ok {
					if obj := info.Uses[ident]; obj != nil {
						if sv, ok := subs[obj]; ok {
							sv.escaped = true
						}
					}
				}
			}
		case *ast.AssignStmt:
			for i, rhs := range node.Rhs {
				ident, ok := ast.Unparen(rhs).(*ast.Ident)
				if !ok {
					continue
				}
				obj := info.Uses[ident]
				if obj == nil {
					continue
				}
				sv, ok := subs[obj]
				if !ok {
					continue
				}
				if i < len(node.Lhs) {
					switch node.Lhs[i].(type) {
					case *ast.SelectorExpr, *ast.IndexExpr, *ast.StarExpr:
						sv.escaped = true
					}
				}
			}
		case *ast.CompositeLit:
			for _, elt := range node.Elts {
				val := elt
				if kv, ok := elt.(*ast.KeyValueExpr); ok {
					val = kv.Value
				}
				if ident, ok := ast.Unparen(val).(*ast.Ident); ok {
					if obj := info.Uses[ident]; obj != nil {
						if sv, ok := subs[obj]; ok {
							sv.escaped = true
						}
					}
				}
			}
		}
		return true
	})

	var ordered []*subVar
	for _, sv := range subs {
		ordered = append(ordered, sv)
	}
	sort.Slice(ordered, func(i, j int) bool { return ordered[i].loc < ordered[j].loc })
	for _, sv := range ordered {
		if !sv.checked && (sv.consumed || !sv.escaped) {
			a.diagnostics = append(a.diagnostics, diagnostic{
				Code:      "WBC-DET-2",
				Level:     "error",
				Message:   fmt.Sprintf("Subscription %q from %s at %s exposes Err() error but never checks %s.Err(). Check Err() after draining or annotate with '// wbc:allow lossy-telemetry'.", sv.name, sv.callName, sv.loc, sv.name),
				Locations: []string{sv.loc},
				RuleIDs:   []string{"ERR-02", "CONC-02"},
			})
		}
	}
}

func splitNameTokens(name string) []string {
	var tokens []string
	var cur []rune
	runes := []rune(name)
	for i, r := range runes {
		if r == '_' || r == '-' || r == ' ' {
			if len(cur) > 0 {
				tokens = append(tokens, strings.ToLower(string(cur)))
				cur = nil
			}
			continue
		}
		if i > 0 && r >= 'A' && r <= 'Z' {
			prev := runes[i-1]
			nextLower := i+1 < len(runes) && runes[i+1] >= 'a' && runes[i+1] <= 'z'
			if (prev >= 'a' && prev <= 'z') || (prev >= '0' && prev <= '9') || (prev >= 'A' && prev <= 'Z' && nextLower) {
				if len(cur) > 0 {
					tokens = append(tokens, strings.ToLower(string(cur)))
					cur = nil
				}
			}
		}
		cur = append(cur, r)
	}
	if len(cur) > 0 {
		tokens = append(tokens, strings.ToLower(string(cur)))
	}
	return tokens
}

func isOverflowName(name string) bool {
	for _, tok := range splitNameTokens(name) {
		switch tok {
		case "overflow", "overflows", "overflowed", "backpressure", "lossy", "drop", "drops", "dropped", "full", "saturated":
			return true
		}
	}
	return false
}

func (a *auditor) scanOverflowTests(pkgPath string, file *ast.File) {
	hasOverflow := false
	for _, decl := range file.Decls {
		fn, ok := decl.(*ast.FuncDecl)
		if !ok || fn.Recv != nil || !strings.HasPrefix(fn.Name.Name, "Test") {
			continue
		}
		if isOverflowName(fn.Name.Name) {
			hasOverflow = true
			break
		}
		if fn.Body != nil {
			ast.Inspect(fn.Body, func(n ast.Node) bool {
				if hasOverflow {
					return false
				}
				switch node := n.(type) {
				case *ast.Ident:
					if strings.Contains(strings.ToLower(node.Name), "overflow") {
						hasOverflow = true
						return false
					}
				case *ast.BasicLit:
					if node.Kind == token.STRING && strings.Contains(strings.ToLower(node.Value), "overflow") {
						hasOverflow = true
						return false
					}
				}
				return true
			})
		}
		if hasOverflow {
			break
		}
	}
	if !hasOverflow {
		return
	}
	a.overflowTestedPkgs[pkgPath] = true
	// Also credit directly imported module packages tested by cross-package overflow tests.
	for _, imp := range file.Imports {
		impPath := strings.Trim(imp.Path.Value, `"`)
		if _, ok := a.modulePkgs[impPath]; ok {
			a.overflowTestedPkgs[impPath] = true
		}
	}
}

func (a *auditor) run() {
	pkgPaths := make([]string, 0, len(a.modulePkgs))
	for path := range a.modulePkgs {
		pkgPaths = append(pkgPaths, path)
	}
	sort.Strings(pkgPaths)

	type checkedPkg struct {
		path  string
		files []*ast.File
		info  *types.Info
	}
	var checkedProd []checkedPkg
	errCheckers := map[string]bool{}

	for _, path := range pkgPaths {
		p := a.modulePkgs[path]
		if len(p.CgoFiles) > 0 {
			continue
		}
		if len(p.GoFiles) > 0 {
			prodFiles, err := a.parseFiles(p.Dir, p.GoFiles)
			if err != nil {
				a.gaps = append(a.gaps, fmt.Sprintf("Cannot parse production files in %s: %v", path, err))
				continue
			}
			for _, f := range prodFiles {
				a.collectStructDecls(path, f)
			}
			info, err := a.typeCheck(path, prodFiles, "")
			if err != nil {
				a.gaps = append(a.gaps, fmt.Sprintf("Cannot type-check production package %s: %v", path, err))
			} else {
				a.collectErrCheckingFuncs(prodFiles, info, errCheckers)
				checkedProd = append(checkedProd, checkedPkg{path: path, files: prodFiles, info: info})
			}
		}

		if len(p.TestGoFiles) > 0 {
			allNames := append(append([]string{}, p.GoFiles...), p.TestGoFiles...)
			allFiles, err := a.parseFiles(p.Dir, allNames)
			if err != nil {
				a.gaps = append(a.gaps, fmt.Sprintf("Cannot parse internal tests in %s: %v", path, err))
			} else {
				testFiles := allFiles[len(p.GoFiles):]
				for _, f := range testFiles {
					a.scanOverflowTests(path, f)
				}
				info, err := a.typeCheck(path, allFiles, path)
				if err != nil {
					a.gaps = append(a.gaps, fmt.Sprintf("Cannot type-check internal tests in %s: %v", path, err))
				} else {
					for _, f := range testFiles {
						a.scanFieldWrites(f, info, true)
					}
				}
			}
		}

		if len(p.XTestGoFiles) > 0 {
			xFiles, err := a.parseFiles(p.Dir, p.XTestGoFiles)
			if err != nil {
				a.gaps = append(a.gaps, fmt.Sprintf("Cannot parse external tests in %s: %v", path, err))
			} else {
				for _, f := range xFiles {
					a.scanOverflowTests(path, f)
				}
				info, err := a.typeCheck(path+"_test", xFiles, path)
				if err != nil {
					a.gaps = append(a.gaps, fmt.Sprintf("Cannot type-check external tests in %s: %v", path, err))
				} else {
					for _, f := range xFiles {
						a.scanFieldWrites(f, info, true)
					}
				}
			}
		}
	}

	for _, cp := range checkedProd {
		for _, f := range cp.files {
			a.scanFieldWrites(f, cp.info, false)
			a.scanProdCondReads(f, cp.info)
			a.scanDet2(cp.path, f, cp.info, errCheckers)
		}
	}

	// Evaluate WBC-DET-1: prod conditional read >= 1, prod writes == 0, test writes >= 1.
	keys := make([]fieldKey, 0, len(a.prodCondReads))
	for k := range a.prodCondReads {
		keys = append(keys, k)
	}
	sort.Slice(keys, func(i, j int) bool {
		if keys[i].pkgPath != keys[j].pkgPath {
			return keys[i].pkgPath < keys[j].pkgPath
		}
		if keys[i].structName != keys[j].structName {
			return keys[i].structName < keys[j].structName
		}
		return keys[i].fieldName < keys[j].fieldName
	})

	for _, k := range keys {
		if len(a.prodWrites[k]) > 0 || len(a.testWrites[k]) == 0 {
			continue
		}
		meta := a.fields[k]
		if meta != nil {
			if meta.allowExternal {
				continue
			}
			if meta.exported && !meta.serExcluded && a.deserializedTypes[k.pkgPath+"."+k.structName] {
				continue
			}
		}
		reads := uniqueSorted(a.prodCondReads[k])
		writes := uniqueSorted(a.testWrites[k])
		locs := append(append([]string{}, reads...), writes...)
		a.diagnostics = append(a.diagnostics, diagnostic{
			Code:      "WBC-DET-1",
			Level:     "error",
			Message:   fmt.Sprintf("Struct field %s is read in a production condition at %s with 0 production write sites, but written in tests at %s. Wire it in production or annotate with '// wbc:allow external-config'.", k.label(), strings.Join(reads, ", "), strings.Join(writes, ", ")),
			Locations: locs,
			RuleIDs:   []string{"ARC-01", "TEST-02"},
		})
	}

	// Evaluate pending WBC-DET-2 non-blocking channel drop sites.
	sort.Slice(a.pendingDrops, func(i, j int) bool { return a.pendingDrops[i].loc < a.pendingDrops[j].loc })
	for _, drop := range a.pendingDrops {
		if a.overflowTestedPkgs[drop.pkgPath] {
			continue
		}
		a.diagnostics = append(a.diagnostics, diagnostic{
			Code:      "WBC-DET-2",
			Level:     "error",
			Message:   fmt.Sprintf("Non-blocking channel send with default drop/detach at %s has no overflow test in package %s and no '// wbc:allow lossy-telemetry' annotation.", drop.loc, drop.pkgPath),
			Locations: []string{drop.loc},
			RuleIDs:   []string{"ERR-02", "CONC-02"},
		})
	}
}

func uniqueSorted(items []string) []string {
	seen := map[string]bool{}
	out := make([]string, 0, len(items))
	for _, item := range items {
		if item == "" || seen[item] {
			continue
		}
		seen[item] = true
		out = append(out, item)
	}
	sort.Strings(out)
	return out
}

func execute() error {
	if len(os.Args) != 4 {
		return fmt.Errorf("expected target GOARCH, inventory path, and inventory sha256")
	}
	root, err := os.Getwd()
	if err != nil {
		return err
	}
	a := newAuditor(root, os.Args[1])
	if err := a.readInventory(os.Args[2], os.Args[3]); err != nil {
		return err
	}
	a.run()
	out := report{Diagnostics: a.diagnostics, Gaps: uniqueSorted(a.gaps)}
	if out.Diagnostics == nil {
		out.Diagnostics = []diagnostic{}
	}
	if out.Gaps == nil {
		out.Gaps = []string{}
	}
	return json.NewEncoder(os.Stdout).Encode(out)
}

func main() {
	if err := execute(); err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(2)
	}
}
