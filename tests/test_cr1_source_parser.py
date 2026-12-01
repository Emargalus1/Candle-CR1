"""Source-derived parser regression checks; no Candle executable is built or run."""
import re
import unittest
from pathlib import Path

SOURCE = (Path(__file__).resolve().parents[1] / "src/candle/frmmain.cpp").read_text(encoding="utf-8-sig")
def pattern(name):
    match = re.search(r'static QRegExp ' + name + r'\("((?:\\.|[^"\\])*)"\);', SOURCE)
    if not match:
        raise AssertionError("Missing source expression: " + name)
    return re.compile(match.group(1).replace("\\\\", "\\"))

class ParserTests(unittest.TestCase):
    def test_cr1_machine(self):
        m = pattern("mpx").search("<Idle|M:-86.000,-0.500,-0.500|B:14,127|L:0|0000>")
        self.assertEqual(tuple(map(float, m.groups()[:3])), (-86, -.5, -.5))

    def test_standard_machine(self):
        m = pattern("mpx").search("<Idle|MPos:10,20,30|WCO:1,2,3>")
        self.assertEqual(tuple(map(float, m.groups()[:3])), (10,20,30))

    def test_cr1_offset(self):
        report = "<Idle|M:10,20,30|W:1,2,3|0000>"
        self.assertIsNotNone(pattern("crMachine").search(report))
        m = pattern("mpx").search(report)
        w = pattern("crOffset").search(report)
        self.assertEqual(tuple(float(a)-float(b) for a,b in zip(m.groups()[:3],w.groups())), (9,18,27))

    def test_work_only_not_machine(self):
        self.assertIsNone(pattern("crMachine").search("<Idle|W:1,2,3|0000>"))

    def test_missing_offset(self):
        self.assertIsNone(pattern("crOffset").search("<Idle|M:1,2,3|0000>"))

    def test_standard_offset(self):
        self.assertEqual(pattern("wpx").search("<Idle|MPos:10,20,30|WCO:1,2,3>").groups()[:3], ("1","2","3"))

    def test_pin_states(self):
        for raw, expected in [("0000",""),("PX00","PX"),("00YZ","YZ"),("PXYZ","PXYZ")]:
            m = pattern("crPins").search("<Idle|M:1,2,3|"+raw+">")
            self.assertEqual(m.group(1).replace("0",""),expected)

    def test_standard_pins(self):
        self.assertEqual(pattern("pn").search("<Idle|MPos:1,2,3|Pn:XY>").group(1),"XY")

    def test_invalid_pin_field(self):
        self.assertIsNone(pattern("crPins").search("<Idle|M:1,2,3|XXXX>"))

    def test_alarm(self):
        self.assertEqual(pattern("stx").search("<Alarm|M:1,2,3|0X00>").group(1),"Alarm")

    def test_malformed_numeric_should_be_rejected(self):
        self.assertIsNone(pattern("mpx").search("<Idle|M:bad,2,3|0000>"))

    def test_incomplete_and_invalid_machine(self):
        for raw in ["1,,3", "1,2", "1,2,3junk", "1,2,3,4,5", "NaN,2,3", "1,2,3,"]:
            with self.subTest(raw=raw):
                self.assertIsNone(pattern("mpx").search("<Idle|M:"+raw+"|0000>"))

    def test_invalid_offsets(self):
        for raw in ["1,,3", "1,2", "1,2,3bad", "NaN,2,3"]:
            with self.subTest(raw=raw):
                self.assertIsNone(pattern("crOffset").search("<Idle|M:1,2,3|W:"+raw+">"))
                self.assertIsNone(pattern("wpx").search("<Idle|MPos:1,2,3|WCO:"+raw+">"))

    def test_standard_four_axis(self):
        report = "<Idle|MPos:1,2,3,4|WCO:0,0,0,1>"
        self.assertEqual(tuple(map(float,pattern("mpx").search(report).groups())), (1,2,3,4))
        self.assertEqual(tuple(map(float,pattern("wpx").search(report).groups())), (0,0,0,1))

    def test_signed_decimal(self):
        report = "<Idle|M:+1.25,-.5,0.000>"
        self.assertEqual(tuple(map(float,pattern("mpx").search(report).groups()[:3])), (1.25,-.5,0))

if __name__ == "__main__":
    unittest.main(verbosity=2)
