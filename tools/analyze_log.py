#!/usr/bin/env python3
"""Summarize reproducible RPCS3 guest VM faults; never publish raw logs."""
import argparse
import pathlib
import re

FAULT = re.compile(r"\{PPU\[([^]]+)\] Thread \(([^)]+)\) \[([^]]+)\]\} VM: Access violation (reading|writing) location (0x[0-9a-fA-F]+)")
VERSION = re.compile(r"SYS: Version: APP_VER=(\S+) VERSION=(\S+)")
ELF = re.compile(r"SYS: Elf path: (\S+)")


def summarize(text: str) -> list[str]:
    lines: list[str] = []
    match = VERSION.search(text)
    if match:
        lines.append(f"version: {' '.join(match.groups())}")
    match = ELF.search(text)
    if match:
        path = match.group(1)
        source = "disc" if path.startswith("/dev_bdvd/") else "installed_game" if path.startswith("/dev_hdd0/") else "other"
        lines.append(f"elf_source: {source}")
    faults = list(FAULT.finditer(text))
    lines.append(f"guest_vm_faults: {len(faults)}")
    for match in faults:
        thread_id, thread_name, guest_pc, access, address = match.groups()
        # Never echo arbitrary guest thread names from an unreviewed private log.
        role = "main_thread" if thread_name == "main_thread" else "other"
        lines.append(f"PPU {thread_id} ({role}) PC={guest_pc} {access} {address}")
    return lines


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", type=pathlib.Path, help="private local RPCS3.log (never upload it automatically)")
    args = parser.parse_args()
    print("\n".join(summarize(args.log.read_text(encoding="utf-8", errors="replace"))))


if __name__ == "__main__":
    main()
