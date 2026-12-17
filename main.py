"""Night Shift Operator mission patch entry.

The grading sandbox is standard-library only, so the finished patch is
shipped as patch.png (drawn at build time by draw_patch.py) and this
entrypoint simply copies it to /output/entry.png.
"""
import os
import shutil


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "patch.png")
    # Fail loudly rather than write a broken artifact if the shipped
    # patch is missing or truncated (gate: whole PNG, <= 1 MiB).
    size = os.path.getsize(src)
    if not 0 < size <= 1_048_576:
        raise SystemExit(f"patch.png size {size} outside gate limits")
    with open(src, "rb") as fh:
        if fh.read(8) != b"\x89PNG\r\n\x1a\n":
            raise SystemExit("patch.png is not a PNG")
    os.makedirs("/output", exist_ok=True)
    shutil.copyfile(src, "/output/entry.png")


if __name__ == "__main__":
    main()
