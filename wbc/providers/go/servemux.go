// Inspect the selected module with the standard Go parser, type checker and test build.
package main

import (
	"bytes"
	"crypto/sha256"
	"encoding/json"
	"fmt"
	"go/ast"
	"go/constant"
	"go/format"
	"go/importer"
	"go/parser"
	"go/token"
	"go/types"
	"io"
	"net/http"
	"os"
	"path/filepath"
	"sort"
	"strconv"
	"strings"
	"unicode"
)

type pkg struct {
	Dir, ImportPath, Name, Export, ForTest       string
	GoFiles, CgoFiles, TestGoFiles, XTestGoFiles []string
	DepOnly                                      bool
}

type layout struct {
	Entry, Companion, Method string
}

type observation struct {
	Rule      string   `json:"rule"`
	Status    string   `json:"status"`
	Reason    string   `json:"reason"`
	Locations []string `json:"locations"`
}

type inspection struct {
	Rows                 []observation       `json:"rows"`
	Examples             []map[string]string `json:"examples"`
	root, parent, router string
	routerPackage        *pkg
	layout               layout
	set                  *token.FileSet
	packages             map[string]*pkg
	directories          map[string]*pkg
	resources            map[string]bool
	registered           map[string]bool
	misplaced            map[string]bool
	entries              map[string]string
	gaps                 []string
}

func (s *inspection) add(rule, status, reason string, locations ...string) {
	s.Rows = append(s.Rows, observation{rule, status, reason, locations})
}

func (s *inspection) parse(path string) (*ast.File, error) {
	return parser.ParseFile(s.set, path, nil, parser.SkipObjectResolution)
}

func (s *inspection) test(directory string) (string, error) {
	file := filepath.Join(directory, s.layout.Companion)
	p := s.directories[directory]
	if p == nil {
		if _, err := os.Stat(file); os.IsNotExist(err) {
			return "", nil
		}
		return "", fmt.Errorf("Go test inventory unavailable for %s", file)
	}
	external := contains(p.XTestGoFiles, s.layout.Companion)
	if !external && !contains(p.TestGoFiles, s.layout.Companion) {
		return "", nil
	}
	src, err := s.parse(file)
	if err != nil {
		return "", err
	}
	names := map[string]bool{}
	for _, decl := range src.Decls {
		if f, ok := decl.(*ast.FuncDecl); ok && f.Recv == nil {
			names[f.Name.Name] = true
		}
	}
	// The generated test main distinguishes internal and external tests with the same name.
	main := s.packages[p.ImportPath+".test"]
	if main == nil || main.Name != "main" || len(main.GoFiles) != 1 {
		return "", fmt.Errorf("missing generated Go test main for %s", p.ImportPath)
	}
	table, err := s.parse(main.GoFiles[0])
	if err != nil {
		return "", err
	}
	testPackage := p.ImportPath
	if external {
		testPackage += "_test"
	}
	alias := ""
	for _, imp := range table.Imports {
		path, _ := strconv.Unquote(imp.Path.Value)
		if path == testPackage && imp.Name != nil {
			alias = imp.Name.Name
		}
	}
	for _, decl := range table.Decls {
		gen, ok := decl.(*ast.GenDecl)
		if !ok || gen.Tok != token.VAR {
			continue
		}
		for _, spec := range gen.Specs {
			v := spec.(*ast.ValueSpec)
			if len(v.Names) != 1 || v.Names[0].Name != "tests" || len(v.Values) != 1 {
				continue
			}
			list, ok := v.Values[0].(*ast.CompositeLit)
			if !ok {
				return "", fmt.Errorf("unsupported Go test table")
			}
			for _, item := range list.Elts {
				row, ok := item.(*ast.CompositeLit)
				if !ok || len(row.Elts) != 2 {
					return "", fmt.Errorf("unsupported Go test row")
				}
				ref, ok := row.Elts[1].(*ast.SelectorExpr)
				if !ok {
					return "", fmt.Errorf("unresolved Go test function")
				}
				owner, ok := ref.X.(*ast.Ident)
				if ok && owner.Name == alias && names[ref.Sel.Name] {
					return ref.Sel.Name, nil
				}
			}
			return "", nil
		}
	}
	return "", fmt.Errorf("cannot identify Go's generated test table for %s", p.ImportPath)
}

func contains(names []string, name string) bool {
	for _, candidate := range names {
		if candidate == name {
			return true
		}
	}
	return false
}

func (s *inspection) declaration(p *pkg, name string) (string, error) {
	for _, file := range append(append([]string{}, p.GoFiles...), p.CgoFiles...) {
		path := filepath.Join(p.Dir, file)
		f, err := s.parse(path)
		if err != nil {
			return "", err
		}
		for _, decl := range f.Decls {
			if fn, ok := decl.(*ast.FuncDecl); ok && fn.Recv == nil && fn.Name.Name == name {
				return filepath.Rel(s.root, path)
			}
		}
	}
	return "", fmt.Errorf("cannot locate active declaration of %s.%s", p.ImportPath, name)
}

func object(info *types.Info, expr ast.Expr) types.Object {
	switch n := ast.Unparen(expr).(type) {
	case *ast.IndexExpr:
		return object(info, n.X)
	case *ast.IndexListExpr:
		return object(info, n.X)
	case *ast.Ident:
		return info.Uses[n]
	case *ast.SelectorExpr:
		return info.Uses[n.Sel]
	}
	return nil
}

// A static one-segment ServeMux pattern identifies the resource independently of the handler.
func routeResource(info *types.Info, pattern ast.Expr) (string, error) {
	value := info.Types[pattern].Value
	if value == nil || value.Kind() != constant.String {
		return "", fmt.Errorf("pattern is not a constant string")
	}
	path := constant.StringVal(value)
	// ServeMux separates the method with ASCII spaces or tabs. Keep every path byte.
	if i := strings.IndexAny(path, " \t"); i >= 0 {
		if _, err := http.NewRequest(path[:i], "/", nil); err != nil {
			return "", err
		}
		path = strings.TrimLeft(path[i:], " \t")
	}
	name := strings.TrimPrefix(path, "/")
	if name == path || name == "" || name == "." || name == ".." || strings.ContainsAny(name, "/{}%\\") ||
		strings.IndexFunc(name, unicode.IsSpace) >= 0 {
		return "", fmt.Errorf("path %q does not identify a supported resource directory", path)
	}
	return name, nil
}

func (s *inspection) call(call *ast.CallExpr, info *types.Info) {
	pos := s.set.PositionFor(call.Pos(), false)
	location := fmt.Sprintf("%s:%d", s.router, pos.Line)
	callee := object(info, call.Fun)
	if callee == types.Universe.Lookup("new") {
		return // Allocation does not register a route. The AST walk still visits the arguments.
	}
	fn, ok := callee.(*types.Func)
	if ok && fn.Pkg() != nil && fn.Pkg().Path() == "net/http" && fn.Name() == "NewServeMux" {
		return
	}
	sel, ok := ast.Unparen(call.Fun).(*ast.SelectorExpr)
	if !ok || info.Selections[sel] == nil || info.Selections[sel].Kind() != types.MethodVal ||
		fn == nil || fn.FullName() != "(*net/http.ServeMux)."+s.layout.Method || len(call.Args) != 2 {
		s.gaps = append(s.gaps, "Unsupported router call at "+location)
		return
	}
	resource, err := routeResource(info, call.Args[0])
	if err != nil {
		s.gaps = append(s.gaps, fmt.Sprintf("Unresolved resource pattern at %s: %v", location, err))
		return
	}
	dir := filepath.Join(s.parent, resource)
	s.resources[dir] = true
	handler, ok := object(info, call.Args[1]).(*types.Func)
	if !ok || handler.Pkg() == nil || handler.Type().(*types.Signature).Recv() != nil {
		s.gaps = append(s.gaps, "Unresolved direct handler at "+location)
		return
	}
	target := s.packages[handler.Pkg().Path()]
	if target == nil {
		s.gaps = append(s.gaps, "Missing handler package at "+location)
		return
	}
	source, err := s.declaration(target, handler.Name())
	if err != nil {
		s.gaps = append(s.gaps, err.Error()+" at "+location)
		return
	}
	s.registered[dir] = true
	entry := filepath.Join(dir, s.layout.Entry)
	var buf bytes.Buffer
	format.Node(&buf, s.set, call)
	reason := fmt.Sprintf("%s resolves %s to %s in %s.", location, buf.String(), handler.Name(), source)
	status := "pass"
	if source != entry {
		status = "violation"
		s.misplaced[dir] = true
		reason += fmt.Sprintf(" Move %s to %s and register that declaration.", handler.Name(), entry)
	} else {
		s.entries[dir] = buf.String()
	}
	for _, rule := range []string{"STRUCT-01", "STRUCT-03"} {
		s.add(rule, status, reason, location, source, entry)
	}
}

func (s *inspection) routes() error {
	p := s.routerPackage
	if p == nil || !contains(p.GoFiles, filepath.Base(s.router)) {
		return fmt.Errorf("router %s is missing or excluded from the active Go build", s.router)
	}
	if len(p.CgoFiles) > 0 {
		return fmt.Errorf("router package uses unsupported cgo inputs")
	}
	info := &types.Info{Types: map[ast.Expr]types.TypeAndValue{}, Uses: map[*ast.Ident]types.Object{}, Selections: map[*ast.SelectorExpr]*types.Selection{}}
	sizes := types.SizesFor("gc", os.Args[4])
	if sizes == nil {
		return fmt.Errorf("cannot resolve type sizes for target %s", os.Args[4])
	}
	config := types.Config{Sizes: sizes, Importer: importer.ForCompiler(s.set, "gc", func(path string) (io.ReadCloser, error) {
		p := s.packages[path]
		if p == nil || p.Export == "" {
			return nil, fmt.Errorf("missing export data for %s", path)
		}
		return os.Open(p.Export)
	})}
	var files []*ast.File
	var router *ast.File
	for _, file := range p.GoFiles {
		f, err := s.parse(filepath.Join(p.Dir, file))
		if err != nil {
			return err
		}
		files = append(files, f)
		if file == filepath.Base(s.router) {
			router = f
		}
	}
	if _, err := config.Check(p.ImportPath, s.set, files, info); err != nil {
		return err
	}
	muxEvidence := false
	ast.Inspect(router, func(node ast.Node) bool {
		if ident, ok := node.(*ast.Ident); ok {
			obj := info.Uses[ident]
			if obj != nil && obj.Pkg() != nil && obj.Pkg().Path() == "net/http" &&
				(obj.Name() == "ServeMux" || obj.Name() == "NewServeMux") {
				muxEvidence = true
			}
		}
		if call, ok := node.(*ast.CallExpr); ok {
			s.call(call, info)
		}
		return true
	})
	if !muxEvidence && len(s.registered) == 0 {
		return fmt.Errorf("no resolved ServeMux in declared router %s", s.router)
	}
	return nil
}

func (s *inspection) inspect() {
	if err := s.routes(); err != nil {
		s.gaps = append(s.gaps, err.Error())
	}
	for _, why := range s.gaps {
		for _, rule := range []string{"STRUCT-01", "STRUCT-02", "STRUCT-03"} {
			s.add(rule, "unknown", "Router coverage is incomplete. "+why, s.router)
		}
	}
	var dirs []string
	for directory := range s.resources {
		dirs = append(dirs, directory)
	}
	sort.Strings(dirs)
	if len(dirs) == 0 && len(s.gaps) == 0 {
		for _, rule := range []string{"STRUCT-01", "STRUCT-02", "STRUCT-03"} {
			s.add(rule, "pass", "Verified empty scope. No resource directories or direct registrations.", s.parent, s.router)
		}
	}
	for _, dir := range dirs {
		entry, test := filepath.Join(dir, s.layout.Entry), filepath.Join(dir, s.layout.Companion)
		if !s.registered[dir] {
			status := "violation"
			if len(s.gaps) > 0 {
				status = "unknown"
			}
			s.add("STRUCT-03", status, fmt.Sprintf("No resolved registration for %s. Register its handler directly in %s.", entry, s.router), entry, s.router)
			p := s.directories[dir]
			_, entryErr := os.Stat(entry)
			if os.IsNotExist(entryErr) || p != nil && !contains(p.GoFiles, s.layout.Entry) && !contains(p.CgoFiles, s.layout.Entry) {
				s.add("STRUCT-01", "violation", "No active handler entry. Place the handler in "+entry+".", entry)
			} else {
				s.add("STRUCT-01", "unknown", "No registered handler identifies the entry in "+entry+".", entry)
			}
		}
		name, err := s.test(dir)
		switch {
		case err != nil:
			s.add("STRUCT-02", "unknown", err.Error(), test)
		case name == "":
			s.add("STRUCT-02", "violation", "Go discovered no runnable test declared in "+test+". Declare a test there for the selected build.", test)
		default:
			s.add("STRUCT-02", "pass", "Go discovered "+name+" in "+test+".", test)
			if call := s.entries[dir]; call != "" && !s.misplaced[dir] {
				s.Examples = append(s.Examples, map[string]string{"entry": entry, "companion": test, "registration": call, "test": name})
			}
		}
	}
}

func (s *inspection) readInventory(path, checksum string) error {
	input, err := os.Open(path)
	if err != nil {
		return err
	}
	defer input.Close()
	hash := sha256.New()
	decoder := json.NewDecoder(io.TeeReader(input, hash))
	routerDir := filepath.Join(s.root, filepath.Dir(s.router))
	for {
		var p pkg
		err := decoder.Decode(&p)
		if err == io.EOF {
			break
		}
		if err != nil {
			return err
		}
		s.packages[p.ImportPath] = &p
		generatedMain := p.Name == "main" && len(p.GoFiles) == 1 && filepath.IsAbs(p.GoFiles[0])
		if p.ForTest != "" || generatedMain {
			continue
		}
		if p.Dir == routerDir {
			s.routerPackage = &p
		}
		// A dependency can supply the router without supplying a test inventory.
		if !p.DepOnly {
			dir, err := filepath.Rel(s.root, p.Dir)
			if err != nil {
				return err
			}
			s.directories[dir] = &p
		}
	}
	if fmt.Sprintf("%x", hash.Sum(nil)) != checksum {
		return fmt.Errorf("Go package inventory differs from the recorded selection digest")
	}
	return nil
}

func execute() error {
	s := inspection{
		set: token.NewFileSet(), packages: map[string]*pkg{}, directories: map[string]*pkg{},
		resources: map[string]bool{}, registered: map[string]bool{}, misplaced: map[string]bool{}, entries: map[string]string{},
	}
	var err error
	if s.root, err = os.Getwd(); err != nil {
		return err
	}
	if len(os.Args) < 7 || (len(os.Args)-5)%2 != 0 {
		return fmt.Errorf("expected layout, resource directory, router, target architecture and inventory/digest pairs")
	}
	spec, err := os.ReadFile(os.Args[1])
	if err != nil {
		return err
	}
	if err = json.Unmarshal(spec, &s.layout); err != nil {
		return err
	}
	s.parent, s.router = filepath.Clean(os.Args[2]), filepath.Clean(os.Args[3])
	for i := 5; i < len(os.Args); i += 2 {
		if err := s.readInventory(os.Args[i], os.Args[i+1]); err != nil {
			return err
		}
	}
	children, err := os.ReadDir(s.parent)
	if err != nil && !os.IsNotExist(err) {
		return err
	}
	for _, c := range children {
		if c.IsDir() && filepath.Join(s.parent, c.Name()) != ".git" {
			s.resources[filepath.Join(s.parent, c.Name())] = true
		}
	}
	s.inspect()
	return json.NewEncoder(os.Stdout).Encode(s)
}

func main() {
	if err := execute(); err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(2)
	}
}
