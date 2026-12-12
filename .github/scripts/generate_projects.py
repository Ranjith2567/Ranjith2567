
#!/usr/bin/env python3

import json
import base64
import sys
import math
import html
from pathlib import Path
from datetime import datetime, timezone

THEMES = {
    "dark": {
        "bg": "#0A101F",
        "panel": "#0C1426",
        "bar": "#0B1222",
        "cyan": "#22D3EE",
        "violet": "#A78BFA",
        "green": "#10B981",
        "text": "#F8FAFC",
        "muted": "#94A3B8",
        "dim": "#475569",
        "border": "#25495C",
        "pill": "#241C45",
        "ring": "#243047"
    },
    "light": {
        "bg": "#F8FAFC",
        "panel": "#FFFFFF",
        "bar": "#F1F5F9",
        "cyan": "#0891B2",
        "violet": "#7C3AED",
        "green": "#059669",
        "text": "#0F172A",
        "muted": "#475569",
        "dim": "#94A3B8",
        "border": "#BAE6FD",
        "pill": "#EDE9FE",
        "ring": "#E2E8F0"
    }
}

W = 1180
CARD_W = 578
CARD_H = 168
GAP = 14
MARGIN = 5

FONT = "Consolas,Menlo,monospace"


def esc(value):
    return html.escape(str(value), quote=True)


def relative_time(value):

    if not value:
        return "n/a"

    try:
        date = datetime.fromisoformat(
            value.replace("Z", "+00:00")
        )

        delta = datetime.now(timezone.utc) - date

        if delta.days >= 365:
            return f"{delta.days // 365}y ago"

        if delta.days >= 30:
            return f"{delta.days // 30}mo ago"

        if delta.days > 0:
            return f"{delta.days}d ago"

        hours = delta.seconds // 3600

        return f"{hours}h ago" if hours else "just now"

    except Exception:
        return "n/a"


def load_logo(filename):

    if not filename:
        return None

    path = Path("logos") / filename

    if not path.is_file():
        return None

    mime = {
        ".png": "image/png",
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".svg": "image/svg+xml",
        ".webp": "image/webp"
    }.get(path.suffix.lower(), "image/png")

    data = base64.b64encode(
        path.read_bytes()
    ).decode("ascii")

    return f"data:{mime};base64,{data}"


def wrap_text(text, width=43, max_lines=2):

    words = text.split()
    lines = []
    current = ""

    for word in words:

        candidate = f"{current} {word}".strip()

        if len(candidate) <= width:
            current = candidate
        else:
            if current:
                lines.append(current)

            current = word

    if current:
        lines.append(current)

    if len(lines) > max_lines:
        lines = lines[:max_lines]
        lines[-1] = lines[-1][:width - 1] + "…"

    return lines


def language_chart(languages, theme, begin):

    if not languages:
        return ""

    total = sum(languages.values())

    if total <= 0:
        return ""

    entries = sorted(
        languages.items(),
        key=lambda item: item[1],
        reverse=True
    )[:4]

    other = total - sum(v for _, v in entries)

    if other > 0:
        entries.append(("Other", other))

    colors = [
        theme["violet"],
        theme["cyan"],
        theme["green"],
        "#6366F1",
        "#64748B"
    ]

    cx, cy, r = 520, 91, 27
    circumference = 2 * math.pi * r
    offset = 0

    parts = [
        f'<circle cx="{cx}" cy="{cy}" r="{r}" '
        f'fill="none" stroke="{theme["ring"]}" '
        f'stroke-width="9"/>'
    ]

    for index, (language, value) in enumerate(entries):

        percentage = value / total
        segment = percentage * circumference
        color = colors[index % len(colors)]

        parts.append(
            f'<circle cx="{cx}" cy="{cy}" r="{r}" '
            f'fill="none" stroke="{color}" stroke-width="9" '
            f'stroke-dasharray="{segment:.2f} '
            f'{circumference - segment:.2f}" '
            f'stroke-dashoffset="{-offset:.2f}" '
            f'transform="rotate(-90 {cx} {cy})">'
            f'<animate attributeName="stroke-dasharray" '
            f'from="0 {circumference:.2f}" '
            f'to="{segment:.2f} '
            f'{circumference - segment:.2f}" '
            f'dur="0.8s" begin="{begin + index * 0.18}s" '
            f'fill="freeze"/>'
            f'</circle>'
        )

        if index < 3:

            ly = 69 + index * 18

            parts.append(
                f'<circle cx="396" cy="{ly}" r="3.5" '
                f'fill="{color}"/>'
                f'<text x="405" y="{ly + 4}" '
                f'font-size="9.5" fill="{theme["muted"]}">'
                f'{esc(language)} {percentage * 100:.0f}%'
                f'</text>'
            )

        offset += segment

    top_percentage = entries[0][1] / total * 100

    parts.append(
        f'<text x="{cx}" y="{cy + 4}" '
        f'text-anchor="middle" font-size="11" '
        f'font-weight="bold" fill="{theme["text"]}">'
        f'{top_percentage:.0f}%</text>'
    )

    return "".join(parts)


def create_card(project, x, y, index, theme):

    t = theme
    begin = round(0.25 + index * 0.15, 2)

    repo = project.get("repo", "")
    repo = repo.replace("https://github.com/", "")
    repo = repo.rstrip("/")

    name = esc(project.get("name", "Project"))
    description = project.get("description", "")
    stars = project.get("stars", 0)
    updated = relative_time(project.get("pushed_at"))

    parts = []
    add = parts.append

    add(
        f'<a href="https://github.com/{esc(repo)}" '
        f'target="_blank">'
    )

    add(
        f'<g transform="translate({x},{y})" opacity="0">'
        f'<animate attributeName="opacity" from="0" to="1" '
        f'dur="0.5s" begin="{begin}s" fill="freeze"/>'
    )

    # Animated card border

    add(
        f'<rect width="{CARD_W}" height="{CARD_H}" rx="12" '
        f'fill="{t["panel"]}" stroke="{t["border"]}">'
        f'<animate attributeName="stroke" '
        f'values="{t["border"]};{t["cyan"]};{t["border"]}" '
        f'dur="4.5s" begin="{begin}s" '
        f'repeatCount="indefinite"/>'
        f'</rect>'
    )

    # Terminal header

    add(
        f'<rect width="{CARD_W}" height="30" rx="12" '
        f'fill="{t["bar"]}"/>'
        f'<rect y="18" width="{CARD_W}" height="12" '
        f'fill="{t["bar"]}"/>'
        f'<line x1="0" y1="30" x2="{CARD_W}" y2="30" '
        f'stroke="{t["border"]}"/>'
    )

    add(
        f'<text x="16" y="19" font-size="10" '
        f'fill="{t["muted"]}">'
        f'<tspan fill="{t["cyan"]}">●</tspan> '
        f'{esc(repo)}</text>'
    )

    # Repository activity indicator

    active = False

    try:
        pushed = datetime.fromisoformat(
            project.get("pushed_at", "").replace(
                "Z", "+00:00"
            )
        )

        active = (
            datetime.now(timezone.utc) - pushed
        ).days <= 14

    except Exception:
        pass

    if active:
        add(
            f'<circle cx="562" cy="15" r="3.5" '
            f'fill="{t["green"]}">'
            f'<animate attributeName="opacity" '
            f'values="1;0.25;1" dur="1.8s" '
            f'repeatCount="indefinite"/>'
            f'</circle>'
        )
    else:
        add(
            f'<circle cx="562" cy="15" r="3.5" '
            f'fill="{t["dim"]}"/>'
        )

    # Floating project logo

    logo = load_logo(project.get("logo"))

    add(
        '<g>'
        '<animateTransform attributeName="transform" '
        'type="translate" values="0 0;0 -3;0 0" '
        'dur="5s" repeatCount="indefinite"/>'
    )

    if logo:
        add(
            f'<image x="16" y="44" width="40" height="40" '
            f'href="{logo}" '
            f'preserveAspectRatio="xMidYMid meet"/>'
        )
    else:
        initial = esc(
            project.get("name", "?")[:1].upper()
        )

        add(
            f'<rect x="16" y="44" width="40" height="40" '
            f'rx="9" fill="{t["violet"]}"/>'
            f'<text x="36" y="71" text-anchor="middle" '
            f'font-size="20" fill="#FFFFFF">'
            f'{initial}</text>'
        )

    add("</g>")

    # Project name and blinking cursor

    add(
        f'<text x="68" y="61" font-size="16" '
        f'font-weight="700" fill="{t["text"]}">'
        f'{name}'
        f'<tspan fill="{t["cyan"]}">_'
        f'<animate attributeName="opacity" '
        f'values="1;0;1" dur="1.2s" '
        f'repeatCount="indefinite"/>'
        f'</tspan></text>'
    )

    # Project description

    for i, line in enumerate(wrap_text(description)):

        add(
            f'<text x="68" y="{80 + i * 16}" '
            f'font-size="11" fill="{t["muted"]}">'
            f'{esc(line)}</text>'
        )

    # Technology tags

    tx = 68

    for tag in project.get("tags", [])[:3]:

        tw = len(tag) * 6.5 + 14

        add(
            f'<rect x="{tx}" y="118" width="{tw}" '
            f'height="17" rx="8.5" '
            f'fill="{t["pill"]}" '
            f'stroke="{t["violet"]}" '
            f'stroke-opacity="0.5"/>'
            f'<text x="{tx + tw / 2}" y="130" '
            f'text-anchor="middle" font-size="9.5" '
            f'fill="{t["violet"]}">'
            f'{esc(tag)}</text>'
        )

        tx += tw + 7

    # Stars and last update

    add(
        f'<text x="68" y="155" font-size="11" '
        f'fill="{t["muted"]}">'
        f'<tspan fill="{t["cyan"]}">★</tspan> '
        f'{esc(stars)}'
        f'<tspan dx="14" fill="{t["dim"]}">'
        f'updated {esc(updated)}</tspan>'
        f'</text>'
    )

    # Programming language donut chart

    add(
        language_chart(
            project.get("languages") or {},
            t,
            begin + 0.3
        )
    )

    add("</g></a>")

    return "".join(parts)


def build_svg(projects, theme_name):

    t = THEMES[theme_name]

    rows = math.ceil(len(projects) / 2)

    height = 42 + rows * (CARD_H + GAP)

    parts = []

    parts.append(
        f'<svg xmlns="http://www.w3.org/2000/svg" '
        f'width="{W}" height="{height}" '
        f'viewBox="0 0 {W} {height}" '
        f'font-family="{FONT}" '
        f'role="img" aria-label="Featured Projects">'
    )

    parts.append(
        f'<rect width="{W}" height="{height}" '
        f'fill="{t["bg"]}"/>'
    )

    # Animated gradient

    parts.append(
        '<defs>'
        '<linearGradient id="accent">'
        f'<stop offset="0" stop-color="{t["violet"]}">'
        f'<animate attributeName="stop-color" '
        f'values="{t["violet"]};{t["cyan"]};'
        f'{t["green"]};{t["violet"]}" '
        f'dur="10s" repeatCount="indefinite"/>'
        '</stop>'
        f'<stop offset="1" stop-color="{t["green"]}">'
        f'<animate attributeName="stop-color" '
        f'values="{t["green"]};{t["violet"]};'
        f'{t["cyan"]};{t["green"]}" '
        f'dur="10s" repeatCount="indefinite"/>'
        '</stop>'
        '</linearGradient>'
        '</defs>'
    )

    # Projects section heading

    parts.append(
        f'<text x="7" y="18" font-size="11" '
        f'letter-spacing="2" fill="{t["cyan"]}">'
        f'PROJECTS.LIST</text>'
        f'<text x="135" y="18" font-size="10" '
        f'fill="{t["dim"]}">./projects.sh --all</text>'
        f'<line x1="5" y1="28" x2="1175" y2="28" '
        f'stroke="url(#accent)" stroke-width="1.5"/>'
    )

    for index, project in enumerate(projects):

        x = MARGIN + (index % 2) * (CARD_W + GAP)
        y = 42 + (index // 2) * (CARD_H + GAP)

        parts.append(
            create_card(project, x, y, index, t)
        )

    parts.append("</svg>")

    return "".join(parts)


def main():

    source = (
        sys.argv[1]
        if len(sys.argv) > 1
        else "merged.json"
    )

    output_dir = Path(
        sys.argv[2]
        if len(sys.argv) > 2
        else "out"
    )

    output_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    with open(source, "r", encoding="utf-8") as file:
        projects = json.load(file)

    outputs = [
        ("dark", "projects.svg"),
        ("light", "projects-light.svg")
    ]

    for theme, filename in outputs:

        svg = build_svg(projects, theme)

        path = output_dir / filename

        path.write_text(svg, encoding="utf-8")

        print(
            f"Generated: {path} | "
            f"Theme: {theme} | "
            f"Projects: {len(projects)}"
        )


if __name__ == "__main__":
    main()
