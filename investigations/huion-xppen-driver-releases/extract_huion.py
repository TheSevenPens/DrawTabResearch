#!/usr/bin/env python3
"""Extract dated Huion driver metadata; never downloads an installer.

Usage: python3 extract_huion.py > huion-driver-evidence.json
Reads Huion's public global release log and the public JSON used by its model
download selector. Dates are not necessarily worldwide rollout dates.
"""
import argparse
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone, date
from html import unescape
import json
import re
import sys
from urllib.parse import quote, urlparse
from urllib.request import Request, urlopen

ORIGIN = "https://www.huion.com"
LOG = ORIGIN + "/download/driver-update-log"
API = ORIGIN + "/api/driver/"
OS_FIELDS = {"win": "WINDOWS", "mac": "MACOS", "lin": "LINUX"}
GROUP_NAMES = ("Driver for Windows", "Driver for Mac", "Driver for Linux")
GROUP = re.compile(r'<ul\b[^>]*class=["\x27][^"\x27]*\bversion-history-list\b[^"\x27]*["\x27][^>]*>', re.I)
LOG_HEADER = re.compile(r'<div\b[^>]*>\s*<span\b[^>]*>\s*(.*?)\s*</span>\s*<span\b[^>]*class=["\x27]date["\x27][^>]*>\s*(.*?)\s*</span>\s*</div>', re.I | re.S)
VERSION = re.compile(r"v?(\d+(?:\.\d+)+(?:_beta)?)", re.I)
MODEL_VERSION = re.compile(r"Driver?_v?(\d+(?:\.\d+)+(?:_beta)?)(?![\d.])", re.I)


def get(url):
    error = None
    for _ in range(2):
        try:
            request = Request(url, headers={"User-Agent": "DrawTabResearch/1.0 driver metadata"})
            with urlopen(request, timeout=18) as response:
                return response.read().decode("utf-8")
        except (OSError, ValueError) as exc:
            error = exc
    raise RuntimeError(f"{url}: {error}")


def exact_date(text):
    text = text.strip()
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", text):
        raise ValueError(f"Not an exact ISO day: {text!r}")
    return date.fromisoformat(text).isoformat()


def parse_log(html):
    groups = GROUP.split(html)
    if len(groups) != 4 or any(name not in groups[0] for name in GROUP_NAMES):
        raise ValueError("Unexpected Huion log structure; verify tab order and markup")
    rows = {}
    duplicates = []
    for os, section in zip(OS_FIELDS.values(), groups[1:]):
        headers = LOG_HEADER.findall(section)
        if not headers:
            raise ValueError(f"No {os} changelog headers parsed")
        for version, day in headers:
            match = VERSION.fullmatch(unescape(version).strip())
            if not match:
                raise ValueError(f"Unhandled {os} changelog version {version!r}")
            version = match[1].lower()
            day = exact_date(unescape(day))
            key = (os, version)
            row = {"OS": os, "Version": version, "ReleaseDate": day, "SourceUrl": LOG, "NotesUrl": LOG}
            if key in rows:
                if rows[key] != row:
                    raise ValueError(f"Conflicting changelog dates: {rows[key]} vs {row}")
                duplicates.append(row)
            rows[key] = row
    return rows, duplicates


def get_product(product):
    ident = int(product["id"])
    url = API + f"driver_temp/{ident}"
    model = json.loads(get(url))
    if not isinstance(model, dict) or model.get("id") != ident:
        raise ValueError(f"{url}: unexpected model record")
    name = str(model.get("title") or product["title"]).strip()
    prefix = str(model.get("prefix") or "").strip()
    source = ORIGIN + ("/download/" + quote(prefix, safe="-_") if prefix else f"/download?model={ident}")
    rows, excluded = [], []
    for field, os in OS_FIELDS.items():
        for entry in model.get(field) or []:
            label = entry.get("filename", "")
            download = entry.get("fileurl", "")
            parts = label.split("|")
            # Remove displayed compatibility markup, and remove Linux package
            # suffix before matching the version (DEB and tar.xz are formats).
            display = unescape(re.sub(r"<[^>]+>.*", "", parts[0])).strip()
            display = re.sub(r"\.(?:deb|tar\.xz)(?:\s*\([^)]*\))?$", "", display, flags=re.I)
            match = MODEL_VERSION.match(display)
            if not match or len(parts) < 2:
                if label:
                    excluded.append({"Model": name, "ModelId": ident, "Label": label, "Reason": "Not a numeric driver label"})
                continue
            parsed_url = urlparse(download)
            if parsed_url.scheme != "https" or parsed_url.netloc != "driverdl.huion.com":
                excluded.append({"Model": name, "ModelId": ident, "Label": label, "Reason": "Not a Huion download-host URL"})
                continue
            if re.search(r"/(?:GTColor|HuionColorKing)[^/]*/|/(?:HuionKeyboard|GTColor)", parsed_url.path, re.I):
                excluded.append({"Model": name, "ModelId": ident, "Label": label, "Reason": "Separate color or keyboard utility"})
                continue
            rows.append({
                "OS": os, "Version": match[1].lower(), "ReleaseDate": exact_date(parts[1]),
                "SourceUrl": source, "DownloadUrl": download, "Model": name,
                "ModelId": ident, "HardwareModel": str(model.get("down_model") or "").strip(),
                "MetadataUrl": url,
            })
    return rows, excluded


def row_sort(row):
    return (row["OS"], row["ReleaseDate"], row["Version"])


def collect(args):
    log, duplicates = parse_log(get(LOG))
    catalog = json.loads(get(API + "search_driver/"))
    if not isinstance(catalog, list) or not catalog:
        raise ValueError("Unexpected Huion model index")
    products = {int(row["id"]): row for row in catalog}
    observations, exclusions, failures = [], [], []
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        future_map = {i: pool.submit(get_product, product) for i, product in products.items()}
        for i in sorted(future_map):
            try:
                found, skipped = future_map[i].result()
                observations.extend(found)
                exclusions.extend(skipped)
            except Exception as exc:
                failures.append({"ModelId": i, "Model": products[i]["title"], "Error": str(exc)})

    grouped = defaultdict(list)
    for row in observations:
        grouped[(row["OS"], row["Version"])].append(row)
    releases = dict(log)
    conflicts = []
    for key, candidates in sorted(grouped.items()):
        # Keep general changelog dates. For uncovered versions use the earliest
        # official model-page listing, and preserve every alternate below.
        model_dates = sorted({row["ReleaseDate"] for row in candidates})
        log_row = log.get(key)
        chosen_day = log_row["ReleaseDate"] if log_row else model_dates[0]
        same_date = [row for row in candidates if row["ReleaseDate"] == chosen_day]
        # Prefer the product page used in the original Dec 3 verification for
        # these new packages, if it still lists them.
        prefer_134 = key in {("WINDOWS", "20.0.1.127"), ("MACOS", "20.0.1.114"), ("MACOS", "15.7.40")}
        selected = min(same_date, key=lambda r: (not (prefer_134 and r["ModelId"] == 134), r["ModelId"], r["DownloadUrl"])) if same_date else None
        if not log_row:
            releases[key] = {k: selected[k] for k in ("OS", "Version", "ReleaseDate", "SourceUrl", "DownloadUrl")}
        if len(model_dates) > 1 or (log_row and chosen_day not in model_dates):
            conflicts.append({
                "OS": key[0], "Version": key[1], "ChangelogDate": log_row["ReleaseDate"] if log_row else None,
                "ChosenDate": chosen_day, "ModelPageDates": model_dates,
                "Observations": candidates,
            })
    return {
        "CheckedOn": datetime.now(timezone.utc).date().isoformat(),
        "Sources": {"Changelog": LOG, "ModelIndex": API + "search_driver/"},
        "ModelCount": len(products), "Failures": failures,
        "ReleaseCounts": dict(sorted(Counter(row["OS"] for row in releases.values()).items())),
        "ChangelogReleases": sorted(log.values(), key=row_sort),
        "DuplicateChangelogRows": duplicates,
        "SupplementalReleases": sorted((row for key, row in releases.items() if key not in log), key=row_sort),
        "PackageObservations": observations,
        "DateConflicts": conflicts,
        "ExcludedListings": exclusions,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, choices=range(1, 11), default=6)
    args = parser.parse_args()
    evidence = collect(args)
    json.dump(evidence, sys.stdout, ensure_ascii=False, indent=2)
    print()
    if evidence["Failures"]:
        print("One or more public product records could not be read; see Failures.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

