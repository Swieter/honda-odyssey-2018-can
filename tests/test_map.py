"""Run with:  python3 -m unittest discover tests"""
import sys
import unittest
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import build  # noqa: E402
import decode  # noqa: E402
import obd  # noqa: E402


class TestMap(unittest.TestCase):
  def setUp(self):
    self.messages = {m["id"]: m for m in build.load("messages.csv")}
    self.signals = defaultdict(list)
    for s in build.load("signals.csv"):
      self.signals[s["id"]].append(s)

  def test_generated_files_match_the_csv_files(self):
    messages, values = list(self.messages.values()), build.load("values.csv")
    for path, text in (("dbc/honda_odyssey_2018_powertrain.dbc", build.build_powertrain(messages, self.signals, values)),
                       ("dbc/honda_odyssey_2018_powertrain_old_names.dbc", build.build_powertrain(messages, self.signals, values, old_names=True)),
                       ("dbc/honda_odyssey_2018_radar.dbc", build.build_radar()),
                       ("docs/messages.md", build.build_messages_md(messages, self.signals)),
                       ("docs/obd.md", build.build_obd_md()),
                       ("docs/honda-names.md", build.build_honda_names_md(self.signals))):
      self.assertEqual((ROOT / path).read_text(), text, f"{path} is out of date: run python3 tools/build.py")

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

  def test_every_signal_has_a_status_and_evidence(self):
    for ident, signals in self.signals.items():
      for s in signals:
        self.assertIn(s["status"], ("proven", "guess", "untested"))
        self.assertTrue(s["evidence"], f'{ident} {s["signal"]}')

  def test_names(self):
    honda = {(n["id"], n["signal"]) for n in build.load("honda_names.csv")}
    for ident, signals in self.signals.items():
      names = [s["signal"] for s in signals if s["bus"] == "0"]
      self.assertEqual(len(names), len(set(names)), f"{ident} uses a name twice")
      for s in signals:
        self.assertRegex(s["signal"], r"^[A-Z][A-Z0-9_]{0,31}$")
        self.assertIn(s["name_source"], build.NAMED_BY)
        self.assertEqual(bool(s["old_name"]), s["name_source"] == "Honda", f'{ident} {s["signal"]}')
        if s["name_source"] == "Honda":
          self.assertEqual(s["status"], "proven")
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
