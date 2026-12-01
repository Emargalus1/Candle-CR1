"""Exercise source-derived expressions in Qt5's actual QRegExp engine."""
import re
import unittest
from pathlib import Path
from PyQt5.QtCore import QRegExp

SOURCE = (Path(__file__).resolve().parents[1] / "src/candle/frmmain.cpp").read_text(encoding="utf-8-sig")

def expression(name):
    m = re.search(r'static QRegExp ' + name + r'\("((?:\\.|[^"\\])*)"\);', SOURCE)
    if not m:
        raise AssertionError("Missing source expression: " + name)
    rx = QRegExp(m.group(1).replace("\\\\", "\\"))
    if not rx.isValid():
        raise AssertionError(name + ": " + rx.errorString())
    return rx

class QtParserTests(unittest.TestCase):
    def test_machine_coordinates(self):
        for field in ["M", "MPos"]:
            rx = expression("mpx")
            self.assertGreaterEqual(rx.indexIn("<Idle|" + field + ":-86.000,-0.500,-0.500|0000>"),0)
            self.assertEqual([float(rx.cap(i)) for i in (1,2,3)],[-86,-.5,-.5])

    def test_malformed_coordinates(self):
        for raw in ["bad,2,3","1,,3","1,2","1,2,3junk","1,2,3,4,5","NaN,2,3"]:
            self.assertEqual(expression("mpx").indexIn("<Idle|M:"+raw+"|0000>"),-1,raw)

    def test_offset_calculation(self):
        for mfield,wfield,rxname in [("M","W","crOffset"),("MPos","WCO","wpx")]:
            report = "<Idle|"+mfield+":10,20,30|"+wfield+":1,2,3|0000>"
            m,w = expression("mpx"),expression(rxname)
            self.assertGreaterEqual(m.indexIn(report),0)
            self.assertGreaterEqual(w.indexIn(report),0)
            self.assertEqual([float(m.cap(i))-float(w.cap(i)) for i in (1,2,3)],[9,18,27])

    def test_pin_field(self):
        rx = expression("crPins")
        self.assertGreaterEqual(rx.indexIn("<Alarm|M:1,2,3|PX00>"),0)
        self.assertEqual(rx.cap(1),"PX00")
        self.assertEqual(rx.indexIn("<Idle|M:1,2,3|XXXX>"),-1)

    def test_alarm(self):
        rx = expression("stx")
        self.assertGreaterEqual(rx.indexIn("<Alarm|M:1,2,3|0X00>"),0)
        self.assertEqual(rx.cap(1),"Alarm")

    def test_four_axis(self):
        rx = expression("mpx")
        self.assertGreaterEqual(rx.indexIn("<Idle|MPos:1,2,3,4>"),0)
        self.assertEqual(rx.cap(4),"4")

if __name__ == "__main__":
    unittest.main(verbosity=2)
