#!/usr/bin/env python3
"""Write a ref section that pokes one program image's bytes over another's.

Usage: overlay_ref.py BASE VARIANT ORG SECTION OUTPUT

BASE and VARIANT are program images of one size, both based at ORG. OUTPUT is a
ref file holding the section [SECTION], whose one #POKES macro writes every byte
where VARIANT differs from BASE. A page that sets BASE as the snapshot renders
the variant's graphics with the macros it renders the base's with:

    #PUSHS #INCLUDE(SECTION) ... #POPS
"""

import sys


def runs(base, variant):
    """Yield (offset, byte, length) for each run of one differing byte value."""
    offset = 0
    while offset < len(base):
        if base[offset] == variant[offset]:
            offset += 1
            continue
        start, value = offset, variant[offset]
        while (offset < len(base) and base[offset] != variant[offset]
               and variant[offset] == value):
            offset += 1
        yield start, value, offset - start


def main():
    if len(sys.argv) != 6:
        raise SystemExit("usage: overlay_ref.py BASE VARIANT ORG SECTION OUTPUT")
    base_path, variant_path, org, section, output = sys.argv[1:]
    base = open(base_path, "rb").read()
    variant = open(variant_path, "rb").read()
    if len(base) != len(variant):
        raise SystemExit(f"{base_path} and {variant_path} differ in size")
    org = int(org, 0)

    specs = []
    for offset, value, length in runs(base, variant):
        spec = f"${org + offset:04X},{value}"
        specs.append(spec if length == 1 else f"{spec},{length}")
    with open(output, "w") as f:
        f.write(f"[{section}]\n")
        if specs:
            f.write("#POKES" + ";".join(specs) + "\n")


if __name__ == "__main__":
    main()
