"""
Render the public-facing end-to-end flowchart for the AI DevOps Generator demo repo.
Same layout/structure as the production diagram, but with all org-specific branding stripped.
"""

import os
import subprocess
import shutil

OUTPUT_SVG = r"C:\Users\SB152780\Desktop\ai-devops-generator\docs\flowchart.svg"
OUTPUT_PNG = r"C:\Users\SB152780\Desktop\ai-devops-generator\docs\flowchart.png"

W, H = 1600, 900

# Neutral, modern palette — generic-tech blue with amber loop accent. No Newmark colors.
DARK   = "#0E1A2B"
NAVY   = "#1F3A5F"
BLUE   = "#0078D4"
CYAN   = "#00B7C7"
AMBER  = "#F0B400"
BG     = "#F7F8FA"
MIST   = "#E5EAF0"
WHITE  = "#FFFFFF"
DIM    = "#5B6678"
INK    = "#0E1A2B"

def esc(s):
    return (s or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

def card(x, y, w, h, *, number, title, body, accent, fill=WHITE):
    is_dark = fill in (DARK, NAVY, BLUE)
    body_color = WHITE if is_dark else INK
    title_color = WHITE if is_dark else DARK
    underline = NAVY if is_dark else MIST
    badge_fill = AMBER if is_dark else accent
    badge_text = DARK if is_dark else WHITE

    out = []
    out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" '
               f'stroke="{NAVY if is_dark else MIST}" stroke-width="1"/>')
    out.append(f'<rect x="{x}" y="{y}" width="{w}" height="8" fill="{accent}"/>')
    cx, cy = x + 38, y + 50
    out.append(f'<circle cx="{cx}" cy="{cy}" r="26" fill="{badge_fill}"/>')
    out.append(f'<text x="{cx}" y="{cy + 9}" font-family="Arial" font-size="26" '
               f'font-weight="bold" fill="{badge_text}" text-anchor="middle">{number}</text>')
    out.append(f'<text x="{x + 76}" y="{y + 47}" font-family="Times New Roman" font-size="22" '
               f'fill="{title_color}">{esc(title)}</text>')
    out.append(f'<line x1="{x + 20}" y1="{y + 88}" x2="{x + w - 20}" y2="{y + 88}" '
               f'stroke="{underline}" stroke-width="1"/>')
    for i, line in enumerate(body.split("\n")):
        out.append(f'<text x="{x + 20}" y="{y + 116 + i * 22}" font-family="Arial" '
                   f'font-size="14" fill="{body_color}">{esc(line)}</text>')
    return "\n".join(out)

def arrow(x1, y1, x2, y2, color=DARK, lw=2.5, head=12):
    import math
    ang = math.atan2(y2 - y1, x2 - x1)
    sx, sy = x2 - head * math.cos(ang), y2 - head * math.sin(ang)
    h1x = sx - head * math.cos(ang - math.pi / 6) / 1.2
    h1y = sy - head * math.sin(ang - math.pi / 6) / 1.2
    h2x = sx - head * math.cos(ang + math.pi / 6) / 1.2
    h2y = sy - head * math.sin(ang + math.pi / 6) / 1.2
    return (f'<line x1="{x1}" y1="{y1}" x2="{sx:.1f}" y2="{sy:.1f}" '
            f'stroke="{color}" stroke-width="{lw}" stroke-linecap="round"/>'
            f'<polygon points="{x2},{y2} {h1x:.1f},{h1y:.1f} {h2x:.1f},{h2y:.1f}" fill="{color}"/>')

def curved_arrow(x1, y1, x2, y2, *, cx, cy, color=AMBER, lw=4, head=16):
    import math
    ang = math.atan2(y2 - cy, x2 - cx)
    sx, sy = x2 - head * math.cos(ang), y2 - head * math.sin(ang)
    h1x = sx - head * math.cos(ang - math.pi / 6) / 1.1
    h1y = sy - head * math.sin(ang - math.pi / 6) / 1.1
    h2x = sx - head * math.cos(ang + math.pi / 6) / 1.1
    h2y = sy - head * math.sin(ang + math.pi / 6) / 1.1
    return (f'<path d="M{x1},{y1} Q{cx},{cy} {sx:.1f},{sy:.1f}" '
            f'fill="none" stroke="{color}" stroke-width="{lw}" stroke-linecap="round"/>'
            f'<polygon points="{x2},{y2} {h1x:.1f},{h1y:.1f} {h2x:.1f},{h2y:.1f}" fill="{color}"/>')

def phase_band(x, y, w, h, label, color):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}" opacity="0.22" rx="6"/>'
            f'<text x="{x + 14}" y="{y + 24}" font-family="Arial" font-size="11" '
            f'font-weight="bold" fill="{DARK}" letter-spacing="2">{label}</text>')

parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">']
parts.append(f'<rect width="{W}" height="{H}" fill="{BG}"/>')

# Title
parts.append(f'<text x="60" y="60" font-family="Arial" font-size="14" font-weight="bold" '
             f'fill="{BLUE}" letter-spacing="2.5">AI DEVOPS GENERATOR · END-TO-END FLOW</text>')
parts.append(f'<text x="60" y="105" font-family="Times New Roman" font-size="36" fill="{DARK}">'
             f'From requirement to learning loop</text>')
parts.append(f'<rect x="60" y="120" width="180" height="4" fill="{BLUE}"/>')

# Layout
CW, CH = 280, 210
ROW1_GAP = 20
ROW1_X = [60 + i * (CW + ROW1_GAP) for i in range(5)]
ROW2_X = [ROW1_X[0], ROW1_X[1], ROW1_X[2]]
ROW1_Y, ROW2_Y = 180, 540

# Phase bands
input_w = (ROW1_X[1] + CW) - (ROW1_X[0] - 14) + 14
create_w = (ROW1_X[4] + CW) - (ROW1_X[2] - 14) + 14
learn_w = (ROW2_X[2] + CW) - (ROW2_X[0] - 14) + 14

parts.append(phase_band(ROW1_X[0] - 14, ROW1_Y - 36, input_w, 24, "INPUT", CYAN))
parts.append(phase_band(ROW1_X[2] - 14, ROW1_Y - 36, create_w, 24, "CREATE", BLUE))
parts.append(phase_band(ROW2_X[0] - 14, ROW2_Y - 36, learn_w, 24, "LEARN", AMBER))

# Row 1 — Steps 1–5
parts.append(card(ROW1_X[0], ROW1_Y, CW, CH, number=1, title="User Input",
    body="Plain-English requirement\nplus selection of indexed\nrepos for code context.",
    accent=CYAN))
parts.append(card(ROW1_X[1], ROW1_Y, CW, CH, number=2, title="Context Retrieval",
    body="Vector search across the\nindexed repos. Multi-tech\naware. Architecture-driven.",
    accent=CYAN))
parts.append(card(ROW1_X[2], ROW1_Y, CW, CH, number=3, title="AI Generation",
    body="LLM with the grounded prompt\nproduces a complete story +\nACs + tasks with real paths.",
    accent=NAVY, fill=DARK))
parts.append(card(ROW1_X[3], ROW1_Y, CW, CH, number=4, title="Preview & Refine",
    body="User reviews. Refines via\nnatural language. Streams\nback as tokens arrive.",
    accent=BLUE))
parts.append(card(ROW1_X[4], ROW1_Y, CW, CH, number=5, title="Create in DevOps",
    body="Story + child tasks pushed\nto Azure DevOps with proper\nhierarchy + custom fields.",
    accent=BLUE))

# Row 2 — Steps 6–8
parts.append(card(ROW2_X[0], ROW2_Y, CW, CH, number=6, title="Feedback Captured",
    body="At-creation rating (Preview)\nplus post-implementation\nrating. Good · Edit · Wrong.",
    accent=AMBER))
parts.append(card(ROW2_X[1], ROW2_Y, CW, CH, number=7, title="Background Miner",
    body="Every 6 hours: joins\nfeedback to generations,\nembeds requirements.",
    accent=AMBER))
parts.append(card(ROW2_X[2], ROW2_Y, CW, CH, number=8, title="Exemplar Memory",
    body="A per-org pool of past\ngood stories — injected\ninto Step 3 next request.",
    accent=NAVY, fill=DARK))

# Arrows
mid1 = ROW1_Y + CH / 2
for i in range(4):
    parts.append(arrow(ROW1_X[i] + CW, mid1, ROW1_X[i + 1] - 4, mid1))

# 5 → 6 down-and-left
parts.append(curved_arrow(
    ROW1_X[4] + CW / 2, ROW1_Y + CH,
    ROW2_X[0] + CW / 2, ROW2_Y,
    cx=(ROW1_X[4] + ROW2_X[0]) / 2 + CW / 2, cy=(ROW1_Y + ROW2_Y) / 2 + CH / 2 + 40,
    color=DARK, lw=2.5, head=12))

mid2 = ROW2_Y + CH / 2
for i in range(2):
    parts.append(arrow(ROW2_X[i] + CW, mid2, ROW2_X[i + 1] - 4, mid2))

# Learning loop — Step 8 back to Step 3
parts.append(curved_arrow(
    ROW2_X[2] + CW, ROW2_Y + 30,
    ROW1_X[2] + CW / 2 - 30, ROW1_Y + CH,
    cx=W - 80, cy=(ROW1_Y + ROW2_Y) / 2,
    color=AMBER, lw=5, head=18))

parts.append(f'<text x="{W - 150}" y="{(ROW1_Y + ROW2_Y) / 2 - 6}" font-family="Arial" '
             f'font-size="13" font-weight="bold" fill="#9A7400" letter-spacing="2" '
             f'text-anchor="end">LEARNING LOOP</text>')
parts.append(f'<text x="{W - 150}" y="{(ROW1_Y + ROW2_Y) / 2 + 16}" font-family="Arial" '
             f'font-size="13" fill="{DARK}" text-anchor="end">Good feedback → memory →</text>')
parts.append(f'<text x="{W - 150}" y="{(ROW1_Y + ROW2_Y) / 2 + 36}" font-family="Arial" '
             f'font-size="13" fill="{DARK}" text-anchor="end">better future generations</text>')

parts.append("</svg>")

svg = "\n".join(parts)
with open(OUTPUT_SVG, "w", encoding="utf-8") as f:
    f.write(svg)
print(f"Wrote {OUTPUT_SVG}")

# Try to also produce a PNG via Edge headless if available
edge_paths = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
]
edge = next((p for p in edge_paths if os.path.exists(p)), None)
if edge:
    file_uri = "file:///" + OUTPUT_SVG.replace("\\", "/")
    cmd = [edge, "--headless=new", "--disable-gpu",
           f"--screenshot={OUTPUT_PNG}",
           f"--window-size={W},{H}",
           "--hide-scrollbars", file_uri]
    try:
        subprocess.run(cmd, capture_output=True, timeout=30)
        if os.path.exists(OUTPUT_PNG):
            print(f"Wrote {OUTPUT_PNG}")
    except Exception as e:
        print(f"PNG export failed: {e}")
