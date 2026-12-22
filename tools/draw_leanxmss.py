#!/usr/bin/env python3
"""Draw `book/figures/leanxmss-keys.svg`: where the keys of leanXMSS are and how the next one-time key is chosen.

    python tools/draw_leanxmss.py

The picture is a poster of eight panels: the private key, the hash calls, the public key, the one tree of height 32,
one one-time key as 80 hash chains, signing, verifying, and the choice of the next leaf by the signer's counter.
It shows the state of 22 December 2026. Every formula and number of the scheme comes from the leanXMSS specification
(`formal/Scheme/Spec.lean` of ethereum/lean-xmss, copy in `sources/_clones/lean-xmss`) as Sections 26.4.3, 26.5.4,
26.6.4, 26.7.4, 26.8.4, 26.8.6 and 26.8.7 of `book/26-hash-based-signatures.md` describe it. The leaf counter, the
quoted rules and the history of panel 8 come from the validator guide of the PQ-Gasper draft
(`specs/_features/pq/validator.md` on branch `pq` of consensus-specs, tag `upd-1222` in `sources/_clones/cs-pq`) and
from its commits 9e6a7e4 and 60f3e77. Where the picture computes a number itself, it shows the arithmetic or says
"our arithmetic".

One thing is an illustration and says so in the picture: the tree is drawn with its top three levels and one subtree of
height 4 instead of all 32 levels (and the pruned key in its corner is a tree of height 3). The digits of the example
codeword are real: they are those of the official test vector of Section 26.8.7 (leaf 3 of a key pruned at b = 2).

Earlier versions of this script drew earlier drafts of the scheme.

SVG has no line wrapping, so the script estimates the width of a text from its length. Check the result in a browser
after a change. In a text, `^{..}` is a superscript, `_{..}` a subscript and `[[red|..]]` a coloured part.
"""
from __future__ import annotations

import re
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).resolve().parent.parent / "book" / "figures" / "leanxmss-keys.svg"
W = 2400

BG, PANEL, BORDER = "#070b18", "#0d1430", "#27356a"
TEXT, MUTED, DIM = "#e9edff", "#9ba7d3", "#56628f"
RED, AMBER, GREEN, BLUE, VIOLET, TEAL = "#ff4d6d", "#ffc247", "#2ee6a6", "#5ab0ff", "#b98cff", "#5fd0d6"
COLORS = {"red": RED, "amber": AMBER, "green": GREEN, "blue": BLUE, "violet": VIOLET, "teal": TEAL,
          "muted": MUTED, "dim": DIM, "text": TEXT}
SANS = "'Segoe UI', Inter, 'Helvetica Neue', Arial, sans-serif"
MONO = "'Cascadia Mono', 'Cascadia Code', Consolas, 'SF Mono', Menlo, monospace"

TOKEN = re.compile(r"\^\{([^{}]*)\}|_\{([^{}]*)\}|\[\[(\w+)\|(.*?)\]\]")
COLOURED = re.compile(r"\[\[(\w+)\|(.*?)\]\]")
out: list[str] = []


def add(element: str) -> None:
    out.append(element)


def spans(s: str, fill: str | None = None) -> list[tuple[str, float, float, str | None]]:
    """Split a text into parts: (characters, shift of the baseline in em, scale of the font, colour)."""
    parts, pos = [], 0
    for m in TOKEN.finditer(s):
        if m.start() > pos:
            parts.append((s[pos:m.start()], 0.0, 1.0, fill))
        if m.group(1) is not None:
            parts.append((m.group(1), -0.36, 0.68, fill))
        elif m.group(2) is not None:
            parts.append((m.group(2), 0.2, 0.68, fill))
        else:
            parts += spans(m.group(4), COLORS[m.group(3)])
        pos = m.end()
    if pos < len(s):
        parts.append((s[pos:], 0.0, 1.0, fill))
    return parts


def width(s: str, size: float, mono: bool = False, weight: int = 400) -> float:
    """Estimate the width of a text in pixels."""
    k = 0.6 if mono else (0.55 if weight >= 600 else 0.52)
    return sum(len(t) * size * scale * k for t, _, scale, _ in spans(s))


def text(x: float, y: float, s: str, size: float = 20, fill: str = TEXT, anchor: str = "start", weight: int = 400,
         mono: bool = False, opacity: float | None = None, spacing: float | None = None) -> None:
    cur, body = 0.0, []
    for t, shift, scale, colour in spans(s):
        attrs, dy = [], (shift - cur) * size
        cur = shift
        if abs(dy) > 0.01:
            attrs.append(f'dy="{dy:.1f}"')
        if scale != 1.0:
            attrs.append(f'font-size="{size * scale:.1f}"')
        if colour:
            attrs.append(f'fill="{colour}"')
        body.append(f"<tspan {' '.join(attrs)}>{escape(t)}</tspan>" if attrs else escape(t))
    a = [f'x="{x:.1f}"', f'y="{y:.1f}"', f'font-size="{size:g}"', f'fill="{fill}"']
    if anchor != "start":
        a.append(f'text-anchor="{anchor}"')
    if weight != 400:
        a.append(f'font-weight="{weight}"')
    if mono:
        a.append('class="m"')
    if opacity is not None:
        a.append(f'opacity="{opacity}"')
    if spacing is not None:
        a.append(f'letter-spacing="{spacing}"')
    add(f"<text {' '.join(a)}>{''.join(body)}</text>")


def wrap(s: str, max_w: float, size: float, mono: bool = False, weight: int = 400) -> list[str]:
    # Colour every word of a coloured part on its own, so that a line break never cuts a `[[..|..]]` in two.
    s = COLOURED.sub(lambda m: " ".join(f"[[{m.group(1)}|{word}]]" for word in m.group(2).split(" ")), s)
    lines, cur = [], ""
    for word in s.split(" "):
        trial = f"{cur} {word}" if cur else word
        if not cur or width(trial, size, mono, weight) <= max_w:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    return lines + [cur] if cur else lines


def para(x: float, y: float, s: str, max_w: float, size: float = 17, lh: float = 1.42, **kw) -> float:
    """Write a wrapped paragraph; return the y of the line after it."""
    for line in wrap(s, max_w, size, kw.get("mono", False), kw.get("weight", 400)):
        text(x, y, line, size, **kw)
        y += size * lh
    return y


def rect(x: float, y: float, w: float, h: float, fill: str = "none", stroke: str | None = None, sw: float = 1.5,
         rx: float = 10, fo: float | None = None, so: float | None = None, glow: bool = False,
         dash: str | None = None) -> None:
    a = [f'x="{x:.1f}"', f'y="{y:.1f}"', f'width="{w:.1f}"', f'height="{h:.1f}"', f'rx="{rx:g}"', f'fill="{fill}"']
    if fo is not None:
        a.append(f'fill-opacity="{fo}"')
    if stroke:
        a.append(f'stroke="{stroke}" stroke-width="{sw:g}"')
    if so is not None:
        a.append(f'stroke-opacity="{so}"')
    if dash:
        a.append(f'stroke-dasharray="{dash}"')
    if glow:
        a.append('filter="url(#glow)"')
    add(f"<rect {' '.join(a)}/>")


def circle(cx: float, cy: float, r: float, fill: str = "none", stroke: str | None = None, sw: float = 1.5,
           fo: float | None = None, glow: bool = False) -> None:
    a = [f'cx="{cx:.1f}"', f'cy="{cy:.1f}"', f'r="{r:g}"', f'fill="{fill}"']
    if fo is not None:
        a.append(f'fill-opacity="{fo}"')
    if stroke:
        a.append(f'stroke="{stroke}" stroke-width="{sw:g}"')
    if glow:
        a.append('filter="url(#glow)"')
    add(f"<circle {' '.join(a)}/>")


def line(x1: float, y1: float, x2: float, y2: float, stroke: str, sw: float = 1.5, arrow: str | None = None,
         dash: str | None = None, opacity: float | None = None) -> None:
    a = [f'x1="{x1:.1f}"', f'y1="{y1:.1f}"', f'x2="{x2:.1f}"', f'y2="{y2:.1f}"', f'stroke="{stroke}"',
         f'stroke-width="{sw:g}"', 'stroke-linecap="round"']
    if arrow:
        a.append(f'marker-end="url(#a-{arrow})"')
    if dash:
        a.append(f'stroke-dasharray="{dash}"')
    if opacity is not None:
        a.append(f'opacity="{opacity}"')
    add(f"<line {' '.join(a)}/>")


def path(d: str, stroke: str | None = None, fill: str = "none", sw: float = 1.5, fo: float | None = None,
         so: float | None = None, dash: str | None = None) -> None:
    a = [f'd="{d}"', f'fill="{fill}"', 'stroke-linejoin="round"']
    if stroke:
        a.append(f'stroke="{stroke}" stroke-width="{sw:g}"')
    if fo is not None:
        a.append(f'fill-opacity="{fo}"')
    if so is not None:
        a.append(f'stroke-opacity="{so}"')
    if dash:
        a.append(f'stroke-dasharray="{dash}"')
    add(f"<path {' '.join(a)}/>")


def box(x: float, y: float, w: float, h: float, colour: str, title: str, sub: str | None = None, tsize: float = 26,
        ssize: float = 15, glow: bool = False, mono: bool = True, fo: float = 0.13, rx: float = 12) -> None:
    """A filled box with a title and, under it, a smaller line."""
    if glow:
        rect(x, y, w, h, fill="none", stroke=colour, sw=3, rx=rx, glow=True, so=0.9)
    rect(x, y, w, h, fill=colour, fo=fo, stroke=colour, sw=2, rx=rx)
    cx = x + w / 2
    if sub:
        text(cx, y + h / 2 - 3, title, tsize, colour, "middle", 700, mono)
        text(cx, y + h / 2 + ssize + 7, sub, ssize, TEXT, "middle", opacity=0.85)
    else:
        text(cx, y + h / 2 + tsize * 0.34, title, tsize, colour, "middle", 700, mono)


def panel(x: float, y: float, w: float, h: float, number: int, title: str, accent: str) -> None:
    rect(x, y, w, h, fill=PANEL, fo=0.93, stroke=BORDER, sw=1.5, rx=20)
    path(f"M{x + 22:.0f},{y:.0f} H{x + 300:.0f}", stroke=accent, sw=3, so=0.9)
    circle(x + 44, y + 44, 21, fill=accent)
    text(x + 44, y + 52.5, str(number), 25, BG, "middle", 800)
    text(x + 80, y + 53, title, 26, TEXT, weight=650)


def heading(x: float, y: float, s: str, colour: str = TEXT) -> None:
    text(x, y, s, 20, colour, weight=700)


def caption(x: float, y: float, s: str, colour: str = MUTED) -> None:
    """A small line of capitals over a strip."""
    text(x, y, s, 14, colour, weight=700, spacing=1.6)


def bullets(x: float, y: float, items: list[str], max_w: float, colour: str, size: float = 16.5,
            gap: float = 9) -> float:
    for item in items:
        rect(x, y - size * 0.62, 9, 9, fill=colour, rx=2)
        y = para(x + 22, y, item, max_w - 22, size) + gap
    return y


def pill(right: float, y: float, s: str, w: float = 62) -> None:
    """A cost in Keccak permutations: a blue pill that ends at `right`, on the text line y."""
    rect(right - w, y - 21, w, 30, fill=BLUE, fo=0.14, stroke=BLUE, sw=1.2, rx=15)
    text(right - w / 2, y, s, 16.5, BLUE, "middle", 700, True)


def steps(x: float, y: float, items: list[tuple[str, bool, str, str | None]], colour: str, pitch: float,
          cost_x: float | None = None) -> None:
    """Numbered steps: (main text, is it a formula, comment, cost)."""
    for n, (main, formula, comment, cost) in enumerate(items, 1):
        circle(x + 13, y - 6, 14, fill=colour, fo=0.16, stroke=colour, sw=1.5)
        text(x + 13, y, str(n), 17, colour, "middle", 700)
        text(x + 44, y, main, 17 if formula else 17.5, TEXT, mono=formula, weight=400 if formula else 600)
        if comment:
            text(x + 44, y + 24, comment, 15.5, MUTED)
        if cost and cost_x:
            pill(cost_x, y, cost)
        y += pitch


# ---------------------------------------------------------------------------------------------------------------------

def header() -> None:
    text(60, 96, "leanXMSS: one seed, one tree, 2^{32} one-time keys", 56, "url(#title)", weight=800)
    text(62, 141, "Where the private key and the public key are, how one leaf is made, and how the next one-time key is "
                  "chosen.", 23, MUTED)
    text(62, 172, "After the leanXMSS specification of 22 December 2026 (ethereum/lean-xmss, formal/Scheme/Spec.lean) and "
                  "the PQ-Gasper draft (consensus-specs, branch pq, 22 December 2026).", 19, DIM)
    x = 60
    for label, colour in (("private key: a 32-byte seed", RED), ("public key: 40 bytes", GREEN),
                          ("signature: 2,264 bytes", AMBER), ("verification: 126 Keccak permutations", BLUE),
                          ("signing: about 84,352 tries", BLUE),
                          ("key generation: about 2^{40.06} permutations", BLUE),
                          ("159-bit classical security, proved in Lean", MUTED)):
        w = width(label, 16.5, weight=600) + 30
        rect(x, 196, w, 36, fill=colour, fo=0.12, stroke=colour, sw=1.4, rx=18)
        text(x + w / 2, 220, label, 16.5, colour, "middle", 600)
        x += w + 11
    x = 60
    text(x, 264, "Colours:", 16.5, MUTED, weight=600)
    x += 84
    for label, colour in (("secret: never leaves the signer", RED), ("sent in a signature", AMBER),
                          ("public: known to, or computable by, everyone", GREEN), ("a hash call", BLUE),
                          ("chosen by the signer's counter", VIOLET), ("cached by the signer, not secret", TEAL)):
        rect(x, 251, 16, 16, fill=colour, fo=0.85, rx=4)
        text(x + 24, 264, label, 16.5, TEXT, opacity=0.9)
        x += 24 + width(label, 16.5) + 30


def panel_private(x0: float, y0: float, w: float, h: float) -> None:
    panel(x0, y0, w, h, 1, "The private key: one 32-byte seed", RED)
    bx, tx = x0 + 40, x0 + 318
    box(bx, y0 + 82, 250, 76, RED, "S", "32 random bytes", 30, glow=True)
    text(tx, y0 + 112, "[[red|S is the whole secret.]]", 17.5, weight=600)
    text(tx, y0 + 137, "The only secret to store and to back up.", 17, MUTED)
    line(bx + 125, y0 + 160, bx + 125, y0 + 280, BLUE, 2, "blue")
    text(bx + 142, y0 + 188, 'SHAKE256("leanXMSS" || 00 00 00 00 || BE32(0)', 16, BLUE, mono=True)
    text(bx + 142, y0 + 212, '         || BE32(2^{b} − 1) || A(9, 0, 0, 0) || S)', 16, BLUE, mono=True)
    text(bx + 142, y0 + 238, "74 bytes in, 52 bytes out, one permutation; 00 00 00 00 is 4 zero bytes", 14.5, MUTED)
    text(bx + 142, y0 + 260, "the key holds the leaves 0 to 2^{b} − 1 (b = 0 … 32; 32: all)", 14.5, MUTED)
    path(f"M{bx + 125:.0f},{y0 + 272:.0f} H{bx + 395:.0f}", stroke=BLUE, sw=2)
    line(bx + 395, y0 + 272, bx + 395, y0 + 280, BLUE, 2, "blue")
    box(bx, y0 + 284, 250, 66, GREEN, "P", "bytes 0–19: 20 bytes, public", 26)
    box(bx + 270, y0 + 284, 250, 66, RED, "prf", "bytes 20–51: 32 bytes, secret", 26)
    y = para(bx, y0 + 382, "[[green|P]], the public parameter, is an input of every Th call and the first half of the "
                           "public key. [[red|prf]] starts the search for the randomiser (panel 6).", w - 80, 16.5,
             fill=MUTED)
    para(bx, y + 4, "S also gives the chain starts of every one-time key, again with SHAKE256 (panel 5). No one-time "
                    "key is stored.", w - 80, 16.5, fill=MUTED)


def panel_hash(x0: float, y0: float, w: float, h: float) -> None:
    panel(x0, y0, w, h, 2, "Two tools: a tweakable hash and SHAKE256", BLUE)
    x = x0 + 30
    rect(x, y0 + 80, 720, 50, fill=BLUE, fo=0.1, stroke=BLUE, sw=1.8, rx=12)
    text(x + 360, y0 + 112, "Th(P, A, x) = first 20 bytes of Keccak-256(P || A || x)", 19.5, TEXT, "middle", 600, True)
    y = para(x, y0 + 156, "Every value is 20 bytes: chain values, tree nodes, the randomiser, the root and P. The "
                          "address A (22 bytes, FIPS 205's ADRSc, big-endian) names the place of a call:", 720, 16,
             fill=MUTED)
    by = y + 2
    cx = x
    for label, offset, cw in (("layer 1 B", "0", 100), ("tree 8 B", "1–8", 190), ("type 1 B", "9", 100),
                              ("key pair 4 B", "10–13", 130), ("word 2 4 B", "14–17", 100),
                              ("word 3 4 B", "18–21", 100)):
        rect(cx, by, cw, 38, fill=BLUE, fo=0.13, stroke=BLUE, sw=1.5, rx=6)
        text(cx + cw / 2, by + 25, label, 14.5, TEXT, "middle", 600, True)
        text(cx + cw / 2, by + 56, offset, 13.5, MUTED, "middle", mono=True)
        cx += cw
    ty = by + 82
    text(x, ty, "A(type, key pair, word 2, word 3); layer and tree are 0 in leanXMSS. e: the leaf.", 15, MUTED)
    for n, (left, right) in enumerate((("0 chain step (e, i, j)", "5 chain starts (e, 0, 0)"),
                                       ("1 leaf (e, 0, 0)", "8 surrogate (0, z, 1)"),
                                       ("2 tree node (0, z, j)", "9 P and prf (0, 0, 0)"))):
        text(x + 2, ty + 24 + 21 * n, left, 15.5, BLUE, mono=True)
        text(x + 362, ty + 24 + 21 * n, right, 15.5, BLUE, mono=True)
    sy = ty + 102
    text(x, sy, "secrets(count, A) = SHAKE256(P || A || S), read to count × 20 bytes", 16.5, RED, weight=600, mono=True)
    para(x, sy + 26, "Secrets come from SHAKE256; all that the verifier computes is Keccak-256, Ethereum's hash. The "
                     "two hashes of the message carry no address (panel 6).", 720, 15.5, 1.38, fill=MUTED)


def panel_public(x0: float, y0: float, w: float, h: float) -> None:
    panel(x0, y0, w, h, 3, "The public key: 40 bytes", GREEN)
    x = x0 + 40
    box(x, y0 + 80, 330, 78, GREEN, "P", "bytes 0–19", 28)
    box(x + 330, y0 + 80, 330, 78, GREEN, "root", "bytes 20–39", 28, glow=True)
    text(x + 330, y0 + 190, "pk = P || root", 19, GREEN, "middle", 700, True)
    y = para(x, y0 + 224, "This is all that a verifier needs. The root is the top of the one tree (panel 4), so key "
                          "generation of a full key makes all 2^{32} one-time keys and every node above them:", 660,
             16.5, fill=MUTED)
    text(x, y + 10, "266 · 2^{32} ≈ 2^{40.06} Keccak permutations", 18, GREEN, weight=600, mono=True)
    text(x, y + 36, "265 for each one-time key (panel 5), one for each inner node, 1 for P and prf:", 15.5, MUTED)
    text(x, y + 58, "265 · 2^{32} + (2^{32} − 1) + 1 = 1,142,461,300,736. A key pays this once.", 15.5, MUTED)
    text(x, y + 82, "At 2^{28} permutations per second (an assumed rate): about 71 minutes.", 15.5, TEXT, opacity=0.9)
    text(x, y + 112, "A key pruned to the leaves below 2^{b} (panel 4):", 15.5, MUTED)
    text(x, y + 138, "266 · 2^{b} + 2 · (32 − b) permutations", 17, GREEN, weight=600, mono=True)
    text(x, y + 162, "b = 20: 278,921,240, about 1 s at the same rate.", 15.5, MUTED)


def panel_tree(x0: float, y0: float, w: float, h: float) -> None:
    panel(x0, y0, w, h, 4, "One Merkle tree of height 32: 2^{32} leaves, and every leaf is a one-time key", GREEN)
    cx, top, yb, half = 765, y0 + 112, y0 + 800, 640
    k_now, bit31, bit30 = 6, 1, 0  # the drawn leaf index: its two highest bits and its four lowest bits

    def edge(y: float) -> float:
        """Half of the width of the large triangle at the height y."""
        return half * (y - top) / (yb - top)

    # the whole tree, and the part of it that the signer keeps
    path(f"M{cx},{top} L{cx - half},{yb} L{cx + half},{yb} Z", stroke=GREEN, fill="url(#tri)", sw=1.5, so=0.55)
    yc = y0 + 385
    path(f"M{cx},{top} L{cx - edge(yc):.1f},{yc} L{cx + edge(yc):.1f},{yc} Z", fill=TEAL, fo=0.1)
    line(90, yc, cx + edge(yc), yc, TEAL, 1.5, dash="7 6", opacity=0.9)
    text(90, yc - 12, "levels 10 … 32: kept in the signer's cache", 15.5, TEAL, weight=600)
    text(90, yc + 24, "levels 0 … 9: rebuilt from S", 15.5, MUTED)
    text(90, yc + 45, "(a pruned key keeps min(10, b) up)", 14.5, DIM)
    # words about the tree
    text(90, y0 + 182, "ONE TREE", 24, GREEN, weight=800, spacing=3)
    text(90, y0 + 212, "height 32 · 2^{32} = 4,294,967,296 leaves", 16.5, MUTED)
    text(90, y0 + 236, "leaf e is the one-time public key e", 16.5, MUTED)
    text(90, y0 + 260, "e = 0 … 2^{32} − 1", 16.5, MUTED)
    text(90, y0 + 292, "Drawn: the top three levels and one", 15, DIM)
    text(90, y0 + 313, "subtree of height 4. A real path has", 15, DIM)
    text(90, y0 + 334, "32 nodes, π_{0} … π_{31}: 640 bytes.", 15, DIM)
    # the top of the tree: levels 32, 31 and 30
    y31, y30 = y0 + 180, y0 + 248
    r31 = cx + (50 if bit31 else -50)
    s31 = 2 * cx - r31
    r30 = r31 + (40 if bit30 else -40)
    s30 = 2 * r31 - r30
    line(cx, top, s31, y31, DIM, 1.2, opacity=0.75)
    line(cx, top, r31, y31, GREEN, 3)
    line(r31, y31, s30, y30, DIM, 1.2, opacity=0.75)
    line(r31, y31, r30, y30, GREEN, 3)
    # the subtree of height 4 around the leaf that signs
    sx = cx + 110
    level_y = [yb - 78 * level for level in range(5)]

    def leaf_x(k: int) -> float:
        return sx + 44 * (k - 7.5)

    def node_x(level: int, j: int) -> float:
        return (leaf_x(j << level) + leaf_x((j << level) + (1 << level) - 1)) / 2

    # the levels between them are not drawn: a dotted way, with three of its 26 path nodes
    ax, ay, bx, by = r30, y30 + 12, sx, level_y[4] - 13
    line(ax, ay, bx, by, GREEN, 3.2, dash="0.1 10")
    for t, side in ((0.19, 1), (0.42, -1), (0.75, 1)):
        px, py = ax + (bx - ax) * t, ay + (by - ay) * t
        line(px, py, px + 30 * side, py + 17, DIM, 1.2, opacity=0.75)
        circle(px + 30 * side, py + 17, 5.5, fill=AMBER)
    text(bx - 44, by - 34, "π_{4} … π_{29}", 17, AMBER, "end", 700)
    text(bx - 44, by - 13, "26 path nodes, not drawn", 14.5, MUTED, "end")
    circle(cx, top, 13, fill=GREEN, glow=True)
    text(cx - 26, top - 3, "root = N(32, 0)", 21, GREEN, "end", 700)
    text(cx - 26, top + 20, "the second half of the public key (panel 3)", 15.5, MUTED, "end")
    circle(r31, y31, 9, fill=PANEL, stroke=GREEN, sw=3)
    circle(s31, y31, 9, fill=AMBER, glow=True)
    circle(r30, y30, 9, fill=PANEL, stroke=GREEN, sw=3)
    circle(s30, y30, 9, fill=AMBER, glow=True)
    text(s31 + (-16 if bit31 else 16), y31 + 6, "π_{31}", 17, AMBER, "end" if bit31 else "start", 700)
    text(s30 + (16 if bit30 else -16), y30 + 6, "π_{30}", 17, AMBER, "start" if bit30 else "end", 700)
    text(max(r31, s31) + 26, y31 + 5, "level 31", 14, DIM)
    text(max(r30, s30) + 62, y30 + 5, "level 30", 14, DIM)
    for level in range(1, 5):
        for j in range(16 >> level):
            for child in (2 * j, 2 * j + 1):
                on_route = child == k_now >> (level - 1)
                line(node_x(level, j), level_y[level], node_x(level - 1, child), level_y[level - 1],
                     GREEN if on_route else DIM, 3 if on_route else 1.2, opacity=1 if on_route else 0.75)
    for level in range(1, 5):
        for j in range(16 >> level):
            nx, ny = node_x(level, j), level_y[level]
            if j == k_now >> level:
                circle(nx, ny, 9, fill=PANEL, stroke=GREEN, sw=3)
            elif j == (k_now >> level) ^ 1:
                circle(nx, ny, 9, fill=AMBER, glow=True)
            else:
                circle(nx, ny, 7, fill=PANEL, stroke=TEAL, sw=1.2, fo=1)
    # the leaves: those of the subtree, and a few of the others at both ends of the base
    for lx in [147 + 26 * k for k in range(4)] + [leaf_x(0) - 114 + 26 * k for k in range(3)]:
        rect(lx - 8, yb - 8, 16, 16, fill=DIM, fo=0.7, stroke=DIM, sw=1, rx=3)
    for lx in [leaf_x(15) + 50 + 26 * k for k in range(2)] + [1357, 1383]:
        rect(lx - 8, yb - 8, 16, 16, fill=PANEL, stroke=TEAL, sw=1.3, rx=3, so=0.8)
    for ex in (286, 366, (leaf_x(15) + 76 + 1357) / 2):
        text(ex, yb + 6, "…", 26, MUTED, "middle")
    for k in range(16):
        lx, ly = leaf_x(k), level_y[0]
        if k == k_now:
            rect(lx - 12, ly - 12, 24, 24, fill=VIOLET, stroke=TEXT, sw=1.5, rx=5, glow=True)
        elif k == k_now ^ 1:
            rect(lx - 11, ly - 11, 22, 22, fill=AMBER, rx=4, glow=True)
        elif k < k_now:
            rect(lx - 10, ly - 10, 20, 20, fill=DIM, fo=0.55, stroke=DIM, sw=1, rx=4)
            line(lx - 7, ly + 7, lx + 7, ly - 7, MUTED, 1.4)
        else:
            rect(lx - 10, ly - 10, 20, 20, fill=PANEL, stroke=TEAL, sw=1.3, rx=4)
    text(leaf_x(7) + 15, level_y[0] - 20, "π_{0}", 17, AMBER, weight=700)
    text(node_x(1, 2) - 15, level_y[1] + 2, "π_{1}", 17, AMBER, "end", 700)
    text(node_x(2, 0) - 15, level_y[2] + 2, "π_{2}", 17, AMBER, "end", 700)
    text(node_x(3, 1) + 16, level_y[3] + 2, "π_{3}", 17, AMBER, weight=700)
    text(node_x(3, 1) + 56, level_y[3] + 5, "level 3", 14, DIM)
    text(node_x(2, 3) + 20, level_y[2] + 5, "level 2", 14, DIM)
    text(node_x(1, 7) + 20, level_y[1] + 5, "level 1", 14, DIM)
    text(sx + 22, level_y[4] + 5, "level 4: N(4, e >> 4)", 14, DIM)
    by = yb + 26
    for xa, xb, label in ((139, leaf_x(k_now - 1) + 11, "leaf indices 0 … e − 1: used, never again"),
                          (leaf_x(k_now + 1) - 11, 1391, "leaf indices e + 1 … 2^{32} − 1: not used yet")):
        path(f"M{xa:.0f},{by - 6} V{by} H{xb:.0f} V{by - 6}", stroke=DIM, sw=1.3)
        text((xa + xb) / 2, by + 21, label, 15, MUTED, "middle")
    text(leaf_x(k_now), by + 20, "e", 19, VIOLET, "middle", 800, True)
    text(leaf_x(k_now), by + 44, "signs now", 14.5, VIOLET, "middle")
    # the legend of the drawing
    lx0, ly = 100, y0 + h - 30
    rect(lx0, ly - 13, 16, 16, fill=VIOLET, stroke=TEXT, sw=1.2, rx=4)
    text(lx0 + 26, ly, "the leaf that signs now", 15.5, MUTED)
    circle(lx0 + 252, ly - 5, 8, fill=AMBER)
    text(lx0 + 270, ly, "path nodes: hashes sent in the signature", 15.5, MUTED)
    circle(lx0 + 614, ly - 5, 8, fill=PANEL, stroke=GREEN, sw=3)
    text(lx0 + 632, ly, "nodes that the verifier recomputes", 15.5, MUTED)
    circle(lx0 + 926, ly - 5, 7, fill=PANEL, stroke=TEAL, sw=1.2)
    text(lx0 + 943, ly, "other nodes: only the signer computes them", 15.5, MUTED)
    # pruned keys: a note and a small tree in the free corner
    px, py, pw, ph = 1022, y0 + 84, 450, 292
    rect(px, py, pw, ph, fill=DIM, fo=0.1, stroke=MUTED, sw=1.2, rx=12, so=0.7, dash="6 5")
    text(px + 16, py + 28, "Pruned keys: only the leaves 0 … 2^{b} − 1", 16.5, TEXT, weight=700)
    para(px + 16, py + 52, "At each level z from b to 31, node 1 is not computed: it is a surrogate, "
                           "s_{z} = secrets(1, A(8, 0, z, 1)), from S. b is bound into P. The format and the "
                           "verification do not change. One seed makes one key.", pw - 32, 14.5, 1.36, fill=MUTED)
    text(px + 16, py + 152, "Small example:", 14, DIM, weight=700)
    text(px + 16, py + 171, "height 3, b = 1", 14, DIM)
    rows = [py + 156, py + 190, py + 224, py + 258]
    mx = px + 270
    nodes = {"r": (mx, rows[0]), "n2": (mx - 56, rows[1]), "s2": (mx + 56, rows[1]), "n1": (mx - 98, rows[2]),
             "s1": (mx - 14, rows[2]), "l0": (mx - 126, rows[3]), "l1": (mx - 70, rows[3])}
    for a, b in (("r", "n2"), ("r", "s2"), ("n2", "n1"), ("n2", "s1"), ("n1", "l0"), ("n1", "l1")):
        line(*nodes[a], *nodes[b], DIM, 1.4)
    for key in ("r", "n2", "n1"):
        circle(*nodes[key], 7, fill=PANEL, stroke=GREEN, sw=2.5)
    for key, name in (("s2", "s_{2}"), ("s1", "s_{1}")):
        nx, ny = nodes[key]
        rect(nx - 8, ny - 8, 16, 16, fill=PANEL, stroke=TEXT, sw=1.8, rx=3, dash="3 3")
        text(nx + 15, ny + 5, name + ": surrogate", 14, TEXT)
    for key, name in (("l0", "leaf 0"), ("l1", "leaf 1")):
        nx, ny = nodes[key]
        rect(nx - 8, ny - 8, 16, 16, fill=GREEN, fo=0.6, stroke=GREEN, sw=1.2, rx=3)
        text(nx, ny + 24, name, 13.5, MUTED, "middle")
    text(mx + 14, rows[0] + 5, "root", 14, GREEN, weight=700)
    # the right column
    rx0, rw = 1516, 794
    line(rx0 - 28, y0 + 84, rx0 - 28, y0 + h - 30, BORDER, 1.5)
    heading(rx0, y0 + 104, "The leaf index e is a 32-bit number")
    sy, cw, x = y0 + 122, 70, rx0
    cells = [(str(bit31), "bit 31"), (str(bit30), "bit 30"), ("26 bits that the drawing does not show", "bits 29 … 4")]
    cells += [(str(k_now >> b & 1), f"bit {b}") for b in (3, 2, 1, 0)]
    for value, label in cells:
        wide = len(value) > 1
        cwid = rw - 6 * cw if wide else cw
        rect(x, sy, cwid, 50, fill=VIOLET, fo=0.05 if wide else 0.15, stroke=VIOLET, sw=1.5, rx=7)
        if wide:
            text(x + cwid / 2, sy + 31, value, 15, MUTED, "middle")
        else:
            text(x + cwid / 2, sy + 34, value, 22, VIOLET, "middle", 700, True)
        text(x + cwid / 2, sy + 70, label, 13.5, MUTED, "middle", mono=True)
        x += cwid
    y = sy + 102
    text(rx0, y, "Bit z of e says where the path turns at level z. The bits above are those of the drawing.", 15.5,
         MUTED)
    for n, (bit, what) in enumerate((("0", "the node above e is a left child, and π_{z} is the right child of the "
                                           "same parent"),
                                     ("1", "the node above e is a right child, and π_{z} is the left child of the "
                                           "same parent"))):
        text(rx0 + 6, y + 26 + 22 * n, bit, 16, VIOLET, weight=700, mono=True)
        text(rx0 + 30, y + 26 + 22 * n, what, 15.5, MUTED)
    text(rx0, y + 80, "π_{z} = N(z, (e >> z) XOR 1)      z = 0 … 31", 16.5, BLUE, mono=True)
    y += 126
    heading(rx0, y, "Inner nodes")
    text(rx0, y + 28, "N(z, j) = Th(P, A(2, 0, z, j), N(z−1, 2j) || N(z−1, 2j+1))   z = 1 … 32", 16, BLUE, mono=True)
    y = para(rx0, y + 54, "N(0, e) is the leaf of one-time key e (panel 5), and N(32, 0) is the root. In a pruned key, "
                          "N(z,\u00a01) for z = b … 31 is the surrogate s_{z}.", rw, 15.5, fill=MUTED)
    y += 30
    heading(rx0, y, "What the signer keeps besides the seed")
    y = bullets(rx0, y + 30, [
        "[[teal|a cache of the levels from 10 up]], public data that S can rebuild. Full key: 2^{23} − 1 = 8,388,607 "
        "nodes of 20 bytes, about 160 MiB. A key with b = 20: 41,420 bytes.",
        "for each signature a full key rebuilds the 1,024 one-time keys under one node of level 10: 1,024 × 265 + "
        "1,023 = 272,383 permutations. It takes 10 path nodes from there and 22 from the cache.",
        "[[violet|the record of the used leaves]] (panel 8). S cannot rebuild it."],
                rw, TEAL, gap=6)
    y += 26
    heading(rx0, y, "What a signature contains")
    bullets(rx0, y + 30, [
        "[[amber|e]], the randomiser [[amber|R]], and one value of each of the 80 chains of key e (panel 5)",
        "the 32 path nodes [[amber|π_{0} … π_{31}]] of leaf e: 32 × 20 = 640 bytes",
        "not the seed S, and no tree node that is not on the path",
        "in all: 4 + 20 + 1,600 + 640 = 2,264 bytes (panel 6)"], rw, AMBER, gap=6)


def example_digits() -> list[int]:
    """The codeword of the test vector of Section 26.8.7: the first 20 bytes of its digest, two bits each."""
    d = bytes.fromhex("ffdbf69e7dbbe86f25fd82f5ae783e787b6de3bd")
    digits = [d[i // 4] >> (6 - 2 * (i % 4)) & 3 for i in range(80)]
    printed = ("3333 3123 3312 2132 1331 2323 3220 1233 0211 3331 "
               "2002 3311 2232 1320 0332 1320 1323 1231 3203 2331").replace(" ", "")
    assert "".join(map(str, digits)) == printed and sum(digits) == 160
    return digits


def panel_leaf(x0: float, y0: float, w: float, h: float) -> None:
    panel(x0, y0, w, h, 5, "Inside one leaf: the one-time key e is 80 hash chains of 4 positions (WOTS+C)", RED)
    text(90, y0 + 88, "e = number of the one-time key = its leaf index (one tree, no layers: a key is named by e "
                      "alone)  ·  i = number of the chain, 0 … 79  ·  every cell is one 20-byte value", 16.5, MUTED)
    digits = example_digits()
    cell, pitch, lab = 20, 25.6, 244

    def gx(i: int) -> float:
        return 264 + pitch * i

    rows = [y0 + 252 + 72 * p for p in range(4)]
    bus, prf = y0 + 182, y0 + 214
    text(lab, y0 + 136, "chain i", 14.5, MUTED, "end")
    text(lab, y0 + 162, "example digit x_{i}", 14.5, AMBER, "end", 600)
    text(lab, bus + 5, "S, the secret seed", 14.5, RED, "end", 600)
    text(lab, prf + 5, "1 SHAKE256 call", 14.5, BLUE, "end", 600)
    for p, (label, more) in enumerate((("position 0: the chain starts,", "the one-time private key"),
                                       ("position 1", None), ("position 2", None),
                                       ("position 3: the chain ends,", "hashed into the leaf"))):
        text(lab, rows[p] + (7 if more else 15), label, 14.5, TEXT, "end", opacity=0.9)
        if more:
            text(lab, rows[p] + 26, more, 14.5, RED if p == 0 else GREEN, "end", 600)
    mid = (gx(0) + gx(79) + cell) / 2
    line(gx(0), bus, gx(79) + cell, bus, RED, 3)
    line(mid, bus, mid, prf - 7, RED, 1.8)
    line(gx(0) + cell / 2, prf, gx(79) + cell / 2, prf, BLUE, 2.5)
    circle(mid, prf, 7.5, fill=BLUE)
    for i in range(80):
        line(gx(i) + cell / 2, prf, gx(i) + cell / 2, rows[0] - 3, BLUE, 1.3)
    for i in range(80):
        x = gx(i)
        text(x + cell / 2, y0 + 136, str(i), 11.5, MUTED, "middle", mono=True)
        text(x + cell / 2, y0 + 162, str(digits[i]), 15.5, AMBER, "middle", 700, True)
        for p in range(4):
            if p < 3:
                line(x + cell / 2, rows[p] + cell + 2, x + cell / 2, rows[p + 1] - 5, DIM, 1.3, "dim")
            if p < digits[i]:
                rect(x, rows[p], cell, cell, fill=RED, fo=0.78, stroke=RED, sw=1, rx=4)
            elif p == digits[i]:
                rect(x, rows[p], cell, cell, fill=AMBER, stroke=TEXT, sw=1.2, rx=4, glow=True)
            else:
                rect(x, rows[p], cell, cell, fill=GREEN, fo=0.16, stroke=GREEN, sw=1.4, rx=4)
    # the ends make the leaf
    by = rows[3] + 38
    path(f"M{gx(0):.0f},{by - 7} V{by} H{gx(79) + cell:.0f} V{by - 7}", stroke=GREEN, sw=1.8)
    bx = gx(79) + cell - 730
    line(bx + 365, by, bx + 365, by + 24, GREEN, 2, "green")
    box(bx, by + 28, 730, 62, GREEN, "leaf e = N(0, e): 20 bytes",
        "the one-time public key: one square of the tree in panel 4", 21, 15, glow=True)
    fy = by + 46
    for label, colour, formula, cost, note in (
            ("starts", BLUE, "C[i][0] = bytes 20i … 20i+19 of SHAKE256(P || A(5, e, 0, 0) || S)   i = 0 … 79",
             "12", "1,600 bytes of output"),
            ("steps", BLUE, "C[i][j+1] = Th(P, A(0, e, i, j), C[i][j])   j = 0, 1, 2", "240",
             "chain steps: 3 for each of the 80 chains"),
            ("leaf", GREEN, "leaf(e) = Th(P, A(1, e, 0, 0), C[0][3] || C[1][3] || … || C[79][3])", "13",
             "permutations: 1,642 bytes of input")):
        text(90, fy, label, 16, colour, weight=700)
        text(160, fy, formula, 16, TEXT, mono=True)
        pill(1152, fy, cost)
        text(1166, fy, note, 15, MUTED)
        fy += 34
    text(90, fy + 6, "12 + 240 + 13 = 265 Keccak permutations make one one-time key and its leaf. The input of the leaf "
                     "hash is P, the address and the 80 chain ends: 20 + 22 + 80 · 20 = 1,642 bytes, and "
                     "⌊1,642 / 136⌋ + 1 = 13.", 16.5, MUTED)
    # what the colours of the cells mean
    ly = fy + 52
    line(90, ly - 22, x0 + w - 40, ly - 22, BORDER, 1.2)
    text(90, ly + 8, "The example shows the key after it has signed one message.", 17, TEXT, weight=600)
    lx = 90
    for colour, kind, label in ((RED, "red", "secret for ever"),
                                (AMBER, "amber", "y_{i} = C[i][x_{i}]: sent in the signature"),
                                (GREEN, "green", "anyone can compute it now: hash forward")):
        if kind == "green":
            rect(lx, ly + 28, 20, 20, fill=GREEN, fo=0.16, stroke=GREEN, sw=1.4, rx=4)
        else:
            rect(lx, ly + 28, 20, 20, fill=colour, fo=0.85, rx=4)
        text(lx + 30, ly + 44, label, 16, MUTED)
        lx += 30 + width(label, 16) + 34
    text(90, ly + 76, "Before the signature every cell is secret. The digits are real: the official test vector at "
                      "leaf e = 3 of a key pruned", 15.5, DIM)
    text(90, ly + 98, "at b = 2, 80 digits with the sum 160 (Section 26.8.7 of the book).", 15.5, DIM)
    tx = 1250
    text(tx, ly + 8, "Why one message for each leaf", 17, RED, weight=700)
    para(tx, ly + 34, "Another message has another codeword, and at least one of its digits is smaller. To sign it, "
                      "the signer would reveal a red cell. From the two signatures everyone knows each chain from the "
                      "smaller of the two positions, and can sign other codewords with this leaf.", 1050, 16, 1.4,
         fill=MUTED)


def panel_sign(x0: float, y0: float, w: float, h: float) -> None:
    panel(x0, y0, w, h, 6, "Signing the 40-byte message m at leaf e", AMBER)
    steps(x0 + 40, y0 + 96, [
        ("R_{0} = first 20 bytes of Keccak-256(prf || P || FRAME || m || BE32(e))", True,
         "a start value from the secret and the message: no random source is needed, and signing is deterministic",
         None),
        ("R = (R_{0} + c) mod 2^{160}      for c = 0, 1, 2, …  (at most 2^{32} tries)", True,
         "20 bytes, big-endian; count upwards: a sum, not a hash", None),
        ("d = Keccak-256(R || P || root || FRAME || m || BE32(e))", True,
         "its first 20 bytes give 80 digits x_{0} … x_{79}, two bits each, highest first; one permutation a try", None),
        ("Stop at the first R whose digits make a codeword: x_{0} + x_{1} + … + x_{79} = 160.", False,
         "the chance is about 2^{−16.36} a try: about 84,352 tries of one Keccak permutation each", None),
        ("Reveal y_{i} = C[i][x_{i}] for the 80 chains of one-time key e, and add the 32 path nodes π of leaf e.",
         False, "the amber cells of panel 5 (160 chain steps) and the amber nodes of panel 4", None),
        ("The signature is (e, R, y, π). One tree, one one-time key, one path.", False,
         "BE32(x) is x on 4 bytes, big-endian; every number in the scheme is big-endian", None)], AMBER, 60)
    text(x0 + 40, y0 + 458, 'FRAME (20 bytes) = 00 12 || "leanXMSS:160-v1" || 00 00 00: it names the scheme and its '
                            'version', 15.5, BLUE, mono=True)
    bx, by = x0 + 40, y0 + 532
    segs = (("e", "4 B", "0–3", 92), ("R", "20 B", "4–23", 110),
            ("y_{0} … y_{79}: 80 × 20 B", "1,600 B", "24–1,623", 600),
            ("π_{0} … π_{31}: 32 × 20 B", "640 B", "1,624–2,263", 356))
    xs, x = [], bx
    for label, size, where, sw in segs:
        rect(x, by, sw, 44, fill=AMBER, fo=0.16, stroke=AMBER, sw=1.6, rx=7)
        text(x + sw / 2, by + 28, label, 15.5, AMBER, "middle", 700, True)
        text(x + sw / 2, by + 64, size, 14.5, TEXT, "middle", mono=True)
        text(x + sw / 2, by + 84, "bytes " + where if sw > 200 else where, 13.5, MUTED, "middle", mono=True)
        xs.append(x)
        x += sw + 4
    for a, b, label in ((1, 2, "made with the one-time key e (panel 5)"), (3, 3, "the path in the tree (panel 4)")):
        xa, xb = xs[a], xs[b] + segs[b][3]
        path(f"M{xa:.0f},{by - 8} V{by - 15} H{xb:.0f} V{by - 8}", stroke=MUTED, sw=1.3)
        text((xa + xb) / 2, by - 24, label, 15, MUTED, "middle")
    text(x0 + w - 40, by + 116, "e + R + y + π: 4 + 20 + 1,600 + 640 = 2,264 bytes", 17, AMBER, "end", 700, True)


def panel_verify(x0: float, y0: float, w: float, h: float) -> None:
    panel(x0, y0, w, h, 7, "Verifying with the 40-byte public key", GREEN)
    steps(x0 + 40, y0 + 96, [
        ("Reject unless pk and m are 40 bytes and the signature is 2,264 bytes.", False,
         "P = pk bytes 0–19, root = bytes 20–39; e = signature bytes 0–3, big-endian", None),
        ("d = Keccak-256(R || P || root || FRAME || m || BE32(e))", True,
         "reject unless its 80 digits sum to 160; x_{i} says at which position y_{i} stands", "1"),
        ("Walk every y_{i} from position x_{i} to position 3.", False,
         "hash forward 3 − x_{i} times: 3 · 80 − 160 = 80 steps in all", "80"),
        ("Hash the 80 chain ends into the leaf of key e.", False, "1,642 bytes of input", "13"),
        ("Climb the path π from the leaf to the top of the tree.", False,
         "at each of the 32 levels, hash the node with π_{z}; bit z of e gives the order", "32"),
        ("Accept if the top is root, the second half of the public key.", False, None, None)], GREEN, 63,
          x0 + w - 40)
    y = y0 + 96 + 6 * 63 + 6
    line(x0 + 40, y - 26, x0 + w - 40, y - 26, BORDER, 1.2)
    text(x0 + 40, y + 6, "1 + 80 + 13 + 32 = 126 Keccak permutations for one signature.", 18.5, GREEN, weight=700)
    para(x0 + 40, y + 36, "The number at the right of a step is its cost in Keccak permutations. The verifier does not "
                          "know b. Since 4 December 2026 the consensus draft accepts the leaf index that the signature "
                          "carries: it does not check which leaf a message used (panel 8).", w - 80, 15.5, fill=MUTED)


def panel_next(x0: float, y0: float, w: float, h: float) -> None:
    panel(x0, y0, w, h, 8, "Which one-time key is next? The signer's own counter chooses the leaf index", VIOLET)
    y = para(90, y0 + 98, "There is no stored list of one-time private keys and no pointer to a next key. The key of "
                          "leaf e is recomputed from S, P and its address whenever it is needed (panel 5). Each key has "
                          "its own address, so one key says nothing about another. Choosing the next one-time key "
                          "therefore means choosing the next leaf index. Since 5 December 2026 the PQ-Gasper draft "
                          "leaves this choice to the validator client, and its validator guide gives a counter as a "
                          "minimal example.", w - 80, 17.5, fill=TEXT)
    caption(90, y + 12, "THE EXAMPLE OF THE VALIDATOR GUIDE, STEP BY STEP")
    flow = (
        (VIOLET, "the counter", "XMSSLeafCounter.next_leaf_index",
         "One number for each key, kept by the validator client: the next leaf index that is not used."),
        (VIOLET, "the leaf index e", "get_next_xmss_leaf_index(counter)",
         "It returns e = next_leaf_index and moves the counter forward by 1, past this leaf."),
        (TEAL, "record first", "next_leaf_index = e + 1  →  disk",
         "Store the new value before the signature leaves the machine. The record must survive restarts and move "
         "with the key."),
        (RED, "the one-time private key e", "C[i][0] from S and A(5, e, 0, 0)",
         "One SHAKE256 call gives the 80 chain starts (panel 5). That is the key. Nothing was stored for it."),
        (AMBER, "sign and attach the path", "signature = (e, R, y, π)",
         "Find R and reveal 80 chain values (panel 6). Add the 32 path nodes of leaf e (panel 4)."))
    fy, fw, fh, fgap = y + 28, 416, 152, 35
    for n, (colour, title, code, body) in enumerate(flow):
        fx = 90 + n * (fw + fgap)
        rect(fx, fy, fw, fh, fill=colour, fo=0.1, stroke=colour, sw=1.6, rx=12)
        circle(fx + 26, fy + 27, 14, fill=colour)
        text(fx + 26, fy + 33, str(n + 1), 17, BG, "middle", 800)
        text(fx + 50, fy + 33, title, 17.5, colour, weight=700)
        text(fx + 20, fy + 64, code, 15, TEXT, mono=True, opacity=0.95)
        para(fx + 20, fy + 91, body, fw - 36, 15, 1.36, fill=MUTED)
        if n:
            line(fx - fgap + 5, fy + fh / 2, fx - 6, fy + fh / 2, MUTED, 2.2, "muted")
    # how the draft came to the counter
    hy = fy + fh + 44
    caption(90, hy - 16, "HOW THE DRAFT CAME TO THE COUNTER")
    hh, hgap = 158, 35
    history = (
        (DIM, MUTED, 425, "until 4 December 2026", "The clock chose the leaf",
         "The draft derived the leaf index from the slot and the duty. Verifiers rejected a signature at another "
         "leaf."),
        (MUTED, MUTED, 425, "4 December 2026 · commit 9e6a7e4",
         "“Stop enforcing which XMSS leaf a message is signed at”",
         "Verifiers accept the leaf index that the signature carries."),
        (VIOLET, VIOLET, 425, "5 December 2026 · commit 60f3e77",
         "“Replace slot-based XMSS leaves with a leaf counter”",
         "Each signing function takes the leaf index as an input. The validator client chooses it."))
    hx = 90.0
    for n, (colour, date_colour, hw, date, title, body) in enumerate(history):
        rect(hx, hy, hw, hh, fill=colour, fo=0.08, stroke=colour, sw=1.5, rx=12, dash="6 5" if n == 0 else None)
        text(hx + 20, hy + 30, date, 14.5, date_colour, weight=700, mono=True)
        ty = para(hx + 20, hy + 58, title, hw - 36, 16.5, 1.34, fill=TEXT, weight=700)
        para(hx + 20, ty + 4, body, hw - 36, 15, 1.36, fill=MUTED)
        line(hx + hw + 5, hy + hh / 2, hx + hw + hgap - 6, hy + hh / 2, MUTED, 2.2, "muted")
        hx += hw + hgap
    hw = 90 + w - 80 - hx
    rect(hx, hy, hw, hh, fill=VIOLET, fo=0.13, stroke=VIOLET, sw=2, rx=12)
    text(hx + 20, hy + 30, "22 December 2026 · the words of the validator guide", 14.5, VIOLET, weight=700, mono=True)
    ty = para(hx + 20, hy + 58, "“An XMSS key [[text|MUST NOT]] sign two different messages at the same leaf, because "
                                "that exposes the leaf and lets others forge signatures at it. A validator client "
                                "[[text|SHOULD]] therefore sign each message at a new leaf … and record that the leaf "
                                "is used before releasing the signature.”", hw - 40, 15.5, 1.38, fill=MUTED)
    para(hx + 20, ty + 6, "On the counter function: “This function is a minimal example of leaf management.”", hw - 40,
         15.5, 1.38, fill=MUTED)
    cy, cw = hy + hh + 28, 720
    ch = y0 + h - cy - 28
    cards = (
        (RED, "The one rule", [
            "[[text|A leaf index must never sign two different messages.]]",
            "Two messages have two codewords. Their two signatures show every chain from the smaller of the two "
            "positions, so anyone who sees both can forge with this leaf.",
            "The same message again at the same leaf shows nothing new: signing is deterministic and returns the "
            "same signature.",
            "No verifier checks which leaf a message uses (panel 7). Only the signer can keep the rule."]),
        (VIOLET, "How long 2^{32} leaves last with a counter (our arithmetic)", [
            "A key has 2^{32} = 4,294,967,296 leaves. A counter uses one leaf for each signature and leaves none "
            "out.",
            "One signature in every 12-second slot: 2^{32} × 12 s ≈ 596,523 days, about 1,634 years of 365 days.",
            "A builder that signs 1,000 bids in every slot: 2^{32} / 1,000 ≈ 4,294,967 slots, and "
            "4,294,967 × 12 s ≈ 596.5 days.",
            "A key pruned at b = 20 has 1,048,576 leaves: at 82,181 attestations a year, about 12.8 years.",
            "When all its leaves are used, the key cannot sign any more."]),
        (TEAL, "What the signer must guard", [
            "[[red|S]]: lose it and the key is lost; leak it and all its one-time keys are known. One seed makes one key.",
            "[[violet|The counter]]: after a restore from an old backup it repeats leaves, and a new message at an "
            "old leaf breaks the rule.",
            "The guide: a leaf is never used twice, “even across restarts, crashes, concurrent signing requests, and "
            "migrations between clients”.",
            "The cache of tree nodes is only a cache: public data that S can rebuild."]))
    for n, (colour, title, items) in enumerate(cards):
        cx = 90 + n * (cw + 30)
        rect(cx, cy, cw, ch, fill=colour, fo=0.07, stroke=colour, sw=1.5, rx=14, so=0.8)
        text(cx + 24, cy + 36, title, 19.5, colour, weight=700)
        bullets(cx + 24, cy + 70, items, cw - 48, colour, 15.5, 7)


def main() -> None:
    gap, top = 25, 290
    r1, r2, r3, r4, r5 = 500, 944, 846, 670, 874
    y1 = top
    y2 = y1 + r1 + gap
    y3 = y2 + r2 + gap
    y4 = y3 + r3 + gap
    y5 = y4 + r4 + gap
    height = y5 + r5 + 96
    header()
    panel_private(50, y1, 740, r1)
    panel_hash(810, y1, 780, r1)
    panel_public(1610, y1, 740, r1)
    panel_tree(50, y2, 2300, r2)
    panel_leaf(50, y3, 2300, r3)
    panel_sign(50, y4, 1250, r4)
    panel_verify(1320, y4, 1030, r4)
    panel_next(50, y5, 2300, r5)
    text(60, height - 58, "Illustration, not data: panel 4 draws the top three levels of the tree and one subtree of "
                          "height 4, where a full tree has 32 levels; its small pruned key has height 3. The digits of panel 5 are those of a real test "
                          "vector.", 15, DIM)
    text(60, height - 36, "State of 22 December 2026. The scheme is under audit and is not final.", 15, DIM)
    markers = "".join(
        f'<marker id="a-{name}" viewBox="0 0 10 10" refX="8.5" refY="5" markerUnits="userSpaceOnUse" '
        f'markerWidth="{7 if name == "dim" else 13}" markerHeight="{7 if name == "dim" else 13}" orient="auto">'
        f'<path d="M0,0.8 L10,5 L0,9.2 z" fill="{colour}"/></marker>' for name, colour in COLORS.items())
    head = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {height}" width="{W}" height="{height}" xml:space="preserve">
<title>leanXMSS: where the keys are and how the next one-time key is chosen</title>
<defs>
<style>text{{font-family:{SANS};white-space:pre}}.m{{font-family:{MONO}}}</style>
<linearGradient id="title" x1="0" x2="1" y1="0" y2="0"><stop offset="0" stop-color="{GREEN}"/><stop offset="0.5" stop-color="{BLUE}"/><stop offset="1" stop-color="{VIOLET}"/></linearGradient>
<linearGradient id="tri" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="{GREEN}" stop-opacity="0.22"/><stop offset="1" stop-color="{GREEN}" stop-opacity="0.03"/></linearGradient>
<radialGradient id="blob1" cx="0.12" cy="0.02" r="0.5"><stop offset="0" stop-color="{VIOLET}" stop-opacity="0.2"/><stop offset="1" stop-color="{VIOLET}" stop-opacity="0"/></radialGradient>
<radialGradient id="blob2" cx="0.95" cy="0.4" r="0.55"><stop offset="0" stop-color="{GREEN}" stop-opacity="0.1"/><stop offset="1" stop-color="{GREEN}" stop-opacity="0"/></radialGradient>
<radialGradient id="blob3" cx="0.2" cy="0.98" r="0.5"><stop offset="0" stop-color="{BLUE}" stop-opacity="0.13"/><stop offset="1" stop-color="{BLUE}" stop-opacity="0"/></radialGradient>
<pattern id="grid" width="50" height="50" patternUnits="userSpaceOnUse"><path d="M50,0 H0 V50" fill="none" stroke="#ffffff" stroke-opacity="0.028" stroke-width="1"/></pattern>
<filter id="glow" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
{markers}
</defs>
<rect width="{W}" height="{height}" fill="{BG}"/>
<rect width="{W}" height="{height}" fill="url(#grid)"/>
<rect width="{W}" height="{height}" fill="url(#blob1)"/>
<rect width="{W}" height="{height}" fill="url(#blob2)"/>
<rect width="{W}" height="{height}" fill="url(#blob3)"/>
"""
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(head + "\n".join(out) + "\n</svg>\n", encoding="utf-8", newline="\n")
    print(f"wrote {OUT} ({W} x {height}, {len(out)} elements)")


if __name__ == "__main__":
    main()
