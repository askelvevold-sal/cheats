# cheats

Personal cheat sheets — vim, git, regex, systemd — with a filter on every page and search across all sheets.

## 📗 **[Open the cheat sheets →](https://askelvevold-sal.github.io/cheats/)**

## How it works

- `data/*.json` — one file per sheet. Each sheet has sections; each section has rows of `keys` + `desc` (+ optional `sub` detail line, `tag` badge, section `tip`).
- `generate.py` — turns the data files into static HTML in `docs/`.
- `docs/` — the generated site, served by GitHub Pages. Committed so Pages needs no build step.

Markup in any text field: `` [[x]] `` renders as a keyboard key, `` `x` `` renders as a command.

## Editing

1. Edit a file in `data/` (or add a new one — it's picked up automatically; new slugs can be added to the ordering list at the bottom of `generate.py`).
2. Regenerate and push:

```
python generate.py
git add -A && git commit -m "Update sheets" && git push
```

The site updates a minute or so after pushing.

## Machine setup

Editor/VSCode setup for a new machine lives in the [Neovim setup guide artifact](https://claude.ai/code/artifact/6d0d2a82-95be-44c9-be3f-cc0453a81275).
