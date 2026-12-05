"""Tests for the route numbering demo. Run from this folder: python -m unittest"""
import unittest

from route_numbering import (
    BUBBLE_R,
    Graph,
    ceil_metres,
    dist,
    point_segment,
    run,
    split_at_touches,
)


class RouteNumberingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.graph, cls.nodes, cls.edges, cls.walk, cls.bubbles = run()

    def number_at(self, point):
        index = next(i for i, p in enumerate(self.graph.points) if dist(p, point) < 0.05)
        return self.walk.numbers.get(index)

    def test_drafting_breaks_are_not_nodes(self):
        # (70, 0) joins two collinear pieces. (100, 60) is a collinear mid-vertex.
        self.assertIsNone(self.number_at((70, 0)))
        self.assertIsNone(self.number_at((100, 60)))
        self.assertEqual(len(self.nodes), 10)

    def test_t_touch_splits_the_segment_into_a_junction(self):
        index = next(i for i, p in enumerate(self.graph.points) if dist(p, (100, 0)) < 0.05)
        self.assertEqual(self.nodes[index], "junction")

    def test_walk_starts_at_the_westernmost_end(self):
        self.assertEqual(self.number_at((0, 0)), 1)

    def test_walk_prefers_the_straightest_continuation(self):
        # At the first junction the walk carries on east before the side street.
        self.assertEqual(self.number_at((130, 0)), 3)
        self.assertEqual(self.number_at((100, 110)), 7)

    def test_schedule(self):
        self.assertEqual(
            self.walk.rows,
            [(1, 2, 100), (2, 3, 30), (3, 4, 48), (4, 5, 60),
             (4, 6, 45), (2, 7, 110), (7, 8, 40), (9, 10, 70)],
        )

    def test_every_edge_is_walked_exactly_once(self):
        self.assertEqual(len(self.walk.rows), len(self.edges))
        self.assertEqual(sorted(self.walk.numbers.values()), list(range(1, 11)))

    def test_bubbles_clear_the_route_and_each_other(self):
        pts = self.graph.points
        segments = [(pts[u], pts[v]) for u in self.graph.adj for v in self.graph.adj[u] if u < v]
        centres = list(self.bubbles.values())
        for c in centres:
            self.assertGreater(min(point_segment(c, a, b)[0] for a, b in segments), BUBBLE_R)
        for i, c in enumerate(centres):
            for other in centres[i + 1:]:
                self.assertGreater(dist(c, other), 2 * BUBBLE_R)

    def test_ceil_ignores_float_dust(self):
        self.assertEqual(ceil_metres(13.0000000001), 13)
        self.assertEqual(ceil_metres(13.01), 14)

    def test_split_only_where_a_piece_ends_on_a_segment(self):
        # The second piece ends on the first, so the first splits in two.
        # The third piece crosses the second without ending on it: no split.
        segments = split_at_touches([[(0, 0), (10, 0)], [(5, 0), (5, 5)], [(0, 3), (10, 3)]])
        self.assertEqual(len(segments), 4)
        self.assertEqual(len(Graph(segments).adj), 6)


if __name__ == "__main__":
    unittest.main()
