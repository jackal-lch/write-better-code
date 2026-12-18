"""Static Rust source audit for WBC-DET-1 and WBC-DET-2 without external dependencies."""
from pathlib import Path
import re


def _strip_comments_preserve_lines(text):
    """Replace comments and string contents with spaces while preserving line numbers."""
    out = []
    i, n = 0, len(text)
    while i < n:
        ch = text[i]
        nxt = text[i + 1] if i + 1 < n else ""
        if ch == "/" and nxt == "/":
            while i < n and text[i] != "\n":
                out.append(" ")
                i += 1
        elif ch == "/" and nxt == "*":
            depth = 1
            out.extend("  ")
            i += 2
            while i < n and depth > 0:
                if text[i] == "/" and i + 1 < n and text[i + 1] == "*":
                    depth += 1
                    out.extend("  ")
                    i += 2
                elif text[i] == "*" and i + 1 < n and text[i + 1] == "/":
                    depth -= 1
                    out.extend("  ")
                    i += 2
                else:
                    out.append("\n" if text[i] == "\n" else " ")
                    i += 1
        elif ch == '"':
            out.append('"')
            i += 1
            while i < n:
                c = text[i]
                if c == "\\" and i + 1 < n:
                    out.append(" ")
                    out.append("\n" if text[i + 1] == "\n" else " ")
                    i += 2
                    continue
                if c == '"':
                    out.append('"')
                    i += 1
                    break
                out.append("\n" if c == "\n" else " ")
                i += 1
        elif ch == "r" and (nxt == '"' or nxt == "#"):
            j = i + 1
            hashes = 0
            while j < n and text[j] == "#":
                hashes += 1
                j += 1
            if j < n and text[j] == '"':
                out.extend(" " * (j - i + 1))
                i = j + 1
                end_seq = '"' + "#" * hashes
                while i < n:
                    if text.startswith(end_seq, i):
                        out.extend(" " * len(end_seq))
                        i += len(end_seq)
                        break
                    out.append("\n" if text[i] == "\n" else " ")
                    i += 1
            else:
                out.append(ch)
                i += 1
        else:
            out.append(ch)
            i += 1
    return "".join(out)


def _find_matching_brace(text, open_pos):
    depth = 0
    for idx in range(open_pos, len(text)):
        if text[idx] == "{":
            depth += 1
        elif text[idx] == "}":
            depth -= 1
            if depth == 0:
                return idx
    return len(text) - 1


def _skip_attributes(text, pos):
    """Advance past whitespace and chained #[...] attributes."""
    n = len(text)
    while pos < n:
        while pos < n and text[pos].isspace():
            pos += 1
        if pos + 1 < n and text[pos] == "#" and text[pos + 1] == "[":
            depth = 0
            pos += 1
            while pos < n:
                if text[pos] == "[":
                    depth += 1
                elif text[pos] == "]":
                    depth -= 1
                    if depth == 0:
                        pos += 1
                        break
                pos += 1
            continue
        break
    return pos


def _split_prod_and_test(rel_path, raw_text, cleaned):
    """Return (prod_mask_text, test_mask_text) preserving character offsets and newlines."""
    parts = Path(rel_path).parts
    if any(part in ("tests", "benches", "examples") for part in parts[:-1]):
        blank = re.sub(r"[^\n]", " ", cleaned)
        return blank, cleaned
    is_test_char = [False] * len(cleaned)
    test_attr = re.compile(
        r"#\s*\[\s*(?:"
        r"cfg\s*\([^]]*\btest\b[^]]*\)"
        r"|(?:[a-zA-Z0-9_]+::)*test(?:\s*\([^]]*\))?"
        r"|rstest(?:\s*\([^]]*\))?"
        r")\s*\]"
    )
    for match in test_attr.finditer(cleaned):
        start = match.start()
        item_pos = _skip_attributes(cleaned, match.end())
        brace = cleaned.find("{", item_pos)
        semi = cleaned.find(";", item_pos)
        if semi != -1 and (brace == -1 or semi < brace):
            end = semi + 1
        elif brace != -1:
            end = _find_matching_brace(cleaned, brace) + 1
        else:
            end = item_pos
        for idx in range(start, min(end, len(cleaned))):
            is_test_char[idx] = True
    prod = [cleaned[i] if (not is_test_char[i] or cleaned[i] == "\n") else " " for i in range(len(cleaned))]
    test = [cleaned[i] if (is_test_char[i] or cleaned[i] == "\n") else " " for i in range(len(cleaned))]
    return "".join(prod), "".join(test)


def _line_of(text, offset):
    return text.count("\n", 0, offset) + 1


def _has_allow(raw_lines, line_no, token):
    start = max(0, line_no - 3)
    end = min(len(raw_lines), line_no + 1)
    snippet = "\n".join(raw_lines[start:end]).lower()
    return token in snippet


def _parse_struct_decls(rel_path, raw_lines, prod_text):
    structs = {}
    pattern = re.compile(r"\bstruct\s+([A-Z][A-Za-z0-9_]*)(?:\s*<[^>{;]*>)?(?:\s*where\b[^{;]*)?\s*\{")
    for match in pattern.finditer(prod_text):
        name = match.group(1)
        open_brace = match.end() - 1
        close_brace = _find_matching_brace(prod_text, open_brace)
        struct_line = _line_of(prod_text, match.start())
        header_window = "\n".join(raw_lines[max(0, struct_line - 12):struct_line])
        allow_struct = "wbc:allow external-config" in header_window.lower()
        derived_deserialize = bool(re.search(r"#\s*\[\s*derive\s*\([^)]*\bDeserialize\b", header_window))
        body = prod_text[open_brace + 1:close_brace]
        fields = {}
        for fmatch in re.finditer(r"(?m)^\s*(?:pub(?:\([^)]*\))?\s+)?([a-z_][a-z0-9_]*)\s*:", body):
            fname = fmatch.group(1)
            fline = _line_of(prod_text, open_brace + 1 + fmatch.start())
            allow_field = allow_struct or derived_deserialize or _has_allow(raw_lines, fline, "wbc:allow external-config")
            fields[fname] = {"allow_external": allow_field, "loc": f"{rel_path}:{fline}:1"}
        if fields:
            structs[name] = fields
    return structs


def _owners_for_field(fname, text, structs):
    candidates = [sname for sname, fields in structs.items() if fname in fields]
    if len(candidates) <= 1:
        return candidates
    # Disambiguate shared field names using struct types referenced in the same file.
    mentioned = [sname for sname in candidates if re.search(rf"\b{re.escape(sname)}\b", text)]
    return mentioned if mentioned else candidates


def _scan_writes(rel_path, text, structs, out_writes):
    all_fields = {fname for fields in structs.values() for fname in fields}
    # 1. Field assignments and &mut borrows: .field = (not ==) or &mut ... .field
    for match in re.finditer(r"\.([a-z_][a-z0-9_]*)\s*(?:=(?!=)|\+=|-=|\*=|/=|\|=|&=)", text):
        fname = match.group(1)
        if fname in all_fields:
            loc = f"{rel_path}:{_line_of(text, match.start())}:1"
            for sname in _owners_for_field(fname, text, structs):
                out_writes.setdefault((sname, fname), []).append(loc)
    for match in re.finditer(r"&\s*mut\s+[A-Za-z0-9_.]+\.([a-z_][a-z0-9_]*)\b", text):
        fname = match.group(1)
        if fname in all_fields:
            loc = f"{rel_path}:{_line_of(text, match.start())}:1"
            for sname in _owners_for_field(fname, text, structs):
                out_writes.setdefault((sname, fname), []).append(loc)
    # 2. Struct literals: StructName { field: ..., other, .. }
    for sname, fields in structs.items():
        for match in re.finditer(rf"\b{re.escape(sname)}\s*\{{", text):
            open_brace = match.end() - 1
            close_brace = _find_matching_brace(text, open_brace)
            body = text[open_brace + 1:close_brace]
            # Split top-level comma items inside the struct literal.
            depth = 0
            start = 0
            for idx, ch in enumerate(body):
                if ch in "({[":
                    depth += 1
                elif ch in ")}]":
                    depth -= 1
                elif ch == "," and depth == 0:
                    chunk = body[start:idx].strip()
                    _record_struct_lit_field(rel_path, text, open_brace + 1 + start, sname, fields, chunk, out_writes)
                    start = idx + 1
            tail = body[start:].strip()
            if tail:
                _record_struct_lit_field(rel_path, text, open_brace + 1 + start, sname, fields, tail, out_writes)


def _record_struct_lit_field(rel_path, text, offset, sname, fields, chunk, out_writes):
    if not chunk or chunk.startswith(".."):
        return
    m = re.match(r"^([a-z_][a-z0-9_]*)\s*(?::|$)", chunk)
    if m and m.group(1) in fields:
        fname = m.group(1)
        loc = f"{rel_path}:{_line_of(text, offset)}:1"
        out_writes.setdefault((sname, fname), []).append(loc)


def _scan_prod_cond_reads(rel_path, prod_text, structs, out_reads):
    all_fields = {fname for fields in structs.values() for fname in fields}
    local_vars = {}
    for m in re.finditer(r"\blet\s+(?:mut\s+)?([a-z_][a-z0-9_]*)\s*(?::[^=;]+)?=\s*([^;]+);", prod_text):
        var, rhs = m.group(1), m.group(2)
        for fm in re.finditer(r"\.([a-z_][a-z0-9_]*)\b(?!\s*\()", rhs):
            fname = fm.group(1)
            if fname in all_fields:
                loc = f"{rel_path}:{_line_of(prod_text, m.start(2) + fm.start())}:1"
                local_vars.setdefault(var, []).append((fname, loc))

    for m in re.finditer(r"\b(?:if|while|match)\b([^{;]+)\{", prod_text):
        cond = m.group(1)
        base = m.start(1)
        for fm in re.finditer(r"\.([a-z_][a-z0-9_]*)\b(?!\s*\()", cond):
            fname = fm.group(1)
            if fname in all_fields:
                loc = f"{rel_path}:{_line_of(prod_text, base + fm.start())}:1"
                for sname in _owners_for_field(fname, prod_text, structs):
                    out_reads.setdefault((sname, fname), []).append(loc)
        for vm in re.finditer(r"\b([a-z_][a-z0-9_]*)\b", cond):
            var = vm.group(1)
            for fname, loc in local_vars.get(var, []):
                for sname in _owners_for_field(fname, prod_text, structs):
                    out_reads.setdefault((sname, fname), []).append(loc)


def audit_workspace(root, files):
    root = Path(root)
    rs_files = sorted(name for name in files if name.endswith(".rs"))
    parsed = []
    structs = {}
    has_overflow_test = False
    for rel in rs_files:
        raw = (root / rel).read_text(errors="replace")
        raw_lines = raw.splitlines()
        cleaned = _strip_comments_preserve_lines(raw)
        prod_text, test_text = _split_prod_and_test(rel, raw, cleaned)
        parsed.append((rel, raw_lines, prod_text, test_text))
        for sname, fields in _parse_struct_decls(rel, raw_lines, prod_text).items():
            bucket = structs.setdefault(sname, {})
            for fname, meta in fields.items():
                if fname in bucket:
                    bucket[fname]["allow_external"] = bucket[fname]["allow_external"] or meta["allow_external"]
                else:
                    bucket[fname] = meta
        test_fns = re.findall(r"\bfn\s+([a-z0-9_]+)\s*\(", test_text, re.I)
        if any(
            set(fn_name.lower().split("_")) & {"overflow", "overflows", "overflowed", "backpressure", "lossy", "drop", "drops", "dropped", "full", "saturated"}
            for fn_name in test_fns
        ) or re.search(r"\boverflow\b", test_text, re.I):
            has_overflow_test = True

    prod_reads, prod_writes, test_writes = {}, {}, {}
    diagnostics = []
    for rel, raw_lines, prod_text, test_text in parsed:
        if structs:
            _scan_writes(rel, prod_text, structs, prod_writes)
            _scan_writes(rel, test_text, structs, test_writes)
            _scan_prod_cond_reads(rel, prod_text, structs, prod_reads)

        # WBC-DET-2A: Ignored subscribe* Result in production code.
        for pattern in (
            r"\blet\s+_\s*=\s*[^;\n]*\bsubscribe[a-z0-9_]*\s*\(",
            r"\bsubscribe[a-z0-9_]*\s*\([^;\n]*\)\s*\.ok\s*\(\s*\)\s*;",
        ):
            for m in re.finditer(pattern, prod_text, re.I):
                line_no = _line_of(prod_text, m.start())
                if not _has_allow(raw_lines, line_no, "wbc:allow lossy-telemetry"):
                    loc = f"{rel}:{line_no}:1"
                    diagnostics.append({
                        "code": "WBC-DET-2",
                        "level": "error",
                        "message": f"Ignored subscribe result at {loc}. Handle the subscription error or annotate with '// wbc:allow lossy-telemetry'.",
                        "locations": [loc],
                        "rule_ids": ["ERR-02", "ASYNC-02"],
                    })

        # WBC-DET-2C: Silent non-blocking try_send drop without overflow test or allow annotation.
        for pattern in (
            r"\blet\s+_\s*=\s*[^;\n]*\.try_send\s*\(",
            r"\.try_send\s*\([^;\n]*\)\s*\.ok\s*\(\s*\)\s*;",
        ):
            for m in re.finditer(pattern, prod_text):
                line_no = _line_of(prod_text, m.start())
                if not has_overflow_test and not _has_allow(raw_lines, line_no, "wbc:allow lossy-telemetry"):
                    loc = f"{rel}:{line_no}:1"
                    diagnostics.append({
                        "code": "WBC-DET-2",
                        "level": "error",
                        "message": f"Silent lossy try_send drop at {loc} has no overflow test and no '// wbc:allow lossy-telemetry' annotation.",
                        "locations": [loc],
                        "rule_ids": ["ERR-02", "ASYNC-02"],
                    })

    # WBC-DET-1: prod conditional read >= 1, prod writes == 0, test writes >= 1.
    for key in sorted(prod_reads):
        sname, fname = key
        if prod_writes.get(key) or not test_writes.get(key):
            continue
        if structs[sname][fname]["allow_external"]:
            continue
        reads = sorted(set(prod_reads[key]))
        writes = sorted(set(test_writes[key]))
        diagnostics.append({
            "code": "WBC-DET-1",
            "level": "error",
            "message": (f"Struct field {sname}.{fname} is read in a production condition at {', '.join(reads)} "
                        f"with 0 production write sites, but written in tests at {', '.join(writes)}. "
                        "Wire it in production or annotate with '// wbc:allow external-config'."),
            "locations": reads + writes,
            "rule_ids": ["ARC-01", "TEST-02"],
        })

    return {"diagnostics": diagnostics, "gaps": []}
