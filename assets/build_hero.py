"""Builds the hero SVGs: python assets/build_hero.py

The three words are real decisions of the agent in limpiador-ppc (tuning run 1, gemini-3.5-flash-lite).
"""

from html import escape
from pathlib import Path

THEMES = {
    "light": dict(ink="#1f2328", soft="#59636e", line="#d1d9e0", keep="#1a7f37", block="#cf222e", review="#9a6700"),
    "dark": dict(ink="#f0f6fc", soft="#9198a1", line="#3d444d", keep="#3fb950", block="#f85149", review="#d29922"),
}
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'Liberation Mono',monospace"
STAGES = ["Code", "LLM agent", "Person"]
# word, stage that decides it, outcome, color, explanation
WORDS = [
    ("tracking", 0, "Keep", "keep", ["It is in the catalog. No tokens spent."]),
    ("jammer", 1, "Block", "block", ["Not in the catalog. Its buyers want to", "block GPS, not to buy it."]),
    ("cheap", 2, "Review", "review", ["No valid decision in", "4 turns, so it asks."]),
]
TITLE = "Rules first, LLMs where they add value"
DESC = (
    "A company sells GPS trackers. Code keeps the word tracking because it is in the catalog. "
    "The LLM agent blocks jammer. It cannot decide on cheap, so a person reviews it."
)


def text(x, y, content, size, fill, weight=400, family="s", anchor="start"):
    return (
        f'<text x="{x}" y="{y}" class="{family}" font-size="{size}" font-weight="{weight}" fill="{fill}" '
        f'text-anchor="{anchor}">{escape(content)}</text>'
    )


def track(x0, x1, y, color, i):
    """The path a word travels, with a dot that runs along it once."""
    return (
        f'<line x1="{x0}" y1="{y}" x2="{x1}" y2="{y}" stroke="{color}" stroke-width="2"/>'
        f'<circle cx="{x1}" cy="{y}" r="6" fill="{color}"/>'
        f'<circle class="run" style="--d:{x0 - x1}px;animation-delay:{0.3 + i * 0.5}s" cx="{x1}" cy="{y}" r="6" '
        f'fill="{color}"/>'
    )


def wide(c):
    xs, out = [196, 432, 690], []
    out += [text(0, 40, "Rules first.", 36, c["ink"], 600), text(0, 84, "LLMs where they add value.", 36, c["ink"], 600)]
    out.append(text(0, 122, "Which searches should a GPS tracker company stop paying for?", 16, c["soft"]))
    for x, name in zip(xs, STAGES):
        out.append(text(x, 172, name, 14, c["ink"], 600))
        out.append(f'<line x1="{x}" y1="184" x2="{x}" y2="392" stroke="{c["line"]}"/>')
    for i, (word, stage, outcome, key, why) in enumerate(WORDS):
        y = 214 + i * 70
        out.append(text(0, y + 6, word, 20, c["ink"], 500, "m"))
        out.append(track(len(word) * 12.4 + 14, xs[stage], y, c[key], i))
        out.append(text(xs[stage] + 18, y + 5, outcome, 16, c[key], 600))
        out += [text(xs[stage] + 18, y + 25 + 18 * n, line, 13, c["soft"]) for n, line in enumerate(why)]
    return 846, 406, out


def narrow(c):
    xs, out = [100, 220, 340], []
    out += [text(0, 28, "Rules first.", 25, c["ink"], 600), text(0, 59, "LLMs where they add value.", 25, c["ink"], 600)]
    out += [text(0, 90, "Which searches should a GPS tracker", 15, c["soft"]), text(0, 110, "company stop paying for?", 15, c["soft"])]
    for x, name in zip(xs, STAGES):
        out.append(text(x, 150, name, 13, c["ink"], 600, anchor="end" if x == 340 else "middle"))
    for i, (word, stage, outcome, key, why) in enumerate(WORDS):
        y = 188 + i * 112
        out.append(text(0, y, word, 19, c["ink"], 500, "m"))
        out.append(text(346, y, outcome, 16, c[key], 600, anchor="end"))
        out.append(f'<line x1="0" y1="{y + 20}" x2="340" y2="{y + 20}" stroke="{c["line"]}" stroke-width="2"/>')
        out += [f'<circle cx="{x}" cy="{y + 20}" r="4" fill="{c["line"]}"/>' for x in xs]
        out.append(track(0, xs[stage], y + 20, c[key], i))
        out += [text(0, y + 47 + 19 * n, line, 14, c["soft"]) for n, line in enumerate(why)]
    return 350, 500, out


for theme, colors in THEMES.items():
    for layout in (wide, narrow):
        w, h, parts = layout(colors)
        svg = (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">'
            f"<title>{TITLE}</title><desc>{DESC}</desc><style>.s{{font-family:{SANS}}}.m{{font-family:{MONO}}}"
            ".run{opacity:0}@media (prefers-reduced-motion:no-preference){.run{animation:go 1.4s ease-in-out both}}"
            "@keyframes go{from{transform:translateX(var(--d));opacity:1}95%{opacity:1}to{transform:none;opacity:0}}"
            f"</style>{''.join(parts)}</svg>\n"
        )
        path = Path(__file__).parent / f"hero-{layout.__name__}-{theme}.svg"
        path.write_text(svg, encoding="utf-8", newline="\n")
