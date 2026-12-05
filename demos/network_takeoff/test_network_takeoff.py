"""Tests for the take-off demo. Run from this folder: python -m unittest"""
import math
import unittest

from network_takeoff import (
    DESIGN,
    DRAWING,
    UNTYPED,
    Piece,
    cluster_ends,
    in_window,
    line,
    segment_length,
    take_off,
)


class GeometryTests(unittest.TestCase):
    def test_straight_segment_is_its_chord(self):
        self.assertAlmostEqual(segment_length((0, 0), (3, 4), 0.0), 5.0)

    def test_semicircle_bulge(self):
        # Bulge 1 is a half circle: the arc is pi/2 times the chord.
        self.assertAlmostEqual(segment_length((0, 0), (10, 0), 1.0), math.pi * 5.0)

    def test_quarter_arc_bulge_sign_does_not_change_length(self):
        bulge = math.tan(math.radians(90) / 4)
        expected = math.pi * 40.0 / 2.0
        self.assertAlmostEqual(segment_length((300, 100), (340, 60), bulge), expected)
        self.assertAlmostEqual(segment_length((300, 100), (340, 60), -bulge), expected)

    def test_window_rejects_the_shifted_copy(self):
        self.assertTrue(in_window(DESIGN[0]))
        self.assertFalse(in_window(DESIGN[0].shifted(1000.0)))

    def test_ends_within_tolerance_share_a_node(self):
        a = line((0, 0), (10, 0))
        b = line((10.03, 0.0), (20, 0))
        c = line((10.5, 0.0), (10.5, 9))
        nodes = cluster_ends([a, b, c])
        self.assertEqual(nodes[0][1], nodes[1][0])
        self.assertNotEqual(nodes[0][1], nodes[2][0])


class TakeoffTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = take_off()

    def test_duplicate_copy_is_ignored(self):
        self.assertEqual(len(DRAWING), 16)
        self.assertEqual(len(self.result.pieces), 8)
        self.assertEqual(self.result.ignored, 8)

    def test_runs_break_at_equipment_and_junctions(self):
        self.assertEqual(len(self.result.runs), 7)
        ends = {frozenset(r.ends) for r in self.result.runs}
        self.assertIn(frozenset(("TX1", "PB1")), ends)
        self.assertIn(frozenset(("PB1", "junction")), ends)
        self.assertIn(frozenset(("junction", "open end")), ends)

    def test_unlabelled_piece_inherits_from_its_run(self):
        run = next(r for r in self.result.runs if set(r.ends) == {"TX1", "PB1"})
        self.assertEqual(len(run.pieces), 2)
        self.assertEqual(run.size, "100 mm")
        self.assertAlmostEqual(run.length, 120.0)
        self.assertAlmostEqual(run.extension, 6.0)

    def test_unlabelled_run_is_flagged_not_guessed(self):
        run = next(r for r in self.result.runs if "open end" in r.ends)
        self.assertEqual(run.size, UNTYPED)
        self.assertAlmostEqual(self.result.totals[UNTYPED], 70.0)

    def test_arc_run_length(self):
        run = next(r for r in self.result.runs if set(r.ends) == {"PB3", "TX2"})
        self.assertAlmostEqual(run.length, 57.0 + math.pi * 20.0 + 17.0 + 6.0)

    def test_totals_by_size(self):
        self.assertAlmostEqual(self.result.totals["100 mm"], 240.0)
        self.assertAlmostEqual(self.result.totals["64 mm"], 140.0 + 120.0 + 80.0 + math.pi * 20.0)

    def test_conflicting_labels_are_flagged(self):
        pieces = [line((0, 0), (10, 0), label="64 mm"), line((10, 0), (20, 0), label="100 mm")]
        result = take_off(pieces, {})
        self.assertEqual(len(result.runs), 1)
        self.assertEqual(result.runs[0].size, UNTYPED)

    def test_piece_dataclass_length_sums_segments(self):
        piece = Piece([(0, 0, 0.0), (10, 0, 1.0), (20, 0, 0.0)])
        self.assertAlmostEqual(piece.length, 10.0 + math.pi * 5.0)


if __name__ == "__main__":
    unittest.main()
