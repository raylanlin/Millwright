"""Regression tests for overlapping edge selection buckets (no COM required)."""
import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

from sw_agent import edge_select


class TestSelectAll(unittest.TestCase):
    def test_overlapping_buckets_select_each_edge_once(self):
        top = SimpleNamespace(accept=True)
        bottom = SimpleNamespace(accept=True)
        vertical = SimpleNamespace(accept=True)
        ctx = Mock()
        buckets = {
            "vertical": [vertical],
            "horizontal": [top, bottom],
            "circular": [],
            "top": [top],
            "bottom": [bottom],
        }
        edges = [edge for group in buckets.values() for edge in group]

        with patch.object(edge_select, "_select", return_value=True) as select:
            result = edge_select._select_all(ctx, edges)

        self.assertEqual((result.found, result.selected), (3, 3))
        self.assertEqual(
            [id(call.args[0]) for call in select.call_args_list],
            [id(vertical), id(top), id(bottom)],
        )
        ctx.clear_selection.assert_called_once()

    def test_failed_duplicate_is_counted_once(self):
        first, second = object(), object()
        with patch.object(edge_select, "_select", side_effect=[True, False]) as select:
            result = edge_select._select_all(Mock(), [first, second, second])
        self.assertEqual((result.found, result.selected), (2, 1))
        self.assertEqual(select.call_count, 2)

    def test_empty_selection(self):
        ctx = Mock()
        with patch.object(edge_select, "_select") as select:
            result = edge_select._select_all(ctx, [])
        self.assertEqual((result.found, result.selected), (0, 0))
        select.assert_not_called()
        ctx.clear_selection.assert_not_called()


if __name__ == "__main__":
    unittest.main()
