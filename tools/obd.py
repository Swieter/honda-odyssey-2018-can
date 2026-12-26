#!/usr/bin/env python3
"""Read OBD questions and answers out of a candump log, or look up a trouble code. It never touches a CAN bus.

  python3 tools/obd.py data/obd/example_session.log              last answer to every question
  python3 tools/obd.py data/obd/example_session.log --only rpm   every matching value over time
  python3 tools/obd.py --code P0420                              what a trouble code means

The log is the format that `candump -L` writes. The VIN is never printed, but a raw log can contain it.
"""
import argparse
import csv
import re
import sys
from collections import defaultdict
from pathlib import Path

from decode import LINE, ROOT, open_log

OBD, OTHER = ROOT / "data" / "obd", ROOT / "data" / "third_party"
MODULES = {0x10: "engine", 0x1E: "transmission"}


def rows(path):
  """Rows of a CSV file, each a dict of strings."""
  with open(path, newline="", encoding="utf-8") as f:
    return list(csv.DictReader(f))


def number(data, first_bit, length, signed, scale, offset):
  """Value of `length` bits starting at `first_bit`, counted from the top bit of the first byte. None if too short."""
  if first_bit + length > 8 * len(data):
    return None
  value = int.from_bytes(data, "big") >> 8 * len(data) - first_bit - length & (1 << length) - 1
  if signed and value >> length - 1:
    value -= 1 << length
  return round(value * scale + offset, 6)


def load_values():
  """How to read each answer.

  {(module or None, first bytes of the answer): [(name, first_bit, length, signed, scale, offset, unit)]}
  """
  out = defaultdict(list)
  for r in rows(OBD / "live_values.csv"):
    out[None, bytes([0x41, int(r["pid"], 16)])].append(
      (r["name"], 8 * int(r["first_byte"]), 8 * int(r["bytes"]), r["signed"] == "1", float(r["scale"]), float(r["offset"]), r["unit"]))
  for r in rows(OTHER / "obdb" / "honda_odyssey_2018_requests.csv"):
    request = bytes.fromhex(r["request"])
    out[int(r["address"], 16), bytes([request[0] + 0x40]) + request[1:]].append(
      (r["name"], int(r["start_bit"]), int(r["length"]), r["signed"] == "1", float(r["scale"]), float(r["offset"]), r["unit"]))
  return out


def answers(lines):
  """Yield (time, module address, answer bytes), joining answers that take several frames."""
  parts = {}
  for line in lines:
    m = LINE.match(line)
    if not m or int(m[3], 16) >> 8 != 0x18DAF1:
      continue
    module, d = int(m[3], 16) & 0xFF, bytes.fromhex(m[4])
    if not d:
      continue
    # ISO 15765-2: the top half of byte 0 is the frame kind. 0 single, 1 first of several, 2 one of the rest.
    kind = d[0] >> 4
    if kind == 0:
      yield float(m[1]), module, d[1:1 + d[0]]
    elif kind == 1 and len(d) > 1:
      parts[module] = [float(m[1]), (d[0] & 0xF) << 8 | d[1], d[2:], 1]
    elif kind == 2 and module in parts:
      p = parts[module]
      if d[0] & 0xF != p[3] & 0xF:  # a frame is missing, so drop the answer
        del parts[module]
        continue
      p[2], p[3] = p[2] + d[1:], p[3] + 1
      if len(p[2]) >= p[1]:
        yield p[0], module, p[2][:p[1]]
        del parts[module]


def code_name(two_bytes):
  """Trouble code from its two bytes: 0x0420 is P0420, 0xC100 is U0100."""
  return "PCBU"[two_bytes[0] >> 6] + f"{two_bytes[0] >> 4 & 3}{two_bytes[0] & 0xF:X}{two_bytes[1]:02X}"


def explain(data, module, values):
  """[(name, value, unit)] for one answer."""
  service = data[0] if data else 0
  if service in (0x43, 0x47, 0x4A):
    kind = {0x43: "Stored", 0x47: "Pending", 0x4A: "Permanent"}[service] + " trouble codes"
    return [(kind, " ".join(code_name(data[i:i + 2]) for i in range(2, len(data) - 1, 2)) or "none", "")]
  if data[:2] == b"\x49\x02":
    return [("VIN", "(hidden)", "")]
  if data[:2] in (b"\x49\x04", b"\x49\x0a"):
    text = data[3:].replace(b"\0", b"").decode("ascii", "replace")
    return [("Software id" if data[1] == 4 else "Module name", text, "")]
  key = data[:3] if service == 0x62 else data[:2]
  fields = values.get((module, key)) or values.get((None, key)) or []
  out = [(f[0], number(data[len(key):], *f[1:6]), f[6]) for f in fields]
  return [x for x in out if x[1] is not None] or [(f"{service - 0x40:02X} {key[1:].hex().upper()}".strip(), data[len(key):].hex().upper(), "raw")]


def look_up(code):
  """[(meaning, source)] for a trouble code."""
  found = [(r["title"], "generic, from OBDex") for r in rows(OTHER / "obdex" / "generic_trouble_codes.csv") if r["code"] == code]
  return found + [(r["title"], "Honda, from dtc-database, not checked on this van")
                  for r in rows(OTHER / "dtc-database" / "honda_trouble_codes.csv") if r["code"] == code]


def main():
  ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
  ap.add_argument("log", type=Path, nargs="?")
  ap.add_argument("--only", help="print every value whose name contains this")
  ap.add_argument("--code", help="look up a trouble code, such as P0420")
  args = ap.parse_args()
  if args.code:
    code = args.code.upper()
    if not re.fullmatch(r"[PCBU][0-3][0-9A-F]{3}", code):
      sys.exit(f"{code} is not a trouble code")
    for meaning, source in look_up(code) or [("not in either list", "it may be a Honda code that is not public")]:
      print(f"{code}: {meaning} ({source})")
    return
  if not args.log:
    ap.error("give a log file or --code")
  values, last = load_values(), {}
  with open_log(args.log) as f:
    for t, module, data in answers(f):
      if data and data[0] == 0x7F:  # the module refused the question
        continue
      for name, value, unit in explain(data, module, values):
        who = MODULES.get(module, f"module {module:02X}")
        if args.only:
          if args.only.lower() in name.lower():
            print(f"{t:.3f} {who} {name} {value} {unit}".rstrip())
        else:
          last[who, name] = (value, unit)
  for (who, name), (value, unit) in last.items():
    print(f"{who:13} {name:48} {value} {unit}".rstrip())


if __name__ == "__main__":
  main()
