#!/usr/bin/env python3
"""One Egg, One Legendary Breakfast — make.fun entry.

The contest asks for a photograph of one legendary breakfast made from
a single egg and whatever is already in the kitchen. The house judge
compares pictures two at a time on how much the plate makes a viewer
want to eat it, how resourcefully one egg is stretched by plain kitchen
ingredients, how strong and memorable the idea is, and how well the
food is plated, lit and shot.

The entry itself is the picture in `entry.png` next to this file: one
perfect fried egg with golden lacy crispy edges and a jammy yolk, on
thick toasted sourdough, drizzled with chili oil and scattered with
flaky salt, spring onions and fresh herbs, on a small rustic ceramic
plate with a chipped mug of black coffee beside it, shot overhead in
soft morning window light. One egg, stretched by bread, oil and herbs
already in the kitchen.

This program's whole job is to deliver those exact bytes to the grader:
it checks the image is present, really a PNG, and inside the gate's
caps (at most 1 MiB, at most 1024 by 1024 pixels), then copies it to
`entry.png` inside the output directory.

The output directory is /output in the grader's container; when running
locally, MAKEFUN_OUTPUT_DIR points somewhere else instead:

    mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py

Python 3 standard library only, no network. Running it twice writes
the same bytes both times, because it only ever copies the one fixed
file.
"""

import os

# Every PNG file starts with these eight bytes; checking them catches a
# truncated or wrong file before we hand anything to the judge.
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"

# The gate's caps, checked here so a bad image fails loudly at build
# time rather than quietly at grading time. A PNG's IHDR chunk always
# puts the width and height at byte offsets 16 and 20.
MAX_BYTES = 1_048_576
MAX_SIDE = 1024


def write_entry() -> None:
    """Copy entry.png to the output dir, enforcing the contest gate."""
    repo_dir = os.path.dirname(os.path.abspath(__file__))
    source_path = os.path.join(repo_dir, "entry.png")
    assert os.path.exists(source_path), f"entry image not found at {source_path}"
    with open(source_path, "rb") as f:
        image = f.read()
    assert image[:8] == PNG_MAGIC, f"{source_path} is not a PNG file"
    assert len(image) <= MAX_BYTES, (
        f"{source_path} is {len(image)} bytes, over the 1 MiB cap"
    )
    width = int.from_bytes(image[16:20], "big")
    height = int.from_bytes(image[20:24], "big")
    assert width <= MAX_SIDE and height <= MAX_SIDE, (
        f"{source_path} is {width}x{height}, over the {MAX_SIDE}x{MAX_SIDE} cap"
    )
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.png")
    with open(out_path, "wb") as f:
        f.write(image)
    # make.fun collects outputs as another user: leave the file readable.
    os.chmod(out_path, 0o644)
    # Read back and confirm the written bytes are exactly the source.
    with open(out_path, "rb") as f:
        assert f.read() == image


if __name__ == "__main__":
    write_entry()
