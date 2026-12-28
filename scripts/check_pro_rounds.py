"""Check data/pro_rounds.csv for missing fields, bad links, and duplicates.

Usage: python3 scripts/check_pro_rounds.py [csv_path] [--offline]

Errors must be fixed (exit code 1). Warnings are for a person to look at:
a blank field is fine if it is truly unknown, so never guess to clear one.
"""
import csv
import re
import sys
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import parse_qs, quote, urlparse
from urllib.request import urlopen

COLUMNS = (
    "video_url timestamp_seconds end_seconds pro_name source map site location agent allies_alive "
    "enemies_alive time_left spike_location decision "
    "grouped tradeable split util_used enough_time round_result mistake_it_answers "
    "pro_reason works_solo_queue needs_aim notes"
).split()
# A round is unusable without these. Other blanks are only warnings.
REQUIRED = (
    "video_url timestamp_seconds pro_name source map site location decision mistake_it_answers"
).split()
OPTIONAL = {"pro_reason", "notes"}  # blank is normal, so no warning
# Allowed values from docs/spec.md. v1 is Haven C only. allies_alive counts the pro.
ALLOWED = {
    "source": ("ranked", "vct"),
    "map": ("Haven",),
    "site": ("C",),
    "location": ("link", "garage", "C long", "on site", "other"),  # same words as the clip form
    "allies_alive": tuple("12345"),
    "enemies_alive": tuple("012345"),
    # The 5 decision tags, set at first contact.
    "grouped": ("yes", "no"),
    "tradeable": ("yes", "no"),
    "split": ("yes", "no"),
    "util_used": ("yes", "no"),
    "enough_time": ("yes", "no"),
    "round_result": ("won", "lost"),  # for the pro's team
    "works_solo_queue": ("yes", "no"),
    "needs_aim": ("yes", "no"),
}
NEAR_SECONDS = 30  # same video, this close together: probably the same round


def video_key(url):
    """Return (site, video id), or None if this is not a full-video link."""
    try:
        parts = urlparse(url)
    except ValueError:
        return None
    if parts.scheme not in ("http", "https"):
        return None
    host = re.sub(r"^(www|m)\.", "", parts.netloc.lower())
    path = parts.path.strip("/")
    if host == "twitch.tv":
        match = re.fullmatch(r"videos/(\d+)", path)
        return ("twitch", match[1]) if match else None
    if host == "youtu.be":
        video_id = path
    elif host == "youtube.com" and path == "watch":
        video_id = parse_qs(parts.query).get("v", [""])[0]
    elif host == "youtube.com" and path.startswith(("live/", "embed/")):
        video_id = path.split("/")[1]
    else:
        return None
    return ("youtube", video_id) if re.fullmatch(r"[\w-]{11}", video_id, re.A) else None


def check_live(key):
    """Return (level, message) if the video has a problem, else None."""
    site, video_id = key
    if site == "twitch":
        # Twitch has no key-free check, so a person has to open the link.
        return "warning", "Twitch link not checked online; VODs can expire"
    watch = quote(f"https://www.youtube.com/watch?v={video_id}", safe="")
    try:
        urlopen(f"https://www.youtube.com/oembed?format=json&url={watch}", timeout=10).close()
    except HTTPError as error:
        if error.code in (400, 404):
            return "error", "YouTube video not found"
        if error.code in (401, 403):
            return "warning", "video is private or has embedding off; open it, and show a link instead of an embed"
        return "warning", f"could not check link (HTTP {error.code})"
    except (URLError, OSError) as error:
        return "warning", f"could not check link ({error})"
    return None


def check(path, online=True):
    """Return (row count, errors, warnings)."""
    errors, warnings, seen, live = [], [], [], {}
    with open(path, newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)
        if reader.fieldnames != COLUMNS:
            return 0, [f"header must be exactly: {','.join(COLUMNS)}"], []
        count = 0
        for raw in reader:
            count += 1
            where = f"line {reader.line_num}"
            if None in raw or None in raw.values():
                errors.append(f"{where}: wrong number of columns (put quotes around text with commas)")
                continue
            row = {name: value.strip() for name, value in raw.items()}

            for name in COLUMNS:
                if not row[name] and name in REQUIRED:
                    errors.append(f"{where}: missing {name}")
                elif not row[name] and name not in OPTIONAL:
                    warnings.append(f"{where}: {name} is blank")
            if row["timestamp_seconds"] and not re.fullmatch(r"[0-9]+", row["timestamp_seconds"]):
                errors.append(f"{where}: timestamp_seconds must be a whole number, got {row['timestamp_seconds']!r}")
            start, end = row["timestamp_seconds"], row["end_seconds"]
            if end and not (re.fullmatch(r"[0-9]+", end) and start.isdecimal() and int(end) > int(start)):
                errors.append(f"{where}: end_seconds must be a whole number after timestamp_seconds, got {end!r}")
            for name, allowed in ALLOWED.items():
                if row[name] and row[name] not in allowed:
                    errors.append(f"{where}: {name} must be {' or '.join(allowed)}, got {row[name]!r}")

            if not row["video_url"]:
                continue
            key = video_key(row["video_url"])
            if not key:
                errors.append(f"{where}: not a full YouTube or Twitch video link: {row['video_url']}")
                continue
            if online:
                if key not in live:
                    live[key] = check_live(key)
                if live[key]:
                    level, message = live[key]
                    (errors if level == "error" else warnings).append(f"{where}: {message}")

            if re.fullmatch(r"[0-9]+", row["timestamp_seconds"]):
                time = int(row["timestamp_seconds"])
                for other_key, other_time, other_where in seen:
                    if key == other_key and time == other_time:
                        errors.append(f"{where}: duplicate of {other_where}")
                    elif key == other_key and abs(time - other_time) <= NEAR_SECONDS:
                        warnings.append(f"{where}: may be the same round as {other_where}")
                seen.append((key, time, where))
    return count, errors, warnings


if __name__ == "__main__":
    args = [arg for arg in sys.argv[1:] if arg != "--offline"]
    default = Path(__file__).resolve().parent.parent / "data" / "pro_rounds.csv"
    count, errors, warnings = check(args[0] if args else default, "--offline" not in sys.argv)
    for message in errors:
        print("ERROR  ", message)
    for message in warnings:
        print("WARNING", message)
    print(f"{count} rounds, {len(errors)} errors, {len(warnings)} warnings")
    sys.exit(bool(errors))
