+++
id = "2026-12-01-index-order"
title = "Why can asking for two devices make SQLite sort?"
date = 2026-12-01
category = "Databases"
difficulty = "Intermediate"
tags = ["SQLite", "Compound indexes", "Query plans"]
summary = "One index hands SQLite the latest readings for a single device in order. Add a second device and the same index gives it two sorted runs. Trace the plans and see how a local LIMIT can shrink the work."
+++

A maintenance dashboard shows the three latest readings from device A. Its SQLite query finds them through an index, and the plan shows no separate sort. Then the operator selects A and B together. The query still asks for three rows, still sorts by the same columns, and still uses the same covering index. This time the plan adds `USE TEMP B-TREE FOR ORDER BY`.

Imagine the index cursor arriving at the end of A's readings. It has just passed tick 98. Its next entry is at tick 110. The index groups readings by device, so tick values descend within each group and can jump back up at the boundary.

## What the first column buys

Each reading has a device ID, a tick from a shared clock, and a unique integer sample ID. The dashboard wants higher ticks first. For readings at the same tick it puts higher sample IDs first, so the third row is well defined even when timestamps tie. Here are the key and the original query.

```sql
CREATE INDEX by_device ON readings(
    device_id, tick DESC, sample_id DESC
);

SELECT device_id, tick, sample_id FROM readings
WHERE device_id = 'A'
ORDER BY tick DESC, sample_id DESC LIMIT 3;
```

The index compares device IDs first. It compares ticks only when the device IDs match, and sample IDs only when the ticks also match. All rows for A occupy one consecutive range. SQLite can seek to the start of that range and stop after three entries. The keys already contain every column the query reads, so this is a *covering* index and the query can get its answer without fetching the original rows.

Now change the filter to `WHERE device_id IN ('A', 'B')`. The index can locate both device ranges. Walking them in index order puts all of A before all of B, even though B's first row has a higher tick than any of A's. Reading B's range first would put B's 104 before A's 108. The two ranges need to be interleaved.

![The device-first index lists A's ticks 108, 104, 100 and 98, then B's 110, 104, 102 and 99. In the combined top three, B 110 comes first, then A 108, then B 104. At tick 104, sample ID 16 outranks sample ID 15.](../../assets/diagrams/index-order.svg)

In the experiment below, SQLite reports an index search for both queries. The second plan also reports a temporary B-tree for the requested order. *Covering* tells you where the values come from. The `ORDER BY` line tells you whether this plan needs an extra ordering step. The plan text alone gives neither the number of rows visited nor the memory used by the sort.

<details><summary>Would the newest two readings per device always be enough?</summary><p>Imagine B's third-newest reading is still newer than A's newest. All three winners then come from B, and keeping only two B readings discards the third winner.</p></details>

## Put a limit on each range

The fourth reading from A already has three A readings ahead of it under the final ordering. Adding any number of readings from B cannot move it up. The same argument applies to B. For a global top three, keep up to three from each of the two devices, then choose the final three from those candidates. Both steps must compare rows by the same tick and sample ID order. In the diagram, that discards A at 98 and B at 99 before the two sets meet.

Write each local query in a common table expression so its `ORDER BY` and `LIMIT` apply before `UNION ALL`. The two sets are disjoint because each reading has only one device ID. The outer `ORDER BY` still decides how to interleave them.

```sql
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
ORDER BY tick DESC, sample_id DESC LIMIT 3;
```

SQLite 3.50.1 reports a merge for this rewrite, with a temporary ordering step on each side after the local limit. Each side can supply at most three rows to that step. For `d` distinct devices and a limit of `k`, the union can contain at most `d × k` rows. The bound is handy when there are a few devices with long histories. With many devices or a large limit, there are more ranges to open and more candidates to combine.

## What a time-first index sees

A time-first scan starts with the newest readings anywhere and skips unselected devices. An index on `(tick DESC, sample_id DESC, device_id)` provides that order. The unique sample ID resolves tied ticks. Adding `device_id` after the two sort keys lets SQLite check device membership directly from the index. SQLite can stop once it has three matches.

Imagine a third device, C, at ticks 120 and 118. A newest-first cursor passes both C readings before seeing B at 110, A at 108, and B at 104. Five entries get it three matches. If a busy unselected device had posted a million readings since the last selected device checked in, a newest-first scan would pass that whole stretch first. A device-first seek goes straight to the requested range. Which order is attractive depends on how common the selected devices are **among recent rows**. Their share across the whole table can hide a long gap near the front of the time index.

## Try four plans on ten rows

Run `python3 compare.py` with Python 3.11 or later. The experiment builds an in-memory database and prints the SQLite version, plan and ordered rows for each case. It drops the device-first index before creating the time-first index so you can see the two access paths in isolation. It checks all four results, including which device wins the tie at tick 104 in the combined queries. [Download the Python experiment](../../experiments/2026/12/index-order/compare.py)

| Query | Plan observed with SQLite 3.50.1 |
| --- | --- |
| One device, device-first index | Covering index search |
| Two devices, device-first index | Covering index search and temporary B-tree |
| Two devices, local limits | Two covering index searches, temporary ordering of each limited result, then a merge |
| Two devices, time-first index | Covering index scan |

`SCAN` describes how SQLite starts traversing the index. The query can still stop once it meets `LIMIT 3`. The script checks ordering on synthetic rows and makes no timing measurements. Try moving C's readings below tick 100. The time-first strategy can now reach the same three winners in three entries. The result stays the same even though the useful part of the scan gets shorter. The planner's choices and plan text can vary with the SQLite version, available indexes and table statistics.

What if the dashboard loads a second page while new samples are arriving? Think about which two values from the last visible row describe where to resume, and whether the pages need to share one snapshot.

## Further reading

- SQLite explains how a multicolumn index combines an equality search with ordered output. [Query Planning, section 3.1](https://sqlite.org/queryplanner.html#searching_and_sorting_with_a_multi_column_index)
- SQLite distinguishes index searches, scans, temporary ordering steps and merge plans. [EXPLAIN QUERY PLAN](https://sqlite.org/eqp.html)
- The language reference defines the scope of `ORDER BY` and `LIMIT` in compound queries. [SELECT](https://sqlite.org/lang_select.html#compound_select_statements)
- The optimizer weighs using an index for filtering against using one for order. [The SQLite Query Optimizer Overview, section 10](https://sqlite.org/optoverview.html#order_by_optimizations)
