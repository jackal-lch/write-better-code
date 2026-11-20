"""Resolve direct module declarations within the selected library's compiler inputs."""
from dataclasses import dataclass
from pathlib import Path
import re
import unicodedata

from ...common import Gap, require


# rustc has already checked identifiers in these compiler inputs. Split at Rust
# punctuation and whitespace so newer letters and combining marks stay together.
NON_ASCII = r"[^\x00-\x7f\s\u200e\u200f]"
IDENT = re.compile(rf"(?:r\#)?(?:[A-Za-z_]|{NON_ASCII})(?:[A-Za-z_0-9]|{NON_ASCII})*")
# Keep strings, comments and balanced token trees opaque to item discovery.
TOKEN = re.compile(r"""(?P<skip>[\s\u200e\u200f]+|//[^\n]*)|(?P<block>/\*)|(?P<raw>(?:br|cr|r)(?P<hash>\#*)")|
    (?P<literal>(?:b|c)?"(?:\\.|[^"\\])*"|b?'(?:\\(?:u\{[\da-fA-F_]+\}|x[\da-fA-F]{2}|.)|[^'\\])')|"""
    + rf"(?P<word>{IDENT.pattern})|[0-9]\w*|.", re.S | re.X)
COMMENT_MARK = re.compile(r"/\*|\*/")
CLOSE = {"(": ")", "[": "]", "{": "}"}


@dataclass
class Group:
    delimiter: str
    tokens: list


def group(token, delimiter):
    return isinstance(token, Group) and token.delimiter == delimiter


def identifier(token):
    return isinstance(token, str) and IDENT.fullmatch(token) is not None


def nfc_path_if_alias(root, path):
    """Use NFC for each component only when both spellings identify the same object."""
    if unicodedata.is_normalized("NFC", str(path)):
        return path
    resolved = Path()
    for part in path.parts:
        actual = resolved / part
        composed = resolved / unicodedata.normalize("NFC", part)
        try:
            if actual != composed and (root / actual).samefile(root / composed):
                actual = composed
        except FileNotFoundError:
            pass
        resolved = actual
    return resolved


def tokenize(source):
    stack = [Group("", [])]
    pos = 0
    while pos < len(source):
        match = TOKEN.match(source, pos)
        value = match[0]
        pos = match.end()
        if match["skip"]:
            continue
        if match["word"]:
            # Rust compares identifiers in NFC. Keep combining marks in the word
            # token and preserve the original bytes of literals such as #[path].
            value = unicodedata.normalize("NFC", value)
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
    if len(tokens) == 1 and identifier(tokens[0]):
        if tokens[0] in ("true", "false"):
            return tokens[0] == "true"
        return tokens[0].removeprefix("r#") in cfg
    if (len(tokens) == 3 and identifier(tokens[0]) and tokens[1] == "=" and isinstance(tokens[2], str)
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


def attributes(tokens, start, cfg, *, inner=False):
    active, path = True, None
    unresolved = None
    while tokens[start:start + 1] == ["#"]:
        if inner != (tokens[start + 1:start + 2] == ["!"]):
            break
        start += 2 if inner else 1
        require(start < len(tokens) and group(tokens[start], "["), "Unresolved Rust attribute")
        attr = tokens[start].tokens
        start += 1
        if attr and ":" not in attr[:2] and attr[0] in ("doc", "allow", "warn", "deny", "forbid", "expect", "deprecated",
                                "inline", "must_use", "cold", "non_exhaustive", "repr", "test", "ignore", "should_panic"):
            continue
        if not inner and len(attr) == 2 and attr[0] == "cfg" and group(attr[1], "("):
            try:
                active &= cfg_value(attr[1].tokens, cfg)
            except Gap as error:
                unresolved = error
        elif (not inner and len(attr) == 3 and attr[:2] == ["path", "="] and path is None
              and isinstance(attr[2], str) and re.fullmatch(r'"[^"\\]*"', attr[2])):
            path = attr[2][1:-1]
        else:
            unresolved = Gap(f"Unresolved Rust attribute {attr[0] if attr else '(empty)'}")
    # A false cfg removes the entire item, including its other outer attributes.
    if inner and unresolved is not None:
        raise unresolved
    return start, active, path, unresolved


def item_macro(tokens, start):
    """Return the macro path and next item boundary for a delimited invocation."""
    index = start
    if tokens[index:index + 2] == [":", ":"]:
        index += 2
    while index < len(tokens):
        segment = tokens[index]
        if not identifier(segment):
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


def item_end(tokens, start):
    """Skip one non-module item in compiler-checked source."""
    kind = tokens[start]
    # A named constant has a type annotation. A const fn has a body.
    constant = kind == "const" and tokens[start + 2:start + 3] == [":"]
    semicolon_only = constant or kind in ("type", "use", "static")
    angle_depth = 0
    for index in range(start + 1, len(tokens)):
        token = tokens[index]
        # The tokenizer already groups nested parentheses, brackets and braces.
        if token == ";":
            return index + 1
        if semicolon_only:
            continue
        if token == "<":
            angle_depth += 1
        elif token == ">" and angle_depth and tokens[index - 1] != "-":
            angle_depth -= 1
        elif angle_depth == 0 and group(token, "{"):
            # A type macro can use braces. A function returning the never type ends in "! {body}".
            if tokens[index - 1] == "!" and identifier(tokens[index - 2]):
                continue
            return index + 1
    raise Gap(f"Cannot locate end of Rust {kind} item")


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
        index, _, _, _ = attributes(tokens, 0, cfg, inner=True)
        while index < len(tokens):
            index, active, override, unresolved = attributes(tokens, index, cfg)
            if active and unresolved is not None:
                yield None, f"{self.file}: {unresolved}"
                # Expansion can replace this item. Skip its original declaration,
                # then resume at the same item boundary used for disabled items.
                active = False
            if index == len(tokens):
                break
            visible = tokens[index] == "pub"
            if visible:
                index += 1
                if index < len(tokens) and group(tokens[index], "("):
                    index += 1
            if tokens[index:index + 1] == ["mod"]:
                name, body = tokens[index + 1:index + 3]
                require(body == ";" or group(body, "{"), f"Unresolved module declaration in {self.file}")
                index += 3
                if not active:
                    continue
                if not identifier(name):
                    yield None, f"Unsupported Rust module name in {self.file}"
                    continue
                name = name.removeprefix("r#")
                directory = self.directory / name
                if group(body, "{"):
                    if override is not None:
                        raise Gap("Unsupported path attribute on inline module " + name)
                    child = Module(self.file, directory, directory, body.tokens)
                else:
                    if override is None:
                        candidates = [directory.with_suffix(".rs"), directory / "mod.rs"]
                    else:
                        candidates = [self.path_base / override]
                    paths = [(root / p).resolve() for p in candidates]
                    require(all(p.is_relative_to(root) for p in paths), f"Module {name} uses external source")
                    relative = [nfc_path_if_alias(root, p.relative_to(root)) for p in paths]
                    selected = [p for p in relative if p in inputs]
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
                require(index + 1 < len(tokens) and identifier(tokens[index + 1]), f"Unresolved union item in {self.file}")
            if kind == "macro_rules":
                require(tokens[index + 1:index + 2] == ["!"] and identifier(tokens[index + 2])
                        and tokens[index + 2] != "macro_rules",
                        f"Unresolved macro definition in {self.file}")
            elif tokens[index + 1:index + 2] == ["!"]:
                raise Gap(f"Cannot enumerate modules from item macro {kind}! in {self.file}")
            if kind == ";":
                index += 1
                continue
            require(isinstance(kind, str) and kind in (
                "fn", "use", "struct", "enum", "impl", "trait", "type", "const", "static", "async",
                "unsafe", "extern", "union", "macro_rules"), f"Unresolved Rust item {kind!s} in {self.file}")
            index = item_end(tokens, index)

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
                attributes(tokens, 0, cfg, inner=True)
            result[name] = (entry.file if entry else None, resource.file, None)
        except (Gap, OSError) as error:
            result[name] = (None, resource.file, str(error))
    return result, gap
