"""Observe open descriptors across replacement and in-place truncation on Unix."""
import os
from pathlib import Path
from tempfile import TemporaryDirectory


OLD = b"version=1\nlimit=10\n"
NEW = b"version=2\nlimit=20\n"


def same_file(first, second):
    return (first.st_dev, first.st_ino) == (second.st_dev, second.st_ino)


def observe(directory, replace):
    path = directory / "rules.txt"
    path.write_bytes(OLD)

    print("Replace by rename" if replace else "Truncate in place")
    with path.open("rb", buffering=0) as reader:
        print("  First line from held descriptor:", reader.readline().decode().strip())
        if replace:
            staged = directory / "rules.new"
            staged.write_bytes(NEW)
            os.replace(staged, path)
        else:
            with path.open("wb") as writer:
                during = reader.readline()
                print("  After truncate, before write:", repr(during))
                writer.write(NEW)

        held = os.fstat(reader.fileno())
        remaining = reader.read()
        print("  Rest from held descriptor:", remaining.decode().strip())
        print("  Fresh open:", ", ".join(path.read_text(encoding="ascii").splitlines()))
        print("  Held descriptor and path name the same file:", same_file(held, path.stat()))
        print("  Hard links to the held file:", held.st_nlink)


if __name__ == "__main__":
    if os.name != "posix":
        raise SystemExit("Run this experiment on a local Unix filesystem.")
    with TemporaryDirectory() as directory:
        observe(Path(directory), replace=True)
        print()
        observe(Path(directory), replace=False)
