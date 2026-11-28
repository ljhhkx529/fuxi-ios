#!/usr/bin/env python3
"""Build the read-only SSCPACK1 sensor registry the kernel reads through SensorsPack.h.

Usage: make-sensor-pack.py ROOT OUTPUT

ROOT mirrors the device tree: ROOT/odm/etc/sensors/config/x.json becomes the
pack entry /odm/etc/sensors/config/x.json. The kernel's format is documented in
xnu/fuxi-sensors/SensorsPack.h: a header, a table of (offset, size, name offset,
flags) entries sorted by name, the NUL-terminated absolute names, then the file
contents. Offsets are absolute from the start of the file and the 32-bit sum
covers the table and the names.
"""
import struct
import sys
from pathlib import Path

MAGIC = b'SSCPACK1'
HEADER = 32
ENTRY = 24


def canonical(path: str) -> str:
    parts = [part for part in path.split('/') if part not in ('', '.')]
    return '/' + '/'.join(parts)


def build(root: Path) -> bytes:
    files = []
    for path in sorted(root.rglob('*')):
        if path.is_file():
            relative = path.relative_to(root).as_posix()
            files.append((canonical(relative), path.read_bytes()))
    files.sort(key=lambda item: item[0].encode())
    for (previous, _), (current, _) in zip(files, files[1:]):
        if previous == current:
            raise SystemExit(f'duplicate entry: {current}')
    names = b''.join(name.encode() + b'\0' for name, _ in files)
    data_start = HEADER + len(files) * ENTRY + len(names)
    table = bytearray()
    offset = data_start
    name_offset = 0
    for name, blob in files:
        table += struct.pack('<QQII', offset, len(blob), name_offset, 0)
        name_offset += len(name) + 1
        offset += len(blob)
    payload = bytes(table) + names
    total = data_start + sum(len(blob) for _, blob in files)
    checksum = sum(payload) & 0xFFFFFFFF
    header = MAGIC + struct.pack('<IIQII', len(files), len(names), total, checksum, 0)
    return header + payload + b''.join(blob for _, blob in files)


def main() -> None:
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    root, output = Path(sys.argv[1]), Path(sys.argv[2])
    if not root.is_dir():
        raise SystemExit(f'not a directory: {root}')
    data = build(root)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(data)
    print(f'{output}: {len(data)} bytes')


if __name__ == '__main__':
    main()