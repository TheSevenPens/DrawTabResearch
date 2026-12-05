#!/usr/bin/env python3
"""Report pen spec gaps for DrawTabData Git revisions without changing a checkout."""
import argparse
from collections import Counter
import json
from pathlib import Path
import subprocess

FIELDS = ("PenTech", "PressureLevels", "ButtonCount", "Eraser")


def git(repo, *args):
    return subprocess.check_output(["git", "-C", str(repo), *args], text=True, encoding="utf-8")


def read_pens(repo, ref):
    # Read the authored per-model files, not generated bundles or inventory.
    sha = git(repo, "rev-parse", "--verify", ref + "^{commit}").strip()
    paths = git(repo, "ls-tree", "-r", "--name-only", sha, "--", "source/pens").splitlines()
    pens = {}
    for path in paths:
        if path.endswith(".json"):
            row = json.loads(git(repo, "show", f"{sha}:{path}"))
            eid = row["EntityId"]
            if eid in pens:
                raise ValueError(f"Duplicate EntityId: {eid}")
            pens[eid] = row
    if not pens:
        raise ValueError(f"No per-model pen files found at {sha}")
    return sha, pens


def blank(value):
    return value is None or (isinstance(value, str) and value.strip() in ("", "-"))


def summary(pens):
    gaps = {
        eid: [field for field in FIELDS if blank(row.get(field))]
        for eid, row in sorted(pens.items())
    }
    counts = Counter(field for fields in gaps.values() for field in fields)
    return {
        "pens": len(pens),
        "blank_by_field": {field: counts[field] for field in FIELDS},
        "gaps_by_entity": {eid: fields for eid, fields in gaps.items() if fields},
    }


def compare(before, after):
    filled = Counter()
    modified = []
    for eid in sorted(before.keys() & after.keys()):
        for field in FIELDS:
            old, new = before[eid].get(field), after[eid].get(field)
            if blank(old):
                if not blank(new):
                    filled[field] += 1
            elif old != new:
                modified.append({"entity_id": eid, "field": field, "before": old, "after": new})
    return {
        "filled_existing_models": {field: filled[field] for field in FIELDS},
        "previously_populated_changes": modified,
        "added_models": sorted(after.keys() - before.keys()),
        "removed_models": sorted(before.keys() - after.keys()),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("drawtabdata", type=Path)
    parser.add_argument("--ref", default="HEAD")
    parser.add_argument("--base", help="optional earlier revision to compare")
    parser.add_argument("--verify-gap-register", type=Path)
    args = parser.parse_args()
    sha, pens = read_pens(args.drawtabdata, args.ref)
    report = {"revision": sha, **summary(pens)}
    if args.base:
        base_sha, base = read_pens(args.drawtabdata, args.base)
        report["comparison"] = {
            "base_revision": base_sha,
            "base_blank_by_field": summary(base)["blank_by_field"],
            **compare(base, pens),
        }
    if args.verify_gap_register:
        register = json.loads(args.verify_gap_register.read_text(encoding="utf-8"))
        if register["revision"] != sha:
            parser.error("The dated register is pinned to a different revision.")
        registered = {
            eid: sorted(row["fields"]) for eid, row in register["entries"].items()
        }
        actual = {eid: sorted(fields) for eid, fields in report["gaps_by_entity"].items()}
        if registered != actual:
            parser.error("The register does not match the exact blank fields.")
    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
