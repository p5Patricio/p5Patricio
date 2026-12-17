#!/usr/bin/env python3
"""Generate the terminal-themed SVG assets used by the profile README.

Usage: python3 scripts/generate_assets.py
Writes assets/banner.svg and assets/project-*.svg. Standard library only.
"""
import re
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).resolve().parent.parent / "assets"

# Brand palette (taken from the duck logo).
CYAN, TEAL, YELLOW, RED = "#00d8f0", "#00d0d8", "#ffdc3c", "#ff4c4c"
# Terminal palette (GitHub dark).
BG, BAR, BORDER, TEXT, MUTED = "#0d1117", "#161b22", "#30363d", "#e6edf3", "#8b949e"

MONO = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace"
SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"

# Official duck logo (clean vector geometry, 1024x1024 canvas). Single source of truth:
# <g id="duck"> holds the bars in build order, <g id="brackets"> the stroked </> marks.
LOGO = Path(__file__).resolve().parent.parent / "assets" / "logo.svg"


def logo_groups():
    """Return (duck bar paths, brackets group open tag, bracket paths) from the logo."""
    svg = LOGO.read_text(encoding="utf-8")
    duck_g = re.search(r'<g id="duck">(.*?)</g>', svg, re.S).group(1)
    br = re.search(r'(<g id="brackets"[^>]*>)(.*?)</g>', svg, re.S)
    bars = re.findall(r'<path [^>]*/>', duck_g)
    return bars, br.group(1).replace(' id="brackets"', ""), re.findall(r'<path [^>]*/>', br.group(2))


def duck(build_start=0.2, step=0.08):
    """Return the animated duck group (logo canvas units) and when it finishes building.

    The duck's code-line bars grow in top to bottom; the </> brackets fade in last.
    """
    bars, brackets_open, brackets = logo_groups()
    parts = [
        bar.replace("<path ", f'<path class="bar" style="animation-delay:{build_start + i * step:.2f}s" ', 1)
        for i, bar in enumerate(bars)
    ]
    done = build_start + len(bars) * step
    parts.append(
        brackets_open.replace("<g ", f'<g class="fade" style="animation-delay:{done:.2f}s" ', 1)
        + "".join(brackets)
        + "</g>"
    )
    group = f'<g class="bob" style="animation-delay:{done + 0.6:.2f}s">{"".join(parts)}</g>'
    return group, done + 0.3


def spans(segments):
    return "".join(f'<tspan fill="{c}">{escape(t)}</tspan>' for t, c in segments)


def banner():
    duck_group, t = duck()
    duck_done = t
    font, char_w, x0 = 16, 9.4, 432
    prompt = [("pato@dev", CYAN), (":~$ ", MUTED)]
    prompt_len = len("pato@dev:~$ ")
    cmd_x = x0 + prompt_len * char_w

    def fit(chars):
        # Pin the rendered width so the typing cover lines up whatever monospace font is used.
        return f'textLength="{chars * char_w:.1f}" lengthAdjust="spacing"'
    script = [
        ("whoami", [("Patricio García", TEXT), (" · ", MUTED), ("Full-Stack Software Engineer", YELLOW)]),
        ("cat focus.txt", [("AI agents", TEXT), (" · ", CYAN), ("fast APIs", TEXT), (" · ", CYAN),
                           ("clean architecture", TEXT)]),
        ("echo $LOCATION", [("Guanajuato, México", TEXT)]),
        ("cat motto.txt", [('"One step at a time, just one at a time."', YELLOW)]),
    ]

    lines, y = [], 98
    t += 0.2
    for cmd, output in script:
        typing = len(cmd) * 0.07
        lines.append(
            f'<text x="{x0}" y="{y}" {fit(prompt_len)} class="fade" style="animation-delay:{t:.2f}s">{spans(prompt)}</text>'
            f'<text x="{cmd_x:.1f}" y="{y}" {fit(len(cmd))} fill="{TEXT}">{escape(cmd)}</text>'
            f'<rect x="{cmd_x - 1:.1f}" y="{y - 15}" width="{len(cmd) * char_w + 4:.1f}" height="21" '
            f'fill="{BG}" class="type" style="animation:type {typing:.2f}s steps({len(cmd)}) {t + 0.15:.2f}s both"/>'
        )
        t += 0.15 + typing + 0.25
        lines.append(
            f'<text x="{x0}" y="{y + 28}" class="fade" style="animation-delay:{t:.2f}s">{spans(output)}</text>'
        )
        t += 0.45
        y += 68
    lines.append(
        f'<text x="{x0}" y="{y}" {fit(prompt_len)} class="fade" style="animation-delay:{t:.2f}s">{spans(prompt)}</text>'
        f'<rect x="{cmd_x:.1f}" y="{y - 14}" width="9" height="18" fill="{CYAN}" '
        f'style="animation:appear .01s {t:.2f}s both, blink 1s steps(1) {t:.2f}s infinite"/>'
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="420" viewBox="0 0 1000 420" role="img" aria-label="PatoDev terminal: Patricio García, Full-Stack Software Engineer from Guanajuato, México">
<style>
  text {{ font-family: {MONO}; font-size: {font}px; white-space: pre; }}
  .bar {{ transform-box: fill-box; transform-origin: left center; animation: grow .5s cubic-bezier(.2,.8,.2,1) both; }}
  .fade {{ animation: appear .35s ease-out both; }}
  .type {{ transform-box: fill-box; transform-origin: right center; }}
  .bob {{ animation: bob 3.2s ease-in-out infinite; }}
  .name {{ font-family: {SANS}; font-size: 42px; font-weight: 700; }}
  .role {{ font-family: {SANS}; font-size: 12px; letter-spacing: 5px; }}
  @keyframes grow {{ from {{ transform: scaleX(0); opacity: 0; }} to {{ transform: scaleX(1); opacity: 1; }} }}
  @keyframes appear {{ from {{ opacity: 0; }} to {{ opacity: 1; }} }}
  @keyframes type {{ from {{ transform: scaleX(1); }} to {{ transform: scaleX(0); }} }}
  @keyframes blink {{ 0% {{ opacity: 1; }} 50% {{ opacity: 0; }} }}
  @keyframes bob {{ 0%, 100% {{ transform: translateY(0); }} 50% {{ transform: translateY(-18px); }} }}
</style>
<defs>
  <linearGradient id="wave" x1="0" x2="1"><stop offset="0" stop-color="{CYAN}"/><stop offset=".55" stop-color="{YELLOW}"/><stop offset="1" stop-color="{RED}"/></linearGradient>
</defs>
<rect x="5" y="5" width="990" height="410" rx="16" fill="{BG}" stroke="{BORDER}"/>
<path d="M5 21 a16 16 0 0 1 16 -16 h958 a16 16 0 0 1 16 16 v23 h-990 z" fill="{BAR}"/>
<line x1="5" y1="44" x2="995" y2="44" stroke="{BORDER}"/>
<circle cx="28" cy="25" r="6" fill="{RED}"/><circle cx="48" cy="25" r="6" fill="{YELLOW}"/><circle cx="68" cy="25" r="6" fill="{CYAN}"/>
<text x="500" y="30" text-anchor="middle" fill="{MUTED}" style="font-size:13px">pato@dev: ~</text>
<g transform="translate(28 22) scale(0.34)">{duck_group}</g>
<text x="214" y="316" text-anchor="middle" fill="{TEXT}" class="name fade" style="animation-delay:{duck_done:.2f}s">PatoDev</text>
<text x="216" y="344" text-anchor="middle" fill="{MUTED}" class="role fade" style="animation-delay:{duck_done + 0.15:.2f}s">SOFTWARE ENGINEER</text>
<rect x="134" y="364" width="160" height="3" rx="1.5" fill="url(#wave)"/>
<line x1="404" y1="72" x2="404" y2="388" stroke="{BORDER}"/>
{"".join(lines)}
</svg>
"""


def pill_row(tags, x, y, color):
    out = []
    for tag in tags:
        w = len(tag) * 7 + 18
        out.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="22" rx="11" fill="none" stroke="{color}" stroke-opacity=".55"/>'
            f'<text x="{x + w / 2}" y="{y + 15}" text-anchor="middle" fill="{TEXT}" class="mono" '
            f'style="font-size:11.5px">{escape(tag)}</text>'
        )
        x += w + 8
    return "".join(out)


def card(path, accent, body, blink=False):
    style_blink = "@keyframes blink { 0% { opacity: 1; } 50% { opacity: 0; } } .cursor { animation: blink 1s steps(1) infinite; }" if blink else ""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="400" height="200" viewBox="0 0 400 200" role="img" aria-label="{escape(path)}">
<style>
  text {{ font-family: {SANS}; white-space: pre; }}
  .mono {{ font-family: {MONO}; }}
  {style_blink}
</style>
<rect x="4" y="4" width="392" height="192" rx="12" fill="{BG}" stroke="{BORDER}"/>
<path d="M4 16 a12 12 0 0 1 12 -12 h368 a12 12 0 0 1 12 12 v20 h-392 z" fill="{BAR}"/>
<line x1="4" y1="36" x2="396" y2="36" stroke="{BORDER}"/>
<circle cx="22" cy="20" r="4.5" fill="{RED}"/><circle cx="37" cy="20" r="4.5" fill="{YELLOW}"/><circle cx="52" cy="20" r="4.5" fill="{CYAN}"/>
<text x="200" y="24" text-anchor="middle" fill="{MUTED}" class="mono" style="font-size:11.5px">{escape(path)}</text>
<rect x="24" y="58" width="4" height="118" rx="2" fill="{accent}"/>
{body}
</svg>
"""


def project_card(slug, name, tagline, description, tags, accent):
    body = (
        f'<text x="42" y="80" fill="{TEXT}" style="font-size:24px;font-weight:700">{escape(name)}</text>'
        f'<text x="42" y="105" fill="{accent}" style="font-size:14px;font-weight:600">{escape(tagline)}</text>'
        f'<text x="42" y="130" fill="{MUTED}" style="font-size:13px">{escape(description)}</text>'
        + pill_row(tags, 42, 152, accent)
    )
    return card(f"~/projects/{slug}", accent, body)


PROJECTS = [
    ("demox", "DEMOX", "Political media intelligence",
     "News, sentiment and party analytics in one workspace.",
     ["Python", "FastAPI", "Next.js", "Postgres"], CYAN),
    ("whisperkey", "WhisperKey", "Offline GPU voice dictation",
     "Hotkey, speak, text anywhere. Zero cloud.",
     ["Python", "PyTorch", "Whisper"], YELLOW),
    ("mcp-agenda", "mcp-agenda", "A calendar brain for AI agents",
     "MCP server with natural-language queries.",
     ["TypeScript", "SQLite", "MCP"], RED),
]


def more_card():
    body = (
        f'<text x="42" y="84" class="mono" style="font-size:15px">'
        f'<tspan fill="{CYAN}">$ </tspan><tspan fill="{TEXT}">ls ~/projects --all</tspan></text>'
        f'<text x="42" y="122" fill="{TEXT}" style="font-size:22px;font-weight:700">See every repository</text>'
        f'<text x="42" y="148" fill="{MUTED}" style="font-size:13px">Experiments, tools and open source.</text>'
        f'<text x="42" y="176" class="mono" fill="{TEAL}" style="font-size:13px">github.com/p5Patricio →</text>'
        f'<rect x="232" y="165" width="8" height="15" fill="{TEAL}" class="cursor"/>'
    )
    return card("~/projects", TEAL, body, blink=True)


def main():
    OUT.mkdir(exist_ok=True)
    files = {"banner.svg": banner(), "project-more.svg": more_card()}
    for slug, *rest in PROJECTS:
        files[f"project-{slug}.svg"] = project_card(slug, *rest)
    for name, svg in files.items():
        (OUT / name).write_text(svg, encoding="utf-8")
        print(f"wrote assets/{name}")


if __name__ == "__main__":
    main()
