from datetime import datetime
from collections import Counter
import os
import zipfile

def parse_raw_datetime(raw: str):
    """Parse a date/time string and return a datetime. Returns None if invalid."""
    if not raw or not isinstance(raw, str):
        return None
    raw = raw.strip()
    # TikTok uses space-separated format
    try:
        return datetime.strptime(raw, "%Y-%m-%d %H:%M:%S")
    except ValueError:
        return None

def extract_dates_from_list(data_list):
    """Extract and parse datetime values from a list of dict-like items.

    Each item is checked for a few common timestamp keys used in
    TikTok exports (e.g. "Date" or "date"). Successfully parsed
    datetimes are returned in a list; invalid or missing values are
    ignored.
    """
    valid_dates = []
    if not data_list:
        return valid_dates

    for item in data_list:
        raw = None
        if isinstance(item, dict):
            # Support both older exports ("Date") and newer ones ("date").
            raw = item.get("Date") or item.get("date")
        parsed = parse_raw_datetime(raw)
        if parsed:
            valid_dates.append(parsed)

    return valid_dates

# Jinja filter for date formatting
def pretty_date_filter(value):
    """Format datetime string or datetime object nicely."""
    if not value:
        return "N/A"
    try:
        if isinstance(value, datetime):
            dt = value
        else:
            dt = None
            for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d"):
                try:
                    dt = datetime.strptime(value, fmt)
                    break
                except ValueError:
                    continue
        return dt.strftime("%A, %B %d, %Y") if dt else str(value)
    except Exception:
        return str(value)


def format_duration(sec):
    """Format seconds into concise string: h+m, m+s, or s."""
    sec = int(round(sec))
    if sec < 60:
        return f"{sec}s"
    if sec < 3600:
        mins = sec // 60
        secs = sec % 60
        return f"{mins}m {secs}s" if secs else f"{mins}m"
    hours = sec // 3600
    mins = (sec % 3600) // 60
    return f"{hours}h {mins}m" if mins else f"{hours}h"


def make_counters(dt_list):
    """Create day and year counters in a single pass."""
    day_counts = Counter()
    year_counts = Counter()
    
    for d in dt_list:
        if not isinstance(d, datetime):
            continue
        day_counts[d.date().isoformat()] += 1
        year_counts[d.year] += 1
        
    return day_counts, year_counts

def extract_json_from_zip(zip_path: str, extract_to: str) -> str:
    """Extract a zip file and return the path to the first JSON file found.
    
    Returns None if file is not a valid ZIP or no JSON file is found.
    """
    try:
        with zipfile.ZipFile(zip_path, "r") as zf:
            zf.extractall(extract_to)
    except (zipfile.BadZipFile, Exception):
        return None
    
    for root, dirs, files in os.walk(extract_to):
        for file in files:
            if file.lower().endswith('.json'):
                return os.path.join(root, file)
    return None
