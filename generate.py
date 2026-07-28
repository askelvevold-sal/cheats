"""Generate static cheat-sheet pages from data/*.json into docs/.

Usage: python generate.py

Row markup mini-syntax (in "keys", "desc", "sub", "tip", "note" fields):
    [[x]]   -> a keyboard key   <kbd>x</kbd>
    `x`     -> a command        <code class="cmd">x</code>
"""

import json
import html
import re
from pathlib import Path

ROOT = Path(__file__).parent
DATA = ROOT / "data"
OUT = ROOT / "docs"

SITE_TITLE = "Cheat Sheets"

# tag value -> (css class, label)
TAGS = {
    "custom": ("custom", "custom"),
    "flash": ("plugin", "flash"),
    "surround": ("plugin", "surround"),
}

CSS = """
  :root {
    --bg: #F3F5F4; --card: #FFFFFF; --ink: #1C2422; --muted: #5B6663;
    --accent: #0E7466; --accent-soft: #0E74661A;
    --key-bg: #FAFCFB; --key-border: #CDD6D3; --key-shadow: #B9C4C0;
    --custom-bg: #FDF3E3; --custom-ink: #96570A;
    --plugin-bg: #EDEAF8; --plugin-ink: #5B4AA8;
    --rule: #E2E7E5; --code-bg: #EEF2F1;
  }
  @media (prefers-color-scheme: dark) {
    :root {
      --bg: #101615; --card: #18201E; --ink: #E4EAE8; --muted: #8B9793;
      --accent: #4CC7B4; --accent-soft: #4CC7B41F;
      --key-bg: #202A28; --key-border: #34423E; --key-shadow: #0B100F;
      --custom-bg: #3A2C12; --custom-ink: #E8B15C;
      --plugin-bg: #292344; --plugin-ink: #B3A5F0;
      --rule: #26302D; --code-bg: #1F2927;
    }
  }
  * { box-sizing: border-box; }
  body { margin: 0; background: var(--bg); color: var(--ink);
         font: 15px/1.5 "Segoe UI", system-ui, -apple-system, sans-serif; }
  main { max-width: 1180px; margin: 0 auto; padding: 28px 20px 64px; }
  header { display: flex; flex-wrap: wrap; align-items: baseline; gap: 8px 16px; margin-bottom: 6px; }
  h1 { font-size: 1.5rem; font-weight: 650; margin: 0; letter-spacing: -0.01em; }
  .sub { color: var(--muted); font-size: 0.9rem; }
  a.back { color: var(--accent); text-decoration: none; font-size: 0.9rem; margin-right: auto; order: -1; flex-basis: 100%; }
  a.back:hover { text-decoration: underline; }
  .filter-wrap { position: sticky; top: 0; z-index: 5; background: var(--bg); padding: 10px 0 14px; }
  #filter { width: 100%; padding: 10px 14px; font: inherit; color: var(--ink);
            background: var(--card); border: 1px solid var(--rule); border-radius: 8px; }
  #filter:focus { outline: 2px solid var(--accent); outline-offset: -1px; }
  #filter::placeholder { color: var(--muted); }
  .grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(330px, 1fr));
          gap: 16px; align-items: start; }
  .card { background: var(--card); border: 1px solid var(--rule); border-radius: 10px;
          padding: 16px 18px 12px; }
  .card.featured { grid-column: 1 / -1; border-left: 3px solid var(--accent); }
  .card h2 { font-size: 0.78rem; font-weight: 650; letter-spacing: 0.08em;
             text-transform: uppercase; color: var(--accent); margin: 0 0 10px; }
  .card h2 .note { color: var(--muted); font-weight: 400; letter-spacing: 0; text-transform: none; margin-left: 6px; }
  .row { display: grid; grid-template-columns: 168px 1fr; gap: 12px; padding: 5px 0;
         border-top: 1px solid var(--rule); align-items: baseline; }
  .row:first-of-type { border-top: none; }
  .card.featured .row { grid-template-columns: 280px 1fr; }
  .row .desc { color: var(--ink); }
  .row .desc small { color: var(--muted); display: block; font-size: 0.82rem; }
  kbd, code.cmd { font-family: Consolas, "Cascadia Mono", ui-monospace, monospace; font-size: 0.86rem; }
  kbd { display: inline-block; padding: 1px 7px 2px; background: var(--key-bg);
        border: 1px solid var(--key-border); border-bottom-width: 2px;
        border-bottom-color: var(--key-shadow); border-radius: 5px; white-space: nowrap; }
  code.cmd { background: var(--code-bg); padding: 2px 7px; border-radius: 5px; }
  .tag { display: inline-block; font-size: 0.68rem; font-weight: 600; letter-spacing: 0.04em;
         padding: 1px 7px; border-radius: 99px; vertical-align: 2px; margin-left: 6px; }
  .tag.custom { background: var(--custom-bg); color: var(--custom-ink); }
  .tag.plugin { background: var(--plugin-bg); color: var(--plugin-ink); }
  .tip { margin-top: 12px; padding: 9px 12px; background: var(--accent-soft);
         border-radius: 7px; font-size: 0.86rem; color: var(--ink); }
  .tip code.cmd { background: transparent; padding: 0; }
  .hidden { display: none; }
  .no-results { color: var(--muted); text-align: center; padding: 40px 0; }

  /* index page */
  .sheets { display: grid; grid-template-columns: repeat(auto-fill, minmax(250px, 1fr)); gap: 16px; }
  a.sheet { display: block; background: var(--card); border: 1px solid var(--rule);
            border-radius: 10px; padding: 18px; text-decoration: none; color: var(--ink); }
  a.sheet:hover { border-color: var(--accent); }
  a.sheet .icon { font-size: 1.6rem; display: block; margin-bottom: 8px; }
  a.sheet h2 { font-size: 1.05rem; margin: 0 0 4px; }
  a.sheet p { margin: 0; color: var(--muted); font-size: 0.86rem; }
  a.sheet .count { display: block; margin-top: 10px; color: var(--accent); font-size: 0.78rem;
                   font-weight: 600; letter-spacing: 0.05em; text-transform: uppercase; }
  #results { margin-bottom: 20px; }
  .hit { display: block; background: var(--card); border: 1px solid var(--rule); border-radius: 8px;
         padding: 9px 14px; margin-bottom: 6px; text-decoration: none; color: var(--ink); }
  .hit:hover { border-color: var(--accent); }
  .hit .where { color: var(--muted); font-size: 0.8rem; margin-left: 8px; }
  @media (max-width: 560px) { .row, .card.featured .row { grid-template-columns: 1fr; gap: 2px; } }
"""

PAGE_JS = """
  const filter = document.getElementById("filter");
  const cards = Array.from(document.querySelectorAll(".card"));
  const noResults = document.getElementById("noResults");
  filter.addEventListener("input", () => {
    const q = filter.value.trim().toLowerCase();
    let anyVisible = false;
    for (const card of cards) {
      const rows = Array.from(card.querySelectorAll(".row"));
      const titleMatch = card.querySelector("h2").textContent.toLowerCase().includes(q);
      let cardHasVisible = false;
      for (const row of rows) {
        const show = q === "" || titleMatch || row.textContent.toLowerCase().includes(q);
        row.classList.toggle("hidden", !show);
        if (show) cardHasVisible = true;
      }
      const tip = card.querySelector(".tip");
      if (tip) tip.classList.toggle("hidden", q !== "" && !titleMatch);
      card.classList.toggle("hidden", !cardHasVisible);
      if (cardHasVisible) anyVisible = true;
    }
    noResults.classList.toggle("hidden", anyVisible);
  });
"""

INDEX_JS = """
  const filter = document.getElementById("filter");
  const results = document.getElementById("results");
  const sheets = document.getElementById("sheets");
  filter.addEventListener("input", () => {
    const q = filter.value.trim().toLowerCase();
    results.innerHTML = "";
    sheets.classList.toggle("hidden", q !== "");
    if (q === "") return;
    const hits = SEARCH.filter(e => (e.k + " " + e.d + " " + e.s).toLowerCase().includes(q)).slice(0, 40);
    if (!hits.length) {
      results.innerHTML = '<p class="no-results">No matches across any sheet.</p>';
      return;
    }
    for (const h of hits) {
      const a = document.createElement("a");
      a.className = "hit";
      a.href = h.h;
      a.innerHTML = "<strong>" + h.k + "</strong> — " + h.d +
                    '<span class="where">' + h.s + "</span>";
      results.appendChild(a);
    }
  });
"""


def fmt(text):
    """Escape HTML, then expand the [[kbd]] and `cmd` mini-syntax."""
    esc = html.escape(text)
    esc = re.sub(r"\[\[(.+?)\]\]", r"<kbd>\1</kbd>", esc)
    esc = re.sub(r"`(.+?)`", r'<code class="cmd">\1</code>', esc)
    return esc


def plain(text):
    """Strip mini-syntax for the search index."""
    return text.replace("[[", "").replace("]]", "").replace("`", "")


def favicon(icon):
    return (
        "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' "
        "viewBox='0 0 100 100'%3E%3Ctext y='.9em' font-size='90'%3E"
        + icon
        + "%3C/text%3E%3C/svg%3E"
    )


def shell(title, icon, body, script):
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<link rel="icon" href="{favicon(icon)}">
<style>{CSS}</style>
</head>
<body>
<main>
{body}
</main>
<script>{script}</script>
</body>
</html>
"""


def render_row(row):
    keys = fmt(row["keys"])
    if "tag" in row:
        cls, label = TAGS[row["tag"]]
        keys += f'<span class="tag {cls}">{label}</span>'
    desc = fmt(row["desc"])
    if "sub" in row:
        desc += f"<small>{fmt(row['sub'])}</small>"
    return (
        f'<div class="row"><span class="keys">{keys}</span>'
        f'<span class="desc">{desc}</span></div>'
    )


def render_sheet(sheet):
    parts = [
        '<header><a class="back" href="index.html">&larr; all sheets</a>',
        f"<h1>{fmt(sheet['title'])}</h1>",
        f'<span class="sub">{fmt(sheet["subtitle"])}</span></header>',
        '<div class="filter-wrap"><input id="filter" type="search" '
        f'placeholder="Filter {html.escape(sheet["title"])}…" aria-label="Filter commands"></div>',
        '<div class="grid">',
    ]
    for section in sheet["sections"]:
        featured = " featured" if section.get("featured") else ""
        note = (
            f'<span class="note">&mdash; {fmt(section["note"])}</span>'
            if "note" in section
            else ""
        )
        parts.append(f'<section class="card{featured}"><h2>{fmt(section["title"])}{note}</h2>')
        parts.extend(render_row(r) for r in section["rows"])
        if "tip" in section:
            parts.append(f'<div class="tip">{fmt(section["tip"])}</div>')
        parts.append("</section>")
    parts.append("</div>")
    parts.append('<p class="no-results hidden" id="noResults">No matches &mdash; try a different word.</p>')
    return shell(f"{sheet['title']} — Cheat Sheet", sheet["icon"], "\n".join(parts), PAGE_JS)


def render_index(sheets):
    search_entries = []
    cards = []
    for sheet in sheets:
        count = sum(len(s["rows"]) for s in sheet["sections"])
        cards.append(
            f'<a class="sheet" href="{sheet["slug"]}.html">'
            f'<span class="icon">{sheet["icon"]}</span>'
            f"<h2>{fmt(sheet['title'])}</h2><p>{fmt(sheet['subtitle'])}</p>"
            f'<span class="count">{count} commands</span></a>'
        )
        for section in sheet["sections"]:
            for row in section["rows"]:
                search_entries.append(
                    {
                        "k": plain(row["keys"]),
                        "d": plain(row["desc"]),
                        "s": sheet["title"],
                        "h": f"{sheet['slug']}.html",
                    }
                )
    body = "\n".join(
        [
            f"<header><h1>{SITE_TITLE}</h1>",
            '<span class="sub">personal command reference &mdash; type below to search every sheet at once</span></header>',
            '<div class="filter-wrap"><input id="filter" type="search" '
            'placeholder="Search all sheets… try “replace”, “undo commit”, “follow logs”" '
            'aria-label="Search all sheets"></div>',
            '<div id="results"></div>',
            f'<div class="sheets" id="sheets">{"".join(cards)}</div>',
        ]
    )
    script = "const SEARCH = " + json.dumps(search_entries, ensure_ascii=False) + ";\n" + INDEX_JS
    return shell(SITE_TITLE, "📗", body, script)


def main():
    OUT.mkdir(exist_ok=True)
    (OUT / ".nojekyll").write_text("")
    sheets = []
    for path in sorted(DATA.glob("*.json")):
        sheet = json.loads(path.read_text(encoding="utf-8"))
        sheets.append(sheet)
        out = OUT / f"{sheet['slug']}.html"
        out.write_text(render_sheet(sheet), encoding="utf-8")
        print(f"  {path.name} -> {out.relative_to(ROOT)}")
    order = {slug: i for i, slug in enumerate(["vim", "git", "regex", "systemd"])}
    sheets.sort(key=lambda s: order.get(s["slug"], 99))
    (OUT / "index.html").write_text(render_index(sheets), encoding="utf-8")
    print(f"  index -> {(OUT / 'index.html').relative_to(ROOT)}")


if __name__ == "__main__":
    main()
