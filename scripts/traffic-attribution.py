#!/usr/bin/env python3
"""Summarize already anonymized traffic aggregates from stdin; no collection."""

import json
import sys

LIMIT = 65536
MAX_COUNT = 2**53 - 1
LOCAL_PATHS = ("forwarded", "bypassed", "unknown")
EGRESSES = ("domestic_direct", "other_direct", "proxy", "unknown")
COUNTERS = ("connections", "upload_bytes", "download_bytes")


def count(value):
    if type(value) is not int or not 0 <= value <= MAX_COUNT:
        raise ValueError("invalid count")
    return value


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate key")
        result[key] = value
    return result


def summarize(data):
    if not isinstance(data, dict) or set(data) != {"schema", "tun_bytes", "samples"}:
        raise ValueError("invalid aggregate")
    if type(data["schema"]) is not int or data["schema"] != 1:
        raise ValueError("invalid schema")
    tun_bytes = None if data["tun_bytes"] is None else count(data["tun_bytes"])
    rows = data["samples"]
    if not isinstance(rows, list) or len(rows) > 128:
        raise ValueError("invalid samples")
    local = {key: dict.fromkeys(COUNTERS, 0) for key in LOCAL_PATHS}
    egress = {key: dict.fromkeys(COUNTERS, 0) for key in EGRESSES}
    totals = dict.fromkeys(COUNTERS, 0)
    seen = set()
    for row in rows:
        if not isinstance(row, dict) or set(row) != {"local_path", "egress", *COUNTERS}:
            raise ValueError("invalid sample")
        if row["local_path"] not in LOCAL_PATHS or row["egress"] not in EGRESSES:
            raise ValueError("invalid attribution")
        key = (row["local_path"], row["egress"])
        if key in seen:
            raise ValueError("duplicate bucket")
        seen.add(key)
        values = {key: count(row[key]) for key in COUNTERS}
        if not values["connections"]:
            raise ValueError("empty bucket")
        for field, value in values.items():
            totals[field] = count(totals[field] + value)
            local[row["local_path"]][field] += value
            egress[row["egress"]][field] += value
    return {
        "schema": 1,
        "coverage": "supplied_aggregates_only",
        "tun_bytes": tun_bytes,
        "local_path": local,
        "egress": egress,
        "totals": totals,
        "egress_evidence": "unknown" if not rows else (
            "partial" if egress["unknown"]["connections"] else "supplied"),
        "upload_slow_cause": "unknown",
    }


def main():
    try:
        raw = sys.stdin.buffer.read(LIMIT + 1)
        if len(raw) > LIMIT:
            raise ValueError("input limit")
        data = json.loads(raw, object_pairs_hook=unique_object)
        report = summarize(data)
    except (ValueError, TypeError, UnicodeError, RecursionError):
        # Do not echo input, parser exceptions, or unknown field names.
        print('{"schema":1,"ok":false,"error":"invalid_aggregate"}', file=sys.stderr)
        return 2
    print(json.dumps(report, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
