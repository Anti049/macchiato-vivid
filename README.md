# Macchiato Vivid

Window and panel colors are [Catppuccin Macchiato](https://github.com/catppuccin/vscode), unchanged.
Syntax colors use the [Dracula](https://draculatheme.com) palette and role mapping, plus extra hues for the
tokens Dracula leaves white (properties, namespaces), so almost nothing shares a color:

| Token | Color |
|---|---|
| Keywords, operators, HTML tags | Dracula pink |
| Functions & methods | Dracula green |
| Decorators, HTML/JSX attributes (italic) | Dracula green |
| Types, classes (interfaces & type params italic) | Dracula cyan |
| Namespaces, modules, built-in objects (italic) | Dracula cyan |
| Strings | Dracula yellow |
| Numbers, booleans, enum members, readonly/const | Dracula purple |
| `this` / `self` (italic) | Dracula purple |
| Parameters (italic) | Dracula orange |
| Properties, fields, object keys | vivid blue |
| Escapes, regex, `${}` interpolation, directives | Dracula red |
| Variables | near-white |
| Punctuation / comments | Macchiato overlay2 / Dracula comment blue |

UI text and icons (sidebar, tabs, status bar, menus, git decorations, symbol icons, badges)
use the same vivid palette as the editor: each Catppuccin accent is swapped for its matching editor color,
and main UI text uses the editor's near-white.


![preview](preview.png)

## Rebuild

`build.py` pulls the latest official Macchiato theme (from a nearby `node_modules/@catppuccin/vscode`, or npm)
and regenerates `themes/macchiato-vivid-color-theme.json`. Tweak the `P` mapping, then:

```
uv run build.py
```

## Install

Search for **Macchiato Vivid** in the Extensions view, or:

```
code --install-extension anti049.macchiato-vivid
```

## Release a new version

1. Bump `version` in `package.json`.
2. Commit, then tag and push: `git tag v0.6.0 && git push --follow-tags`.
3. The Publish workflow rebuilds the theme and publishes it to the Marketplace.
