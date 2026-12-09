"""Restore a supplied SQLite snapshot into a disposable directory and compare book records."""
import sqlite3
import sys
import tempfile
import time
from pathlib import Path

started = time.monotonic()
source = Path(sys.argv[1]).resolve(strict=True)
with tempfile.TemporaryDirectory() as directory:
    with sqlite3.connect(source.as_uri() + "?mode=ro", uri=True) as original, sqlite3.connect(Path(directory) / "restored.sqlite3") as restored:
        original.backup(restored)
        if restored.execute("pragma integrity_check").fetchone() != ("ok",):
            sys.exit("Restored database failed integrity check")
        count = 0
        from itertools import zip_longest
        query = "SELECT * FROM books ORDER BY id"
        for before, after in zip_longest(original.execute(query), restored.execute(query)):
            if before != after:
                sys.exit("Restored book differs")
            count += 1
print("Restored books:", count, "Elapsed seconds:", round(time.monotonic() - started, 3))
