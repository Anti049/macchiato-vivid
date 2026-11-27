"""
Builds themes/macchiato-vivid-color-theme.json.

Window/panel colors: taken unchanged from the official Catppuccin theme (@catppuccin/vscode).
Editor syntax colors: Dracula's palette and role mapping, with extra hues for properties and
namespaces so almost nothing shares a color.

Run with no arguments:  uv run build.py   (or: python build.py)
Uses a local node_modules/@catppuccin/vscode if one is nearby, otherwise downloads it from npm.
"""
import io
import json
import math
import tarfile
import urllib.request
from pathlib import Path

PKG = "@catppuccin/vscode"
FLAVOR = "macchiato"
HERE = Path(__file__).resolve().parent

# Default saturation boost for colors derived from Catppuccin (1.0 = unchanged)
CHROMA_BOOST = 1.3


# ----------------------------------------------------------------------------- source

def load_official() -> tuple[dict, str]:
    rel = Path("node_modules") / PKG / "themes" / f"{FLAVOR}.json"
    for start in (Path.cwd(), HERE):
        for d in (start, *start.parents):
            if (d / rel).is_file():
                print(f"using {d / rel}")
                pkg = json.loads((d / rel).parent.parent.joinpath("package.json").read_text("utf-8"))
                return json.loads((d / rel).read_text("utf-8")), pkg["version"]
    meta = json.load(urllib.request.urlopen(f"https://registry.npmjs.org/{PKG.replace('/', '%2F')}/latest"))
    print(f"downloading {PKG}@{meta['version']} from npm")
    data = urllib.request.urlopen(meta["dist"]["tarball"]).read()
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as tar:
        theme = json.loads(tar.extractfile(f"package/themes/{FLAVOR}.json").read())
    return theme, meta["version"]


# ----------------------------------------------------------------------------- color math (OKLCH)

def _hex_to_lin(h):
    def f(c):
        c /= 255
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return [f(int(h[i:i + 2], 16)) for i in (1, 3, 5)]


def _lin_to_hex(rgb):
    def g(x):
        x = max(0.0, min(1.0, x))
        return 12.92 * x if x <= 0.0031308 else 1.055 * x ** (1 / 2.4) - 0.055
    return "#" + "".join(f"{round(g(c) * 255):02x}" for c in rgb)


def to_oklch(h):
    r, g, b = _hex_to_lin(h)
    l = (0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b) ** (1 / 3)
    m = (0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b) ** (1 / 3)
    s = (0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b) ** (1 / 3)
    L = 0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s
    a = 1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s
    bb = 0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s
    return L, math.hypot(a, bb), math.degrees(math.atan2(bb, a)) % 360


def _oklch_to_lin(L, C, H):
    a, b = C * math.cos(math.radians(H)), C * math.sin(math.radians(H))
    l_ = (L + 0.3963377774 * a + 0.2158037573 * b) ** 3
    m_ = (L - 0.1055613458 * a - 0.0638541728 * b) ** 3
    s_ = (L - 0.0894841775 * a - 1.2914855480 * b) ** 3
    return [4.0767416621 * l_ - 3.3077115913 * m_ + 0.2309699292 * s_,
            -1.2684380046 * l_ + 2.6097574011 * m_ - 0.3413193965 * s_,
            -0.0041960863 * l_ - 0.7034186147 * m_ + 1.7076147010 * s_]


def from_oklch(L, C, H):
    # reduce chroma until the color fits in sRGB
    while C > 0:
        rgb = _oklch_to_lin(L, C, H)
        if all(-1e-4 <= c <= 1 + 1e-4 for c in rgb):
            break
        C -= 0.002
    return _lin_to_hex(_oklch_to_lin(L, max(C, 0), H))


def vivid(h, boost=CHROMA_BOOST):
    L, C, H = to_oklch(h)
    return from_oklch(L, C * boost, H)


# ----------------------------------------------------------------------------- palette

# Official Catppuccin Macchiato
CTP = {
    "rosewater": "#f4dbd6", "flamingo": "#f0c6c6", "pink": "#f5bde6", "mauve": "#c6a0f6",
    "red": "#ed8796", "maroon": "#ee99a0", "peach": "#f5a97f", "yellow": "#eed49f",
    "green": "#a6da95", "teal": "#8bd5ca", "sky": "#91d7e3", "sapphire": "#7dc4e4",
    "blue": "#8aadf4", "lavender": "#b7bdf8", "text": "#cad3f5", "subtext1": "#b8c0e0",
    "subtext0": "#a5adcb", "overlay2": "#939ab7", "overlay1": "#8087a2", "overlay0": "#6e738d",
}

# Official Dracula palette (https://draculatheme.com/contribute). Dracula's background (#282a36)
# is close to Macchiato's (#24273a), so its colors sit well on Catppuccin's window colors.
DRACULA = {
    "fg": "#f8f8f2", "comment": "#6272a4", "cyan": "#8be9fd", "green": "#50fa7b", "orange": "#ffb86c",
    "pink": "#ff79c6", "purple": "#bd93f9", "red": "#ff5555", "yellow": "#f1fa8c",
}

# Dracula's role mapping, plus a few extra hues so tokens Dracula leaves white get their own color.
P = {
    "keyword":   DRACULA["pink"],     # if, return, import, const, class
    "function":  DRACULA["green"],    # function and method names
    "type":      DRACULA["cyan"],     # classes, interfaces, type annotations
    "string":    DRACULA["yellow"],
    "constant":  DRACULA["purple"],   # numbers, booleans, null, enum members, readonly
    "property":  vivid(CTP["blue"], 1.6),        # object keys, fields (Dracula leaves these white)
    "attribute": DRACULA["green"],    # html/jsx attributes (italic)
    "parameter": DRACULA["orange"],
    "self":      DRACULA["purple"],   # this / self / super (italic)
    "namespace": DRACULA["cyan"],     # modules, namespaces, built-in objects (italic)
    "decorator": DRACULA["green"],    # @decorators, annotations (italic)
    "operator":  DRACULA["pink"],
    "special":   DRACULA["red"],      # escapes, regex, interpolation, directives
    "tag":       DRACULA["pink"],     # html tags (components use "type")
    "variable":  "#e6eafa",           # a touch brighter than Macchiato text, toward Dracula's fg
    "punct":     CTP["overlay2"],
    "comment":   "#7384b8",           # Dracula's comment blue, lifted for Macchiato's bluer background
    "invalid":   DRACULA["red"],
}


def rule(name, scopes, color, style=None):
    s = {"foreground": color}
    if style is not None:
        s["fontStyle"] = style
    return {"name": name, "scope": scopes, "settings": s}


TOKEN_COLORS = [
    rule("Default text", ["source", "text"], P["variable"]),
    rule("Comments", ["comment", "punctuation.definition.comment", "string.comment"], P["comment"], "italic"),
    rule("Doc comment tags", ["comment.block.documentation storage.type", "comment.block.documentation entity.name.type",
                              "storage.type.class.jsdoc", "comment keyword.codetag"], P["decorator"], "italic"),

    rule("Keywords", ["keyword", "storage.type", "storage.modifier", "keyword.other.using",
                      "keyword.other.import", "keyword.control.import", "keyword.control.from",
                      "keyword.control.export"], P["keyword"], ""),
    rule("Control flow", ["keyword.control", "keyword.operator.new", "keyword.operator.expression",
                          "keyword.operator.logical.python", "keyword.other.await"], P["keyword"], "italic"),
    rule("Operators", ["keyword.operator", "punctuation.accessor", "punctuation.separator.key-value",
                       "storage.type.function.arrow", "keyword.operator.type.annotation"], P["operator"], ""),
    rule("Punctuation", ["punctuation", "meta.brace", "punctuation.terminator", "punctuation.separator",
                         "meta.delimiter"], P["punct"]),

    rule("Strings", ["string", "punctuation.definition.string", "string.quoted", "string.template"], P["string"]),
    rule("Escapes, regex, interpolation", ["constant.character.escape", "string.regexp", "constant.other.character-class",
                                           "punctuation.definition.template-expression",
                                           "punctuation.section.embedded", "meta.interpolation punctuation",
                                           "string.interpolated punctuation"], P["special"]),
    rule("Constants", ["constant", "constant.numeric", "constant.language", "constant.other",
                       "variable.other.constant", "variable.other.enummember", "keyword.other.unit",
                       "support.constant"], P["constant"]),

    rule("Variables", ["variable", "variable.other", "meta.definition.variable", "variable.other.readwrite"],
         P["variable"]),
    rule("Parameters", ["variable.parameter", "meta.parameter", "variable.parameter.function"],
         P["parameter"], "italic"),
    rule("this / self", ["variable.language", "variable.language.this", "variable.language.self",
                         "variable.language.super", "variable.parameter.function.language.special.self"],
         P["self"], "italic"),
    rule("Properties", ["variable.other.property", "variable.other.object.property", "meta.object-literal.key",
                        "support.type.property-name", "entity.name.variable.field",
                        "variable.other.member", "meta.property-name"],
         P["property"]),
    rule("Attributes", ["entity.other.attribute-name"], P["attribute"], "italic"),
    rule("Built-in objects", ["support.variable", "support.constant.dom", "variable.other.object",
                              "support.class.console", "support.variable.property.dom"], P["variable"]),
    rule("Namespaces", ["entity.name.namespace", "entity.name.module", "entity.name.type.module",
                        "support.module", "meta.import variable.other.readwrite.alias",
                        "entity.name.scope-resolution", "support.type.object.module"], P["namespace"], "italic"),

    rule("Functions", ["entity.name.function", "support.function", "meta.function-call entity.name.function",
                       "variable.function", "entity.name.function.member", "support.function.builtin"],
         P["function"]),
    rule("Types", ["entity.name.type", "entity.name.class", "support.type", "support.class", "storage.type.cs",
                   "entity.other.inherited-class", "entity.name.type.interface", "storage.type.primitive",
                   "support.type.primitive", "entity.name.type.parameter"], P["type"]),
    rule("Interfaces & type parameters", ["entity.name.type.interface", "entity.name.type.parameter",
                                          "entity.name.type.type-parameter"], P["type"], "italic"),
    rule("Decorators & annotations", ["meta.decorator", "entity.name.function.decorator", "punctuation.decorator",
                                      "storage.type.annotation", "entity.name.label", "meta.attribute",
                                      "punctuation.definition.annotation"], P["decorator"], "italic"),

    rule("HTML / Svelte tags", ["entity.name.tag", "meta.tag.sgml"], P["tag"]),
    rule("Components", ["support.class.component", "entity.name.tag.component",
                        "entity.name.tag.svelte support.class.component"], P["type"]),
    rule("Tag punctuation", ["punctuation.definition.tag"], P["punct"]),
    rule("Directives (Vue/Svelte on:, bind:)", ["entity.other.attribute-name.directive",
                                                "punctuation.definition.keyword.svelte"], P["special"]),

    rule("CSS selectors", ["entity.other.attribute-name.class.css", "entity.other.attribute-name.id.css",
                           "entity.other.attribute-name.class", "entity.other.attribute-name.id"], P["type"]),
    rule("CSS pseudo", ["entity.other.attribute-name.pseudo-class", "entity.other.attribute-name.pseudo-element"],
         P["special"]),
    rule("CSS properties", ["support.type.property-name.css", "support.type.vendored.property-name",
                            "variable.css", "variable.scss", "variable.argument.css"], P["property"]),
    rule("CSS values", ["support.constant.property-value", "support.constant.font-name",
                        "constant.other.color"], P["constant"]),
    rule("CSS at-rules", ["keyword.control.at-rule", "punctuation.definition.keyword.css"], P["keyword"]),

    rule("JSON / YAML / TOML keys", ["support.type.property-name.json", "entity.name.tag.yaml",
                                     "support.type.property-name.toml", "keyword.key.toml"], P["property"]),

    rule("Markdown headings", ["markup.heading", "entity.name.section"], DRACULA["purple"], "bold"),
    rule("Markdown bold", ["markup.bold"], DRACULA["orange"], "bold"),
    rule("Markdown italic", ["markup.italic"], DRACULA["yellow"], "italic"),
    rule("Markdown code", ["markup.inline.raw", "markup.fenced_code", "markup.raw"], DRACULA["green"]),
    rule("Markdown links", ["markup.underline.link", "string.other.link"], DRACULA["cyan"], "underline"),
    rule("Markdown quote", ["markup.quote"], CTP["subtext0"], "italic"),
    rule("Markdown list", ["punctuation.definition.list.begin.markdown"], P["property"]),
    rule("Diff inserted", ["markup.inserted"], DRACULA["green"]),
    rule("Diff deleted", ["markup.deleted"], DRACULA["red"]),
    rule("Diff changed", ["markup.changed"], DRACULA["orange"]),
    rule("Invalid", ["invalid", "invalid.illegal"], P["invalid"], "underline"),
]

SEMANTIC = {
    "variable": P["variable"],
    "variable.readonly": P["constant"],
    "variable.defaultLibrary": {"foreground": P["namespace"], "italic": True},
    "variable.readonly.defaultLibrary": {"foreground": P["namespace"], "italic": True},
    "property": P["property"],
    "property.readonly": P["property"],
    "parameter": {"foreground": P["parameter"], "italic": True},
    "function": P["function"],
    "method": P["function"],
    "function.defaultLibrary": P["function"],
    "class": P["type"],
    "class.defaultLibrary": P["type"],
    "struct": P["type"],
    "enum": P["type"],
    "type": P["type"],
    "interface": {"foreground": P["type"], "italic": True},
    "typeParameter": {"foreground": P["type"], "italic": True},
    "enumMember": P["constant"],
    "namespace": {"foreground": P["namespace"], "italic": True},
    "decorator": {"foreground": P["decorator"], "italic": True},
    "annotation": {"foreground": P["decorator"], "italic": True},
    "label": P["decorator"],
    "macro": P["special"],
    "regexp": P["special"],
    "operator": P["operator"],
    "keyword": P["keyword"],
    "selfKeyword": {"foreground": P["self"], "italic": True},
    "string": P["string"],
    "number": P["constant"],
    "boolean": P["constant"],
    "comment": {"foreground": P["comment"], "italic": True},
    "class.builtin:python": P["type"],
    "variable.typeHint:python": P["type"],
    "function.decorator:python": {"foreground": P["decorator"], "italic": True},
}


# ----------------------------------------------------------------------------- UI text

# Every window color for text or icons (keys containing "foreground" or "icon", plus chart colors)
# is snapped to the same vivid palette the editor uses, so the UI and the code match.
UI_ACCENTS = {
    "rosewater": DRACULA["pink"],   "flamingo": DRACULA["pink"],   "pink": DRACULA["pink"],
    "mauve":     DRACULA["purple"], "red":      DRACULA["red"],    "maroon": DRACULA["red"],
    "peach":     DRACULA["orange"], "yellow":   DRACULA["yellow"], "green": DRACULA["green"],
    "teal":      DRACULA["cyan"],   "sky":      DRACULA["cyan"],   "sapphire": DRACULA["cyan"],
    "blue":      P["property"],     "lavender": P["property"],
}
UI_TEXT = P["variable"]       # main UI text: same near-white as editor text
UI_TEXT_LIFT = 0.06           # OKLCH lightness added to dimmer grey text (inactive tabs, descriptions)


def _oklab(h):
    L, C, H = to_oklch(h)
    return L, C * math.cos(math.radians(H)), C * math.sin(math.radians(H))


_ACCENT_LAB = {name: _oklab(CTP[name]) for name in UI_ACCENTS}


def vivid_ui(value):
    if not (isinstance(value, str) and value.startswith("#") and len(value) in (7, 9)):
        return value
    rgb, alpha = value[:7], value[7:]
    L, C, H = to_oklch(rgb)
    if C >= 0.06:                       # accent: swap for the editor's matching vivid color
        lab = _oklab(rgb)
        name = min(_ACCENT_LAB, key=lambda n: sum((a - b) ** 2 for a, b in zip(lab, _ACCENT_LAB[n])))
        out = UI_ACCENTS[name]
    elif L >= to_oklch(CTP["text"])[0] - 0.01:   # main text
        out = UI_TEXT
    elif L > 0.5:                       # dimmer grey text: brighter, slightly more tinted
        out = from_oklch(min(L + UI_TEXT_LIFT, 0.95), C * 1.2, H)
    else:                               # dark text on colored buttons/badges: leave for contrast
        out = rgb
    return out + alpha


def _is_text_or_icon(key):
    k = key.lower()
    return ("foreground" in k or "icon" in k or k.startswith("charts.")) and not k.startswith("terminal")


# Outline / breadcrumb / autocomplete icons use exactly the editor's color for that kind of symbol
SYMBOL_ROLES = {
    "function": "function", "method": "function", "constructor": "function",
    "class": "type", "interface": "type", "struct": "type", "enumerator": "type", "typeParameter": "type",
    "namespace": "namespace", "module": "namespace", "package": "namespace", "object": "namespace",
    "variable": "variable", "text": "variable", "reference": "variable", "file": "variable", "folder": "variable",
    "property": "property", "field": "property", "key": "property",
    "constant": "constant", "number": "constant", "boolean": "constant", "null": "constant",
    "enumeratorMember": "constant", "unit": "constant", "color": "constant",
    "keyword": "keyword", "operator": "operator", "event": "keyword",
    "string": "string", "snippet": "special", "array": "type",
}


def vivid_ui_colors(colors):
    out = {k: vivid_ui(v) if _is_text_or_icon(k) else v for k, v in colors.items()}
    for sym, role in SYMBOL_ROLES.items():
        out[f"symbolIcon.{sym}Foreground"] = P[role]
    return out


# ----------------------------------------------------------------------------- terminal

# Same colors as the "Dracula Macchiato" scheme in Windows Terminal
# (Windows Terminal's "purple" is VS Code's "magenta")
TERMINAL = {
    "terminal.background": "#24273a",
    "terminal.foreground": "#f8f8f2",
    "terminalCursor.foreground": "#f4dbd6",
    "terminal.selectionBackground": "#5b6078",
    "terminal.ansiBlack": "#494d64",   "terminal.ansiBrightBlack": "#5b6078",
    "terminal.ansiRed": "#ff5555",     "terminal.ansiBrightRed": "#ff6e6e",
    "terminal.ansiGreen": "#50fa7b",   "terminal.ansiBrightGreen": "#69ff94",
    "terminal.ansiYellow": "#f1fa8c",  "terminal.ansiBrightYellow": "#ffffa5",
    "terminal.ansiBlue": "#bd93f9",    "terminal.ansiBrightBlue": "#d6acff",
    "terminal.ansiMagenta": "#ff79c6", "terminal.ansiBrightMagenta": "#ff92df",
    "terminal.ansiCyan": "#8be9fd",    "terminal.ansiBrightCyan": "#a4ffff",
    "terminal.ansiWhite": "#f8f8f2",   "terminal.ansiBrightWhite": "#ffffff",
}


# ----------------------------------------------------------------------------- build

def main():
    official, version = load_official()
    theme = {
        "$schema": "vscode://schemas/color-theme",
        "name": "Macchiato Vivid",
        "type": "dark",
        "semanticHighlighting": True,
        "colors": {**vivid_ui_colors(official["colors"]), **TERMINAL},
        "tokenColors": TOKEN_COLORS,
        "semanticTokenColors": SEMANTIC,
    }
    out = HERE / "themes" / "macchiato-vivid-color-theme.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(theme, indent=2), "utf-8")
    print(f"wrote {out.name} (window colors from {PKG}@{version}, {len(official['colors'])} entries)")
    for k, v in P.items():
        print(f"  {k:10} {v}")


if __name__ == "__main__":
    main()
