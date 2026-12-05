"""Quantity take-off from a synthetic underground duct network.

A clean-room illustration of the approach described in
case-studies/02-utility-takeoff-automation.md. It is NOT the production
tool: the data is invented, the code is standard-library Python, and the
parameters are generic.

The synthetic drawing reproduces four things that make a real take-off
hard to automate:

    * the design is drawn twice (a second copy sits 1,000 m east), so a
      naive sum double counts;
    * ducts stop a few metres short of the equipment they connect to;
    * one duct contains a true arc, stored as a polyline bulge;
    * some pieces carry no size label.

Pipeline
    1. Keep only the pieces inside the take-off window.
    2. Measure each piece, arcs included.
    3. Cluster piece ends into nodes with union-find.
    4. Attach dangling ends to nearby equipment and add the gap.
    5. Chain pieces through plain two-way nodes into runs.
    6. Give each run its size label. A run with no label is flagged for
       review. It is never guessed.
    7. Total by size, compare with a manual sheet, write an SVG picture.

Run:  python network_takeoff.py
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from pathlib import Path

Point = tuple[float, float]

SNAP = 0.05                    # m. Piece ends closer than this are one node.
EQUIP_GAP = 5.0                # m. A dangling end this close to equipment connects to it.
WINDOW = (0.0, 0.0, 400.0, 260.0)   # min x, min y, max x, max y
UNTYPED = "UNTYPED"

QUARTER_ARC = math.tan(math.radians(90) / 4)   # bulge of a 90 degree arc


@dataclass
class Piece:
    """One drafted polyline. Each vertex is (x, y, bulge to the next vertex)."""
    vertices: list[tuple[float, float, float]]
    label: str | None = None

    @property
    def start(self) -> Point:
        return self.vertices[0][:2]

    @property
    def end(self) -> Point:
        return self.vertices[-1][:2]

    @property
    def length(self) -> float:
        return sum(segment_length(a[:2], b[:2], a[2]) for a, b in zip(self.vertices, self.vertices[1:]))

    def shifted(self, dx: float) -> "Piece":
        return Piece([(x + dx, y, b) for x, y, b in self.vertices], self.label)


@dataclass
class Run:
    pieces: list[Piece]
    ends: tuple[str, str]
    drawn: float            # length of the drafted pieces
    extension: float        # gap closed at equipment
    size: str = UNTYPED

    @property
    def length(self) -> float:
        return self.drawn + self.extension


def line(*points: Point, label: str | None = None) -> Piece:
    return Piece([(x, y, 0.0) for x, y in points], label)


EQUIPMENT: dict[str, Point] = {
    "TX1": (40, 40), "PB1": (160, 40), "PB2": (160, 160),
    "PB3": (300, 160), "TX2": (360, 60), "RISER": (40, 160),
}

DESIGN: list[Piece] = [
    line((43, 40), (100, 40), label="100 mm"),
    line((100, 40), (157, 40)),                           # unlabelled: inherits from its run
    line((160, 43), (160, 100), label="100 mm"),
    line((160, 100), (160, 157), label="100 mm"),
    line((160, 100), (230, 100)),                         # unlabelled stub: flagged
    line((163, 160), (297, 160), label="64 mm"),
    Piece([(300, 157, 0.0), (300, 100, QUARTER_ARC), (340, 60, 0.0), (357, 60, 0.0)], "64 mm"),
    line((157, 160), (43, 160), label="64 mm"),
]

# The drawing holds the design twice. Only the copy in the window counts.
DRAWING: list[Piece] = DESIGN + [p.shifted(1000.0) for p in DESIGN]

MANUAL_SHEET = {"100 mm": 240.5, "64 mm": 401.9}   # synthetic "hand-measured" totals


# ---------------------------------------------------------------- geometry

def dist(p: Point, q: Point) -> float:
    return math.hypot(q[0] - p[0], q[1] - p[1])


def segment_length(p: Point, q: Point, bulge: float) -> float:
    """Length of a polyline segment. A non-zero bulge makes it a circular arc."""
    chord = dist(p, q)
    if abs(bulge) < 1e-12:
        return chord
    theta = 4.0 * math.atan(abs(bulge))            # included angle
    return chord * theta / (2.0 * math.sin(theta / 2.0))


def in_window(piece: Piece, window: tuple[float, float, float, float] = WINDOW) -> bool:
    x0, y0, x1, y1 = window
    return all(x0 <= x <= x1 and y0 <= y <= y1 for x, y, _ in piece.vertices)


# -------------------------------------------------------------- union-find

class DisjointSet:
    def __init__(self, size: int):
        self.parent = list(range(size))

    def find(self, i: int) -> int:
        while self.parent[i] != i:
            self.parent[i] = self.parent[self.parent[i]]
            i = self.parent[i]
        return i

    def union(self, i: int, j: int) -> None:
        self.parent[self.find(i)] = self.find(j)


def cluster_ends(pieces: list[Piece]) -> list[tuple[int, int]]:
    """Return (start node, end node) for each piece. Ends within SNAP share a node."""
    ends = [p for piece in pieces for p in (piece.start, piece.end)]
    sets = DisjointSet(len(ends))
    cells: dict[tuple[int, int], list[int]] = {}
    for i, (x, y) in enumerate(ends):
        cx, cy = math.floor(x / SNAP), math.floor(y / SNAP)
        for nx in (cx - 1, cx, cx + 1):
            for ny in (cy - 1, cy, cy + 1):
                for j in cells.get((nx, ny), ()):
                    if dist(ends[i], ends[j]) <= SNAP:
                        sets.union(i, j)
        cells.setdefault((cx, cy), []).append(i)
    return [(sets.find(2 * k), sets.find(2 * k + 1)) for k in range(len(pieces))]


# ----------------------------------------------------------------- takeoff

@dataclass
class Takeoff:
    pieces: list[Piece]
    ignored: int
    runs: list[Run]
    totals: dict[str, float] = field(default_factory=dict)


def take_off(drawing: list[Piece] = DRAWING, equipment: dict[str, Point] = EQUIPMENT) -> Takeoff:
    pieces = [p for p in drawing if in_window(p)]
    node_of = cluster_ends(pieces)

    incident: dict[int, list[int]] = {}
    position: dict[int, Point] = {}
    for k, (a, b) in enumerate(node_of):
        incident.setdefault(a, []).append(k)
        incident.setdefault(b, []).append(k)
        position[a], position[b] = pieces[k].start, pieces[k].end

    # A dangling end near an equipment symbol connects to it across the gap.
    attached: dict[int, tuple[str, float]] = {}
    for node, touching in incident.items():
        if len(touching) != 1 or not equipment:
            continue
        name, where = min(equipment.items(), key=lambda item: dist(position[node], item[1]))
        gap = dist(position[node], where)
        if gap <= EQUIP_GAP:
            attached[node] = (name, gap)

    def is_terminal(node: int) -> bool:
        return node in attached or len(incident[node]) != 2

    def end_name(node: int) -> str:
        if node in attached:
            return attached[node][0]
        return "junction" if len(incident[node]) >= 3 else "open end"

    runs: list[Run] = []
    used: set[int] = set()
    for start in sorted(n for n in incident if is_terminal(n)):
        for first in incident[start]:
            if first in used:
                continue
            chain, node, k = [], start, first
            while True:
                used.add(k)
                chain.append(pieces[k])
                a, b = node_of[k]
                node = b if node == a else a
                if is_terminal(node):
                    break
                k = next(j for j in incident[node] if j != k)
            extension = sum(attached[n][1] for n in (start, node) if n in attached)
            labels = {p.label for p in chain if p.label}
            size = labels.pop() if len(labels) == 1 else UNTYPED
            runs.append(Run(chain, (end_name(start), end_name(node)),
                            sum(p.length for p in chain), extension, size))

    totals: dict[str, float] = {}
    for r in runs:
        totals[r.size] = totals.get(r.size, 0.0) + r.length
    return Takeoff(pieces, len(drawing) - len(pieces), runs, totals)


# ------------------------------------------------------------------ render

SIZE_COLOUR = {"100 mm": "#2563eb", "64 mm": "#0f766e", UNTYPED: "#dc2626"}


def render_svg(result: Takeoff, equipment: dict[str, Point] = EQUIPMENT,
               manual: dict[str, float] = MANUAL_SHEET) -> str:
    scale, pad_x, pad_y = 1.85, 30, 80
    width, height = 1000, 500
    max_y = 200.0

    def px(p: Point) -> tuple[float, float]:
        return (pad_x + p[0] * scale, pad_y + (max_y - p[1]) * scale)

    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        f'font-family="Segoe UI, Helvetica, Arial, sans-serif">',
        f'<rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="12" fill="#ffffff" stroke="#d0d7de"/>',
        '<text x="40" y="38" font-size="20" font-weight="600" fill="#111827">'
        'Duct take-off from drawing geometry</text>',
        '<text x="40" y="58" font-size="13" fill="#4b5563">'
        'Synthetic network. Runs are chained between equipment, measured with arcs, and totalled by size.</text>',
    ]

    for run in result.runs:
        colour = SIZE_COLOUR[run.size]
        dash = ' stroke-dasharray="9 6"' if run.size == UNTYPED else ""
        for piece in run.pieces:
            x, y = px(piece.start)
            path = [f"M{x:.1f},{y:.1f}"]
            for a, b in zip(piece.vertices, piece.vertices[1:]):
                x, y = px(b[:2])
                if abs(a[2]) < 1e-12:
                    path.append(f"L{x:.1f},{y:.1f}")
                else:
                    theta = 4.0 * math.atan(abs(a[2]))
                    radius = dist(a[:2], b[:2]) / (2.0 * math.sin(theta / 2.0)) * scale
                    sweep = 0 if a[2] > 0 else 1     # screen y points down
                    path.append(f"A{radius:.1f},{radius:.1f} 0 {int(theta > math.pi)},{sweep} {x:.1f},{y:.1f}")
            out.append(f'<path d="{" ".join(path)}" fill="none" stroke="{colour}" stroke-width="4" '
                       f'stroke-linecap="round" stroke-linejoin="round"{dash}/>')

    # Label anchors for the synthetic layout: world x, world y, pixel dx, pixel dy.
    label_at = {
        frozenset(("TX1", "PB1")): (100, 40, 0, -12),
        frozenset(("PB1", "junction")): (160, 70, 12, 4),
        frozenset(("PB2", "junction")): (160, 130, 12, 4),
        frozenset(("junction", "open end")): (195, 100, 0, -12),
        frozenset(("PB2", "PB3")): (230, 160, 0, -12),
        frozenset(("PB3", "TX2")): (328, 88, 14, -8),
        frozenset(("PB2", "RISER")): (100, 160, 0, -12),
    }
    for run in result.runs:
        wx, wy, dx, dy = label_at.get(frozenset(run.ends), (*run.pieces[0].start, 0, -12))
        x, y = px((wx, wy))
        anchor = "middle" if dx == 0 else "start"
        out.append(f'<text x="{x + dx:.1f}" y="{y + dy:.1f}" font-size="13" text-anchor="{anchor}" '
                   f'fill="{SIZE_COLOUR[run.size]}" font-weight="600">{run.length:.1f} m</text>')

    for name, where in equipment.items():
        x, y = px(where)
        out.append(f'<rect x="{x - 9:.1f}" y="{y - 9:.1f}" width="18" height="18" rx="3" '
                   'fill="#ffffff" stroke="#111827" stroke-width="1.8"/>')
        below = name in ("TX1", "PB1", "TX2")
        out.append(f'<text x="{x:.1f}" y="{y + (30 if below else -16):.1f}" font-size="12.5" '
                   f'text-anchor="middle" fill="#111827" font-weight="600">{name}</text>')

    legend_y = height - 28
    x = 40
    for size, text in (("100 mm", "100 mm duct"), ("64 mm", "64 mm duct"), (UNTYPED, "No size label: flagged for review")):
        dash = ' stroke-dasharray="9 6"' if size == UNTYPED else ""
        out.append(f'<line x1="{x}" y1="{legend_y - 4}" x2="{x + 30}" y2="{legend_y - 4}" '
                   f'stroke="{SIZE_COLOUR[size]}" stroke-width="4"{dash}/>')
        out.append(f'<text x="{x + 38}" y="{legend_y}" font-size="13" fill="#374151">{text}</text>')
        x += 60 + 7.5 * len(text)
    out.append(f'<rect x="{x}" y="{legend_y - 13}" width="18" height="18" rx="3" '
               'fill="#ffffff" stroke="#111827" stroke-width="1.8"/>')
    out.append(f'<text x="{x + 26}" y="{legend_y}" font-size="13" fill="#374151">'
               'Equipment. Ducts are drawn short of it; the gap is added.</text>')

    tx, ty = 735, 120
    cols = (tx, tx + 120, tx + 180, tx + 235)
    out.append(f'<text x="{tx}" y="{ty - 22}" font-size="14" font-weight="600" fill="#111827">Take-off against manual sheet</text>')
    for cx, head, anchor in zip(cols, ("Size", "Automated", "Manual", "Diff"), ("start", "end", "end", "end")):
        out.append(f'<text x="{cx}" y="{ty}" font-size="13" fill="#6b7280" text-anchor="{anchor}">{head}</text>')
    out.append(f'<line x1="{tx}" y1="{ty + 8}" x2="{tx + 235}" y2="{ty + 8}" stroke="#d0d7de"/>')
    row_y = ty + 30
    for size in manual:
        auto = result.totals.get(size, 0.0)
        diff = 100.0 * (auto - manual[size]) / manual[size]
        cells = (size, f"{auto:.2f}", f"{manual[size]:.2f}", f"{diff:+.2f}%")
        for cx, text, anchor in zip(cols, cells, ("start", "end", "end", "end")):
            out.append(f'<text x="{cx}" y="{row_y}" font-size="14" fill="#111827" text-anchor="{anchor}">{text}</text>')
        row_y += 24
    flagged = result.totals.get(UNTYPED, 0.0)
    out.append(f'<text x="{tx}" y="{row_y}" font-size="14" fill="#dc2626">Flagged</text>')
    out.append(f'<text x="{cols[1]}" y="{row_y}" font-size="14" fill="#dc2626" text-anchor="end">{flagged:.2f}</text>')
    out.append(f'<text x="{tx}" y="{row_y + 44}" font-size="13" fill="#4b5563">'
               f'{result.ignored} pieces in a duplicate copy of</text>')
    out.append(f'<text x="{tx}" y="{row_y + 62}" font-size="13" fill="#4b5563">'
               'the design were left out by the window.</text>')
    out.append("</svg>")
    return "\n".join(out)


# -------------------------------------------------------------------- main

def main() -> None:
    result = take_off()
    print(f"Pieces in drawing: {len(DRAWING)}  inside window: {len(result.pieces)}  ignored copy: {result.ignored}")
    print(f"Runs: {len(result.runs)}")
    for run in result.runs:
        print(f"  {run.ends[0]:>8} -> {run.ends[1]:<8}  {run.size:<8} {run.length:8.2f} m"
              f"  ({len(run.pieces)} piece(s), {run.extension:.2f} m gap closed)")
    print("Size      Automated    Manual     Diff")
    for size in MANUAL_SHEET:
        auto, manual = result.totals.get(size, 0.0), MANUAL_SHEET[size]
        print(f"{size:<8} {auto:10.2f} {manual:9.2f} {100 * (auto - manual) / manual:+7.2f}%")
    print(f"Flagged for review (no size label): {result.totals.get(UNTYPED, 0.0):.2f} m")
    naive = sum(p.length for p in DRAWING)
    print(f"Naive sum of every piece in the drawing: {naive:.2f} m (double counts the copy, misses the gaps)")

    target = Path(__file__).resolve().parents[2] / "assets" / "network-takeoff-demo.svg"
    target.parent.mkdir(exist_ok=True)
    target.write_text(render_svg(result), encoding="utf-8")
    print(f"Wrote {target}")


if __name__ == "__main__":
    main()
