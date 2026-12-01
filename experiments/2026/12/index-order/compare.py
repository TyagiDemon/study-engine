"""Compare ways to find recent readings using an in-memory SQLite database."""

from contextlib import closing
import sqlite3


READINGS = [
    ("A", 98, 8), ("A", 100, 10), ("A", 104, 15), ("A", 108, 18),
    ("B", 99, 9), ("B", 102, 12), ("B", 104, 16), ("B", 110, 19),
    ("C", 118, 20), ("C", 120, 21),
]
ONE_DEVICE = """
    SELECT device_id, tick, sample_id FROM readings
    WHERE device_id = 'A'
    ORDER BY tick DESC, sample_id DESC LIMIT 3
"""
TWO_DEVICES = """
    SELECT device_id, tick, sample_id FROM readings
    WHERE device_id IN ('A', 'B')
    ORDER BY tick DESC, sample_id DESC LIMIT 3
"""
LOCAL_LIMITS = """
    WITH a AS (
        SELECT device_id, tick, sample_id FROM readings
        WHERE device_id = 'A'
        ORDER BY tick DESC, sample_id DESC LIMIT 3
    ), b AS (
        SELECT device_id, tick, sample_id FROM readings
        WHERE device_id = 'B'
        ORDER BY tick DESC, sample_id DESC LIMIT 3
    )
    SELECT device_id, tick, sample_id FROM a
    UNION ALL
    SELECT device_id, tick, sample_id FROM b
    ORDER BY tick DESC, sample_id DESC LIMIT 3
"""


def show_query(db, title, query, expected):
    print(f"\n{title}")
    for _, _, _, detail in db.execute("EXPLAIN QUERY PLAN " + query):
        print(f"  {detail}")
    rows = db.execute(query).fetchall()
    print(f"  {rows}")
    if rows != expected:
        raise AssertionError(f"Expected {expected}, got {rows}")


def main():
    print(f"SQLite {sqlite3.sqlite_version}")
    expected_single = [("A", 108, 18), ("A", 104, 15), ("A", 100, 10)]
    expected_pair = [("B", 110, 19), ("A", 108, 18), ("B", 104, 16)]
    with closing(sqlite3.connect(":memory:")) as db:
        db.executescript("""
            CREATE TABLE readings (
                device_id TEXT NOT NULL,
                tick INTEGER NOT NULL,
                sample_id INTEGER PRIMARY KEY
            );
            CREATE INDEX by_device ON readings(device_id, tick DESC, sample_id DESC);
        """)
        db.executemany("INSERT INTO readings VALUES (?, ?, ?)", READINGS)
        show_query(db, "One device, device-first index", ONE_DEVICE, expected_single)
        show_query(db, "Two devices, device-first index", TWO_DEVICES, expected_pair)
        show_query(db, "Two devices, local LIMITs", LOCAL_LIMITS, expected_pair)

        db.executescript("""
            DROP INDEX by_device;
            CREATE INDEX by_time ON readings(tick DESC, sample_id DESC, device_id);
        """)
        show_query(db, "Two devices, time-first index", TWO_DEVICES, expected_pair)


if __name__ == "__main__":
    main()
