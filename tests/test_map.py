"""Run with:  python3 -m unittest discover tests"""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import build  # noqa: E402
import decode  # noqa: E402
import obd  # noqa: E402


class TestMap(unittest.TestCase):
  def setUp(self):
    self.messages = {m["id"]: m for m in build.load("messages.csv")}
    self.signals = build.group(build.load("signals.csv"), "id")

  def test_generated_files_match_the_csv_files(self):
    for path, text in build.generated().items():
      self.assertEqual((ROOT / path).read_text(encoding="utf-8"), text, f"{path} is out of date: run python3 tools/build.py")

  def test_signals_fit_and_do_not_overlap(self):
    for ident, signals in self.signals.items():
      m, used = self.messages[ident], {}
      last = int(m["bytes"]) - 1
      reserved = {(last, b) for b in (range(6) if m["counter"] == "yes" else range(4) if m["checksum"] == "yes" else ())}
      for s in signals:
        for bit in build.signal_bits(s):
          taken = used.get((s["page"], bit)) or used.get(("", bit))
          self.assertLess(bit[0], int(m["bytes"]), f'{ident} {s["signal"]}')
          self.assertNotIn(bit, reserved, f'{ident} {s["signal"]} overlaps the counter or checksum')
          self.assertIsNone(taken, f'{ident} {s["signal"]} overlaps {taken}')
          used[s["page"], bit] = s["signal"]

  def test_every_message_and_signal_is_described(self):
    for m in self.messages.values():
      self.assertTrue(m["description"], m["id"])
      best = min((s["status"] for s in self.signals[m["id"]]), key=["proven", "guess", "untested"].index, default="unknown")
      self.assertEqual(m["best_status"], best, m["id"])
    for ident, signals in self.signals.items():
      for s in signals:
        self.assertIn(s["status"], ("proven", "guess", "untested"))
        self.assertTrue(s["description"] and s["evidence"], f'{ident} {s["signal"]}')

  def test_radar_bus(self):
    messages, layouts = build.load("radar_messages.csv"), build.group(build.load("radar_signals.csv"), "layout")
    self.assertEqual(len({m["id"] for m in messages}), len(messages))
    self.assertEqual({m["layout"] for m in messages} - {""}, set(layouts))
    for m in messages:
      signals, used = layouts[m["layout"]], set()
      best = min((s["status"] for s in signals), key=["proven", "guess", "untested"].index, default="unknown")
      self.assertTrue(m["description"], m["id"])
      self.assertEqual(m["best_status"], best, m["id"])
      for s in signals:
        bits = set(build.signal_bits(s))
        self.assertTrue(s["description"] and s["evidence"], f'{m["id"]} {s["signal"]}')
        self.assertIn(s["name_source"], build.NAMED_BY)
        self.assertLess(max(b for b, _ in bits), 7, f'{m["id"]} {s["signal"]} reaches the counter and checksum byte')
        self.assertFalse(bits & used, f'{m["id"]} {s["signal"]} overlaps another signal')
        used |= bits

  def test_values(self):
    by_name = {(i, s["signal"]): s for i, signals in self.signals.items() for s in signals}
    values = build.group(build.load("values.csv"), "id", "signal")
    for key, rows in values.items():
      codes = [int(v["value"]) for v in rows]
      self.assertEqual(len(codes), len(set(codes)), f"{key} lists a value twice")
      self.assertLess(max(codes), 2 ** int(by_name[key]["length"]), f"{key} lists a value that does not fit")
    for key, s in by_name.items():
      if s["length"] == "1" and not s["description"].startswith("Meaning not known"):
        self.assertEqual(len(values[key]), 2, f"{key} needs a meaning for 0 and 1")

  def test_names(self):
    honda = {(n["id"], n["signal"]) for n in build.load("honda_names.csv")}
    for ident, signals in self.signals.items():
      names = [s["signal"] for s in signals]
      self.assertEqual(len(names), len(set(names)), f"{ident} uses a name twice")
      for s in signals:
        self.assertRegex(s["signal"], r"^[A-Z][A-Z0-9_]{0,31}$")
        self.assertIn(s["name_source"], build.NAMED_BY)
        if s["name_source"] == "Honda":
          self.assertEqual(s["status"], "proven", f'{ident} {s["signal"]}')
          self.assertIn((ident, s["signal"]), honda)

  def test_decoder(self):
    by_name = {(i, s["signal"]): s for i, signals in decode.load_signals().items() for s in signals}
    d = bytes.fromhex("800000000000000C")
    self.assertAlmostEqual(decode.decode(by_name[0x94, "YAW_RATE_SENSOR"], d), 512 * 0.2437 - 124.6, places=4)
    self.assertEqual(decode.decode(by_name[0x17C, "ENGINE_SPEED"], bytes.fromhex("000002CC00000000")), 716)
    self.assertEqual(decode.decode(by_name[0x13C, "ENGINE_TORQUE"], bytes.fromhex("FFFF000000000000")), -1)
    self.assertEqual(decode.decode(by_name[0x440, "CHARGE_IN"], bytes.fromhex("3200000004000000")), 1)
    self.assertEqual(decode.decode(by_name[0x367, "BATTERY_VOLTAGE_BATTERY_SENSOR"], bytes.fromhex("000000D430000000")), 12.5)

  def test_checksum(self):
    self.assertEqual(decode.honda_checksum(0x17C, bytes(8)), (8 - (1 + 7 + 0xC)) & 0xF)

  def test_example_session(self):
    values, seen = obd.load_values(), {}
    with open(obd.OBD / "example_session.log") as f:
      for _, module, data in obd.answers(f):
        self.assertNotEqual(data[:2], b"\x49\x02", "the example session must not contain a VIN")
        for name, value, _ in obd.explain(data, module, values):
          seen.setdefault((module, name), value)
    self.assertEqual(seen[0x10, "Fuel level"], 43.529412)
    self.assertEqual(seen[0x1E, "Coolant temperature"], 74)
    self.assertEqual(seen[0x1E, "Module name"], "TCM-TransmisCtrl")

  def test_example_broadcast(self):
    ids, bad = set(), 0
    with decode.open_log(build.ROOT / "data" / "example_broadcast.log.gz") as f:
      for line in f:
        m = decode.LINE.match(line)
        address, data = int(m[3], 16), bytes.fromhex(m[4])
        ids.add(address)
        if m[2] == "can0" and address == 0x255:
          bad += sum(data) % 256 != 0
        elif m[2] == "can0":
          bad += decode.honda_checksum(address, data) != data[-1] & 0xF
    self.assertEqual(bad, 0)
    self.assertFalse(ids & {0x40C, 0x516, 0x428}, "the example must not contain the VIN or odometer")

  def test_trouble_codes(self):
    self.assertEqual(obd.code_name(b"\x04\x20"), "P0420")
    self.assertEqual(obd.code_name(b"\xc1\x00"), "U0100")
    self.assertTrue(obd.look_up("P0420")[0][0].startswith("Catalyst"))


if __name__ == "__main__":
  unittest.main()
