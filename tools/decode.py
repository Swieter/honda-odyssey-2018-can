#!/usr/bin/env python3
"""Decode a candump log with this map. Reads a file only; it never touches a CAN bus.

  python3 tools/decode.py drive.log                    last value of every signal
  python3 tools/decode.py drive.log --only YAW_RATE    every value of matching signals (old names from v1.0 work too)
  python3 tools/decode.py drive.log --status proven    leave out guesses and untested signals

The log is the format that `candump -L` writes:  (1700000000.123456) can0 17C#0000000000000005
Your VIN is in message 0x40C. This tool never prints it, but the log file itself contains it.
"""
import argparse
import csv
import gzip
import re
import sys
from collections import defaultdict
from pathlib import Path

from build import ROOT, signal_bits

LINE = re.compile(r"\(([\d.]+)\)\s+(\S+)\s+([0-9A-Fa-f]+)#([0-9A-Fa-f]*)")


def open_log(path):
  """Open a log for reading, plain or .gz."""
  return gzip.open(path, "rt") if path.suffix == ".gz" else path.open()


def honda_checksum(address, data):
  """Checksum nibble Honda puts in the low half of the last byte."""
  total = 0
  while address:
    total += address & 0xF
    address >>= 4
  for i, byte in enumerate(data):
    total += byte >> 4
    if i < len(data) - 1:
      total += byte & 0xF
  return (8 - total) & 0xF


def load_signals(path=ROOT / "data" / "signals.csv"):
  out = defaultdict(list)
  with open(path, newline="") as f:
    for s in csv.DictReader(f):
      s["bits"] = signal_bits(s) if s["byte_order"] == "big" else signal_bits(s)[::-1]
      out[int(s["id"], 16)].append(s)
  return out


def decode(signal, data):
  value = 0
  for byte, bit in signal["bits"]:
    value = value << 1 | data[byte] >> bit & 1
  if signal["signed"] == "1" and value >> len(signal["bits"]) - 1:
    value -= 1 << len(signal["bits"])
  if (signal["scale"], signal["offset"]) == ("1", "0"):
    return value
  return round(value * float(signal["scale"]) + float(signal["offset"]), 6)


def main():
  ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
  ap.add_argument("log", type=Path)
  ap.add_argument("--only", help="print every value of signals whose name contains this")
  ap.add_argument("--status", choices=["proven", "guess", "untested"], help="only signals with this status")
  ap.add_argument("--interface", help="only frames from this interface, such as can0")
  args = ap.parse_args()

  no_checksum = {int(m["id"], 16) for m in csv.DictReader(open(ROOT / "data" / "messages.csv")) if m["checksum"] == "no"}
  signals, last, bad, frames = load_signals(), {}, 0, 0
  for line in open_log(args.log):
    m = LINE.match(line)
    if not m or (args.interface and m[2] != args.interface):
      continue
    address, data = int(m[3], 16), bytes.fromhex(m[4])
    if address not in signals:
      continue
    frames += 1
    if address not in no_checksum and (not data or honda_checksum(address, data) != data[-1] & 0xF):
      bad += 1
      continue
    for s in signals[address]:
      if (args.status and s["status"] != args.status) or max(b for b, _ in s["bits"]) >= len(data):
        continue
      if s["page"] and int(s["page"], 16) != data[0]:
        continue
      value = decode(s, data)
      if args.only:
        if args.only.upper() in s["signal"] or args.only.upper() in s["old_name"]:
          print(f'{m[1]} {s["id"]} {s["signal"]} {value} {s["unit"]}'.rstrip())
      else:
        last[(address, s["signal"])] = (s, value)
  for (_, _), (s, value) in sorted(last.items()):
    print(f'{s["id"]} {s["signal"]:32} {value!s:>12} {s["unit"]:6} {s["status"]}')
  print(f"{frames} known frames, {bad} skipped for a bad checksum", file=sys.stderr)


if __name__ == "__main__":
  main()
