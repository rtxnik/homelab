import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from rack10 import elevation, holes, inventory


class RackTest(unittest.TestCase):
    def layout(self, *items):
        with TemporaryDirectory() as temp:
            path = Path(temp) / "inventory.toml"
            path.write_text("planned=[]\ndemo=[]\ncurrent=[" + ",".join(items) + "]")
            return inventory(path)["current"]

    def test_universal_pattern(self):
        self.assertEqual(len(list(holes())), 36)
        self.assertEqual(list(holes())[:3], [22.35, 38.225, 54.1])
        self.assertAlmostEqual(elevation(13) - elevation(1), 533.4)

    def test_half_units(self):
        last = '{name="Port",kind="patch",height=0.5,u=12.5}'
        below = '{name="Shelf",kind="shelf",height=0.5,u=12}'
        self.assertEqual(len(self.layout(below, last)), 2)
        for bad in [last, last.replace("12.5", "13"), last.replace("12.5", "1.2")]:
            with self.assertRaises(ValueError):
                self.layout(last, bad)

    def test_envelope(self):
        case = '{name="NAS",kind="case",height=3,u=1,width=212,depth=260}'
        self.assertAlmostEqual(self.layout(case)[0]["mm"], 133.35)
        for bad in [case.replace("212", "213"), case.replace("260", "261")]:
            with self.assertRaises(ValueError):
                self.layout(bad)

    def test_server_requires_bearing_surface(self):
        from rack10 import placement
        item = '{name="NAS",kind="case",model="x10sdv",height=3,u=2,width=208,depth=240}'
        shelf = '{name="Plate",kind="shelf",support=true,height=1,u=1}'
        with self.assertRaises(ValueError):
            self.layout(item)
        current = self.layout(shelf,item)
        self.assertEqual(placement({"current":current,"planned":[]})[0], "current")
