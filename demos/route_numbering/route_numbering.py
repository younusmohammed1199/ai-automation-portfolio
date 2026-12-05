"""Route walk and callout numbering on a synthetic conduit network.

A clean-room illustration of the approach described in
case-studies/01-route-callout-automation.md. It is NOT the production
tool: the data is invented, the code is standard-library Python, and the
parameters are generic.

Pipeline
    1. Split segments where another piece ends on them (T-touches).
    2. Snap coincident vertices and build the route graph.
    3. Classify nodes: ends, junctions and real bends. A collinear
       vertex of degree 2 is a drafting break and is ignored.
    4. Trace the edges that connect nodes and measure them.
    5. Walk the route from the westernmost end, always taking the
       straightest unvisited edge, jumping to the nearest unfinished
       node at a dead end. Number nodes in the order they are reached.
    6. Place each callout bubble where it has the most clearance.
    7. Write the schedule (from, to, length) and an SVG picture.

Run:  python route_numbering.py
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path

Point = tuple[float, float]

SNAP = 0.05            # m. Vertices closer than this are one point.
BEND_DEG = 30.0        # A degree-2 vertex turning this much is a node.
BUBBLE_R = 5.0         # m. Callout bubble radius.
BUBBLE_OFFSET = 12.0   # m. Bubble centre distance from its node.

# Synthetic network, metres. Each list is one drafted polyline.
PIECES: list[list[Point]] = [
    [(0, 0), (70, 0)],                           # main street, piece 1
    [(70, 0), (130, 0), (170, 25), (230, 25)],   # piece 2: starts at a drafting break
    [(100, 0), (100, 60), (100, 110)],           # side street: T-touch mid-segment
    [(100, 110), (60, 110)],                     # cul-de-sac: a 90 degree bend
    [(170, 25), (170, -20)],                     # service stub at a bend vertex
    [(20, -30), (90, -30)],                      # separate run across the road
]


# ---------------------------------------------------------------- geometry

def dist(p: Point, q: Point) -> float:
    return math.hypot(q[0] - p[0], q[1] - p[1])


def unit(p: Point, q: Point) -> Point:
    d = dist(p, q)
    return ((q[0] - p[0]) / d, (q[1] - p[1]) / d)


def dot(u: Point, v: Point) -> float:
    return u[0] * v[0] + u[1] * v[1]


def point_segment(p: Point, a: Point, b: Point) -> tuple[float, float]:
    """Distance from p to segment ab, and the projection parameter t in [0, 1]."""
    ax, ay = b[0] - a[0], b[1] - a[1]
    length2 = ax * ax + ay * ay
    if length2 == 0:
        return dist(p, a), 0.0
    t = ((p[0] - a[0]) * ax + (p[1] - a[1]) * ay) / length2
    t = max(0.0, min(1.0, t))
    foot = (a[0] + t * ax, a[1] + t * ay)
    return dist(p, foot), t


def ceil_metres(length: float) -> int:
    """Round up to whole metres without letting float dust add a metre."""
    return math.ceil(length - 1e-6)


# ------------------------------------------------------------------- graph

def split_at_touches(pieces: list[list[Point]]) -> list[tuple[Point, Point]]:
    """Return all segments, split wherever a piece ends on another segment."""
    segments = [(a, b) for piece in pieces for a, b in zip(piece, piece[1:])]
    ends = [p for piece in pieces for p in (piece[0], piece[-1])]
    changed = True
    while changed:
        changed = False
        for end in ends:
            for i, (a, b) in enumerate(segments):
                if dist(end, a) < SNAP or dist(end, b) < SNAP:
                    continue
                d, _ = point_segment(end, a, b)
                if d < SNAP:
                    segments[i:i + 1] = [(a, end), (end, b)]
                    changed = True
                    break
            if changed:
                break
    return segments


class Graph:
    """Undirected graph over snapped vertices."""

    def __init__(self, segments: list[tuple[Point, Point]]):
        self.points: list[Point] = []
        self.adj: dict[int, set[int]] = {}
        for a, b in segments:
            i, j = self._index(a), self._index(b)
            if i != j:
                self.adj.setdefault(i, set()).add(j)
                self.adj.setdefault(j, set()).add(i)

    def _index(self, p: Point) -> int:
        # Linear scan is fine at demo size. Production uses a spatial grid.
        for i, q in enumerate(self.points):
            if dist(p, q) < SNAP:
                return i
        self.points.append(p)
        return len(self.points) - 1

    def turn_degrees(self, v: int) -> float:
        """Deflection at a degree-2 vertex. 0 means dead straight."""
        a, b = sorted(self.adj[v])
        cos = dot(unit(self.points[a], self.points[v]), unit(self.points[v], self.points[b]))
        return math.degrees(math.acos(max(-1.0, min(1.0, cos))))

    def classify(self) -> dict[int, str]:
        """Map node index to 'end', 'junction' or 'bend'. Pass-throughs are left out."""
        nodes: dict[int, str] = {}
        for v, neighbours in self.adj.items():
            if len(neighbours) == 1:
                nodes[v] = "end"
            elif len(neighbours) >= 3:
                nodes[v] = "junction"
            elif self.turn_degrees(v) >= BEND_DEG:
                nodes[v] = "bend"
        return nodes


@dataclass
class Edge:
    path: list[int]      # vertex indices from node to node
    length: float

    @property
    def a(self) -> int:
        return self.path[0]

    @property
    def b(self) -> int:
        return self.path[-1]


def trace_edges(graph: Graph, nodes: dict[int, str]) -> list[Edge]:
    """Follow every arm out of every node, through pass-through vertices."""
    edges: list[Edge] = []
    seen: set[tuple[int, int]] = set()
    for n in sorted(nodes):
        for first in sorted(graph.adj[n]):
            if (n, first) in seen:
                continue
            path = [n, first]
            while path[-1] not in nodes:
                prev, cur = path[-2], path[-1]
                path.append(next(v for v in graph.adj[cur] if v != prev))
            seen.add((n, first))
            seen.add((path[-1], path[-2]))
            length = sum(dist(graph.points[u], graph.points[v]) for u, v in zip(path, path[1:]))
            edges.append(Edge(path, length))
    return edges


# -------------------------------------------------------------------- walk

@dataclass
class Walk:
    numbers: dict[int, int]            # node index -> callout number
    rows: list[tuple[int, int, int]]   # (from number, to number, whole metres)
    jumps: list[tuple[int, int]]       # (node left, node jumped to)


def walk_route(graph: Graph, nodes: dict[int, str], edges: list[Edge]) -> Walk:
    pts = graph.points
    incident: dict[int, list[int]] = {n: [] for n in nodes}
    for i, e in enumerate(edges):
        incident[e.a].append(i)
        if e.b != e.a:
            incident[e.b].append(i)
    unvisited = set(range(len(edges)))

    ends = [n for n, kind in nodes.items() if kind == "end"]
    current = min(ends, key=lambda n: pts[n])          # westernmost, then southernmost
    numbers = {current: 1}
    rows: list[tuple[int, int, int]] = []
    jumps: list[tuple[int, int]] = []
    heading: Point | None = None

    while unvisited:
        options = [i for i in incident[current] if i in unvisited]
        if not options:
            open_nodes = [n for n in nodes if any(i in unvisited for i in incident[n])]
            target = min(open_nodes, key=lambda n: dist(pts[current], pts[n]))
            jumps.append((current, target))
            numbers.setdefault(target, len(numbers) + 1)
            current, heading = target, None
            continue

        def straightness(i: int) -> float:
            path = edges[i].path if edges[i].a == current else edges[i].path[::-1]
            return dot(heading, unit(pts[path[0]], pts[path[1]])) if heading else 0.0

        chosen = max(options, key=straightness)
        unvisited.discard(chosen)
        edge = edges[chosen]
        path = edge.path if edge.a == current else edge.path[::-1]
        nxt = path[-1]
        numbers.setdefault(nxt, len(numbers) + 1)
        rows.append((numbers[current], numbers[nxt], ceil_metres(edge.length)))
        heading = unit(pts[path[-2]], pts[path[-1]])
        current = nxt

    return Walk(numbers, rows, jumps)


# --------------------------------------------------------------- placement

def place_bubbles(graph: Graph, walk: Walk) -> dict[int, Point]:
    """Put each bubble where it is farthest from the route and other bubbles."""
    pts = graph.points
    segments = [(pts[u], pts[v]) for u in graph.adj for v in graph.adj[u] if u < v]
    placed: dict[int, Point] = {}
    for node in sorted(walk.numbers, key=walk.numbers.get):
        best, best_score = None, -1.0
        for step in range(24):
            angle = math.radians(step * 15)
            c = (pts[node][0] + BUBBLE_OFFSET * math.cos(angle),
                 pts[node][1] + BUBBLE_OFFSET * math.sin(angle))
            clear_route = min(point_segment(c, a, b)[0] for a, b in segments)
            clear_bubbles = min((dist(c, o) - BUBBLE_R for o in placed.values()), default=math.inf)
            score = min(clear_route, clear_bubbles)
            if score > best_score + 1e-9:
                best, best_score = c, score
        placed[node] = best
    return placed


# ------------------------------------------------------------------ render

KIND_COLOUR = {"end": "#0f766e", "bend": "#b45309", "junction": "#7c3aed"}


def render_svg(graph: Graph, nodes: dict[int, str], walk: Walk, bubbles: dict[int, Point]) -> str:
    pts = graph.points
    scale, pad_x, pad_y = 2.6, 40, 70
    min_x, max_y = -25.0, 135.0
    width, height = 1000, 580

    def px(p: Point) -> tuple[float, float]:
        return (pad_x + (p[0] - min_x) * scale, pad_y + (max_y - p[1]) * scale)

    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        f'font-family="Segoe UI, Helvetica, Arial, sans-serif">',
        f'<rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="12" fill="#ffffff" stroke="#d0d7de"/>',
        '<text x="40" y="38" font-size="20" font-weight="600" fill="#111827">'
        'Route walk and callout numbering</text>',
        '<text x="40" y="58" font-size="13" fill="#4b5563">'
        'Synthetic network. Callouts are numbered in walk order; lengths round up to whole metres.</text>',
    ]
    for a, b in walk.jumps:
        (x1, y1), (x2, y2) = px(pts[a]), px(pts[b])
        out.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                   'stroke="#9ca3af" stroke-width="1.5" stroke-dasharray="6 5"/>')
    for u in graph.adj:
        for v in graph.adj[u]:
            if u < v:
                (x1, y1), (x2, y2) = px(pts[u]), px(pts[v])
                out.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                           'stroke="#2563eb" stroke-width="4" stroke-linecap="round"/>')
    for v in graph.adj:
        if v not in nodes:                      # a drafting break that was ignored
            x, y = px(pts[v])
            out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4" fill="#ffffff" stroke="#6b7280" stroke-width="1.5"/>')
    for node, number in walk.numbers.items():
        (nx, ny), (bx, by) = px(pts[node]), px(bubbles[node])
        r = BUBBLE_R * scale
        out.append(f'<line x1="{nx:.1f}" y1="{ny:.1f}" x2="{bx:.1f}" y2="{by:.1f}" stroke="#111827" stroke-width="1.2"/>')
        out.append(f'<circle cx="{nx:.1f}" cy="{ny:.1f}" r="5.5" fill="{KIND_COLOUR[nodes[node]]}"/>')
        out.append(f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="{r:.1f}" fill="#ffffff" stroke="#111827" stroke-width="1.5"/>')
        out.append(f'<text x="{bx:.1f}" y="{by + 5:.1f}" font-size="14" font-weight="600" '
                   f'text-anchor="middle" fill="#111827">{number}</text>')

    legend_y = height - 28
    legend = [("end", "Route end"), ("junction", "Junction"), ("bend", "Bend of 30° or more")]
    x = 40
    for kind, label in legend:
        out.append(f'<circle cx="{x}" cy="{legend_y - 4}" r="5.5" fill="{KIND_COLOUR[kind]}"/>')
        out.append(f'<text x="{x + 12}" y="{legend_y}" font-size="13" fill="#374151">{label}</text>')
        x += 30 + 8 * len(label)
    out.append(f'<circle cx="{x}" cy="{legend_y - 4}" r="4" fill="#ffffff" stroke="#6b7280" stroke-width="1.5"/>')
    out.append(f'<text x="{x + 12}" y="{legend_y}" font-size="13" fill="#374151">Drafting break, ignored</text>')
    x += 190
    out.append(f'<line x1="{x}" y1="{legend_y - 4}" x2="{x + 28}" y2="{legend_y - 4}" '
               'stroke="#9ca3af" stroke-width="1.5" stroke-dasharray="6 5"/>')
    out.append(f'<text x="{x + 36}" y="{legend_y}" font-size="13" fill="#374151">Jump</text>')

    tx, ty = 770, 110
    out.append(f'<text x="{tx}" y="{ty - 22}" font-size="14" font-weight="600" fill="#111827">Schedule</text>')
    out.append(f'<text x="{tx}" y="{ty}" font-size="13" fill="#6b7280">From</text>')
    out.append(f'<text x="{tx + 60}" y="{ty}" font-size="13" fill="#6b7280">To</text>')
    out.append(f'<text x="{tx + 190}" y="{ty}" font-size="13" fill="#6b7280" text-anchor="end">Length (m)</text>')
    out.append(f'<line x1="{tx}" y1="{ty + 8}" x2="{tx + 190}" y2="{ty + 8}" stroke="#d0d7de"/>')
    for i, (a, b, metres) in enumerate(walk.rows):
        y = ty + 30 + i * 24
        out.append(f'<text x="{tx}" y="{y}" font-size="14" fill="#111827">{a}</text>')
        out.append(f'<text x="{tx + 60}" y="{y}" font-size="14" fill="#111827">{b}</text>')
        out.append(f'<text x="{tx + 190}" y="{y}" font-size="14" fill="#111827" text-anchor="end">{metres}</text>')
    y = ty + 30 + len(walk.rows) * 24
    out.append(f'<line x1="{tx}" y1="{y - 14}" x2="{tx + 190}" y2="{y - 14}" stroke="#d0d7de"/>')
    out.append(f'<text x="{tx}" y="{y + 6}" font-size="14" font-weight="600" fill="#111827">Total</text>')
    out.append(f'<text x="{tx + 190}" y="{y + 6}" font-size="14" font-weight="600" fill="#111827" '
               f'text-anchor="end">{sum(r[2] for r in walk.rows)}</text>')
    out.append("</svg>")
    return "\n".join(out)


# -------------------------------------------------------------------- main

def run(pieces: list[list[Point]] = PIECES):
    graph = Graph(split_at_touches(pieces))
    nodes = graph.classify()
    edges = trace_edges(graph, nodes)
    walk = walk_route(graph, nodes, edges)
    bubbles = place_bubbles(graph, walk)
    return graph, nodes, edges, walk, bubbles


def main() -> None:
    graph, nodes, edges, walk, bubbles = run()
    ignored = len(graph.adj) - len(nodes)
    print(f"Vertices: {len(graph.adj)}  nodes: {len(nodes)}  drafting breaks ignored: {ignored}")
    print(f"Edges: {len(edges)}  jumps: {len(walk.jumps)}")
    print("From  To  Length (m)")
    for a, b, metres in walk.rows:
        print(f"{a:>4}  {b:>2}  {metres:>10}")
    print(f"Total {sum(r[2] for r in walk.rows):>15}")

    target = Path(__file__).resolve().parents[2] / "assets" / "route-numbering-demo.svg"
    target.parent.mkdir(exist_ok=True)
    target.write_text(render_svg(graph, nodes, walk, bubbles), encoding="utf-8")
    print(f"Wrote {target}")


if __name__ == "__main__":
    main()
