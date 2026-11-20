"""Resolve direct module declarations within the selected library's compiler inputs."""
from dataclasses import dataclass
from pathlib import Path
import re

from ...common import Gap, require


# Keep strings, comments and balanced token trees opaque to item discovery.
TOKEN = re.compile(r"""(?P<skip>\s+|//[^\n]*)|(?P<block>/\*)|(?P<raw>(?:br|cr|r)(?P<hash>\#*)")|
    (?P<literal>(?:b|c)?"(?:\\.|[^"\\])*"|b?'(?:\\(?:u\{[\da-fA-F_]+\}|x[\da-fA-F]{2}|.)|[^'\\])')|
    (?:r\#)?\w+|.""", re.S | re.X)
COMMENT_MARK = re.compile(r"/\*|\*/")
IDENT = re.compile(r"(?:r#)?[A-Za-z_][A-Za-z_0-9]*\Z")
CLOSE = {"(": ")", "[": "]", "{": "}"}


@dataclass
class Group:
    delimiter: str
    tokens: list


def group(token, delimiter):
    return isinstance(token, Group) and token.delimiter == delimiter


def tokenize(source):
    stack = [Group("", [])]
    pos = 0
    while pos < len(source):
        match = TOKEN.match(source, pos)
        value = match[0]
        pos = match.end()
        if match["skip"]:
            continue
        if match["block"]:
            depth = 1
            for mark in COMMENT_MARK.finditer(source, pos):
                depth += 1 if mark[0] == "/*" else -1
                if depth == 0:
                    pos = mark.end()
                    break
            require(depth == 0, "Unclosed Rust comment")
            continue
        if match["raw"]:
            end = '"' + match["hash"]
            stop = source.find(end, pos)
            require(stop >= 0, "Unclosed Rust raw string")
            pos = stop + len(end)
            value = "<raw literal>"
        if value in CLOSE:
            item = Group(value, [])
            stack[-1].tokens.append(item)
            stack.append(item)
        elif value in CLOSE.values():
            require(len(stack) > 1 and CLOSE[stack[-1].delimiter] == value, "Unexpected Rust delimiter")
            stack.pop()
        else:
            stack[-1].tokens.append(value)
    require(len(stack) == 1, "Unclosed Rust delimiter")
    return stack[0].tokens


def cfg_value(tokens, cfg):
    if len(tokens) == 1 and isinstance(tokens[0], str) and IDENT.fullmatch(tokens[0]):
        if tokens[0] in ("true", "false"):
            return tokens[0] == "true"
        return tokens[0].removeprefix("r#") in cfg
    if (len(tokens) == 3 and isinstance(tokens[0], str) and IDENT.fullmatch(tokens[0]) and tokens[1] == "=" and isinstance(tokens[2], str)
            and re.fullmatch(r'"[\w.-]*"', tokens[2])):
        return "".join(tokens).removeprefix("r#") in cfg
    if len(tokens) == 2 and tokens[0] in ("not", "any", "all") and group(tokens[1], "("):
        values, part = [], []
        for token in tokens[1].tokens + [","]:
            if token == ",":
                if part:
                    values.append(cfg_value(part, cfg))
                part = []
            else:
                part.append(token)
        if tokens[0] == "not":
            require(len(values) == 1, "Unresolved not() condition")
            return not values[0]
        return any(values) if tokens[0] == "any" else all(values)
    raise Gap("Unsupported Rust cfg condition")


def attributes(tokens, start, cfg):
    active, path = True, None
    while tokens[start:start + 1] == ["#"]:
        start += 1
        inner = tokens[start:start + 1] == ["!"]
        start += int(inner)
        require(start < len(tokens) and group(tokens[start], "["), "Unresolved Rust attribute")
        attr = tokens[start].tokens
        start += 1
        if attr and ":" not in attr[:2] and attr[0] in ("doc", "allow", "warn", "deny", "forbid", "expect", "deprecated",
                                "inline", "must_use", "cold", "non_exhaustive", "repr", "test", "ignore", "should_panic"):
            continue
        if not inner and len(attr) == 2 and attr[0] == "cfg" and group(attr[1], "("):
            active &= cfg_value(attr[1].tokens, cfg)
        elif (not inner and len(attr) == 3 and attr[:2] == ["path", "="] and path is None
              and isinstance(attr[2], str) and re.fullmatch(r'"[^"\\]*"', attr[2])):
            path = attr[2][1:-1]
        else:
            raise Gap(f"Unresolved Rust attribute {attr[0] if attr else '(empty)'}")
    return start, active, path


def item_macro(tokens, start):
    """Return the macro path and next item boundary for a delimited invocation."""
    index = start
    if tokens[index:index + 2] == [":", ":"]:
        index += 2
    while index < len(tokens):
        segment = tokens[index]
        if not isinstance(segment, str) or not segment.removeprefix("r#").isidentifier():
            return None
        index += 1
        if tokens[index:index + 2] != [":", ":"]:
            break
        index += 2
    if tokens[index:index + 1] != ["!"] or index + 1 >= len(tokens):
        return None
    arguments = tokens[index + 1]
    if not isinstance(arguments, Group):
        return None
    end = index + 2
    if tokens[end:end + 1] == [";"]:
        end += 1
    elif arguments.delimiter != "{":
        return None
    return "".join(tokens[start:index]), end


@dataclass
class Module:
    file: Path
    directory: Path
    path_base: Path
    body: list | None = None

    def tokens(self, root):
        return self.body if self.body is not None else tokenize((root / self.file).read_text(encoding="utf-8-sig"))

    def declarations(self, root, cfg, inputs):
        tokens = self.tokens(root)
        index = 0
        while index < len(tokens):
            index, active, override = attributes(tokens, index, cfg)
            if index == len(tokens):
                break
            visible = tokens[index] == "pub"
            if visible:
                index += 1
                if index < len(tokens) and group(tokens[index], "("):
                    index += 1
            if tokens[index:index + 1] == ["mod"]:
                name, body = tokens[index + 1:index + 3]
                require(isinstance(name, str) and IDENT.fullmatch(name), "Unsupported Rust module name")
                name = name.removeprefix("r#")
                index += 3
                if not active:
                    continue
                directory = self.directory / name
                if group(body, "{"):
                    if override is not None:
                        raise Gap("Unsupported path attribute on inline module " + name)
                    child = Module(self.file, directory, directory, body.tokens)
                else:
                    require(body == ";", f"Unresolved declaration of mod {name}")
                    if override is None:
                        candidates = [directory.with_suffix(".rs"), directory / "mod.rs"]
                    else:
                        candidates = [self.path_base / override]
                    paths = [(root / p).resolve() for p in candidates]
                    require(all(p.is_relative_to(root) for p in paths), f"Module {name} uses external source")
                    selected = [p.relative_to(root) for p in paths if p.relative_to(root) in inputs]
                    require(len(selected) == 1, f"Cannot resolve mod {name} in library compiler inputs: {candidates}")
                    source = selected[0]
                    child = Module(source, source.parent if override is not None else directory, source.parent)
                yield name, child
                continue
            invocation = item_macro(tokens, index)
            if invocation:
                name, index = invocation
                if active:
                    yield None, f"Cannot enumerate modules from item macro {name}! in {self.file}"
                continue
            # These items cannot declare sibling modules. Skip only whole, balanced items.
            kind = tokens[index]
            if active and visible and kind == "use":
                yield None, f"Cannot resolve re-exported module names in {self.file}"
            if kind == "union":
                require(index + 1 < len(tokens) and isinstance(tokens[index + 1], str)
                        and IDENT.fullmatch(tokens[index + 1]), f"Unresolved union item in {self.file}")
            if kind == "macro_rules":
                require(tokens[index + 1:index + 2] == ["!"] and isinstance(tokens[index + 2], str)
                        and IDENT.fullmatch(tokens[index + 2]) and tokens[index + 2] != "macro_rules",
                        f"Unresolved macro definition in {self.file}")
            elif tokens[index + 1:index + 2] == ["!"]:
                raise Gap(f"Cannot enumerate modules from item macro {kind}! in {self.file}")
            if kind == ";":
                index += 1
                continue
            require(isinstance(kind, str) and kind in (
                "fn", "use", "struct", "enum", "impl", "trait", "type", "const", "static", "async",
                "unsafe", "extern", "union", "macro_rules"), f"Unresolved Rust item {kind!s} in {self.file}")
            index += 1
            while index < len(tokens):
                token = tokens[index]
                index += 1
                if token == ";" or group(token, "{"):
                    break

    def children(self, root, cfg, inputs):
        found = {}
        gaps = []
        try:
            for name, child in self.declarations(root, cfg, inputs):
                if name is None:
                    gaps.append(child)
                else:
                    found[name] = child
        except (Gap, OSError) as error:
            gaps.append(f"{self.file}: {error}")
        return found, " ".join(dict.fromkeys(gaps)) or None


def entries(root, library, resources, cfg, inputs, entry_filename):
    require(resources.is_relative_to(library.parent) and resources != library.parent,
            f"Cannot map {resources} to an endpoint module below {library.parent}")
    require(library in inputs, f"Library root {library} missing from compiler inputs")
    node = Module(library, library.parent, library.parent)
    for part in resources.relative_to(library.parent).parts:
        children, gap = node.children(root, cfg, inputs)
        node = children.get(part)
        if node is None:
            return {}, gap
    result = {}
    children, gap = node.children(root, cfg, inputs)
    for name, resource in children.items():
        canonical = resources / name / entry_filename
        try:
            if resource.file == canonical and resource.body is None:
                entry = resource
            else:
                modules, missing = resource.children(root, cfg, inputs)
                entry = modules.get(canonical.stem) or next((m for m in modules.values()
                                                            if m.body is None and m.file == canonical), None)
                if entry is None and missing:
                    raise Gap(missing)
            if entry is not None:
                # Inner attributes can remove or transform even an outlined module.
                tokens = entry.tokens(root)
                if tokens[:2] == ["#", "!"]:
                    attributes(tokens, 0, cfg)
            result[name] = (entry.file if entry else None, resource.file, None)
        except (Gap, OSError) as error:
            result[name] = (None, resource.file, str(error))
    return result, gap
