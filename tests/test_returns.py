"""Land that goes back to a holder it had left (tools/check/returns.py)."""
import json
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools' / 'check'))
import returns  # noqa: E402

BOX = {'type': 'Polygon', 'coordinates': [[[0, 0], [0, 4], [5, 4], [5, 0], [0, 0]]]}


def held(**who):
    return {n: set(c) for n, c in who.items()}


class Returns(unittest.TestCase):
    def test_a_box_holds_its_cells_and_a_hole_does_not(self):
        self.assertEqual(len(returns.cells(BOX)), 20)
        hole = {'type': 'Polygon', 'coordinates': BOX['coordinates'] + [[[1, 1], [3, 1], [3, 3], [1, 3], [1, 1]]]}
        self.assertEqual(len(returns.cells(hole)), 16)
        self.assertEqual(returns.cells(None), set())

    def test_land_that_goes_back_is_found_once_with_who_held_it(self):
        maps = [(1890, held(A=range(9))), (1900, held(B=range(9))), (1910, held(A=range(9))), (1920, held(A=range(9)))]
        self.assertEqual(returns.returns(maps), [('A', 1890, 1910, ['B'], 9)])

    def test_staying_leaving_and_small_changes_are_not_returns(self):
        stay = [(y, held(A=range(9))) for y in (1, 2, 3)]
        leave = [(1, held(A=range(9))), (2, held(B=range(9))), (3, held(C=range(9)))]
        small = [(1, held(A=range(4))), (2, held(B=range(4))), (3, held(A=range(4)))]
        for maps in (stay, leave, small):
            self.assertEqual(returns.returns(maps), [])

    def test_names_are_compared_as_a_reader_sees_them(self):
        display = {'M?ori': [{'from': -9, 'to': 9999, 'name': 'Māori'}]}
        self.assertEqual(returns.shown('M?ori', 1871, display), 'Māori')
        self.assertEqual(returns.shown('Spain', 1871, display), 'Spain')

    def test_africa_does_not_go_back_to_1880(self):
        known = json.loads(returns.BASELINE.read_text(encoding='utf-8'))['returns']
        found = returns.returns(returns.load())
        self.assertEqual([r for r in found if returns.key(r) not in known], [])
        self.assertFalse([r for r in found if r[0] in ('Sultanate of Utetera', 'Mbailundu', 'Yeke')])


if __name__ == '__main__':
    unittest.main()
