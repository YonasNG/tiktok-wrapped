from helpers import (
    extract_dates_from_list,
    make_counters,
    format_duration
)

# Session detection settings

# TikTok watch history only contains the start times of videos, not the end times.
# We assume a session continues as long as the gap between consecutive videos is below this threshold.
# If the gap exceeds this value, the previous session ends and a new session starts.
MAX_TIME_BETWEEN_VIDEOS = 60 * 10  # 10 minutes

# To account for the last video of each session, we add a short default duration.
# This ensures very short sessions are not ignored in total watch time calculations.
SESSION_END_TIME = 5  # seconds

SECONDS_PER_DAY = 86400

def _analyze_activity(data_list):
    """Analyze any activity list (likes, shares, comments) and return stats dict."""
    dates = extract_dates_from_list(data_list)
    if not dates:
        return {"total": 0, "first": None, "last": None, "per_year": {}, "top_days": [], "most_active_day": None, "most_active_count": 0}
    
    dates.sort()
    per_day, per_year = make_counters(dates)
    most_active_day, most_active_count = per_day.most_common(1)[0] if per_day else (None, 0)
    
    return {
        "total": len(dates),
        "first": dates[0],
        "last": dates[-1],
        "per_year": dict(sorted(per_year.items())),
        "top_days": [(d, c) for d, c in per_day.most_common(10)],
        "most_active_day": most_active_day,
        "most_active_count": most_active_count
    }


def analyze_tiktok_data(data):
    """Analyze TikTok data and return stats dictionary."""
    
    # Extract raw lists
    activity = data.get("Your Activity", {})
    videos = activity.get("Watch History", {}).get("VideoList")
    if not videos:
        return None

    likes = activity.get("Like List", {}).get("ItemFavoriteList") or []
    shares = activity.get("Share History", {}).get("ShareHistoryList") or []
    comments = data.get("Comment", {}).get("Comments", {}).get("CommentsList") or []
    display_name = data.get("Profile", {}).get("Profile Info", {}).get("ProfileMap", {}).get("displayName")

    # Parse video dates
    dates = extract_dates_from_list(videos)
    if not dates:
        return None
    dates.sort()

    # Calculate sessions and watch time
    total_watch_time = 0
    sessions = []
    session_start = dates[0]

    for i in range(1, len(dates)):
        gap = (dates[i] - dates[i-1]).total_seconds()
        if gap < MAX_TIME_BETWEEN_VIDEOS:
            total_watch_time += gap
        else:
            sessions.append((dates[i-1] - session_start).total_seconds() + SESSION_END_TIME)
            total_watch_time += SESSION_END_TIME
            session_start = dates[i]
    
    sessions.append((dates[-1] - session_start).total_seconds() + SESSION_END_TIME)
    total_watch_time += SESSION_END_TIME

    # Generate counters
    per_day, per_year = make_counters(dates)
    most_active_day, most_active_count = per_day.most_common(1)[0]
    longest_session = max(sessions) if sessions else 0
    avg_session = sum(sessions) / len(sessions) if sessions else 0

    return {
        "display_name": display_name,
        # Watch stats
        "total_videos": len(dates),
        "watch_time_formatted": format_duration(total_watch_time),
        "watch_time_hours": int(total_watch_time // 3600),
        "watch_time_mins": int((total_watch_time % 3600) // 60),
        "watch_time_days": round(total_watch_time / SECONDS_PER_DAY, 2),
        "total_sessions": len(sessions),
        "avg_session": format_duration(avg_session),
        "longest_session": format_duration(longest_session),
        "longest_session_mins": int(longest_session // 60),
        "first_video": dates[0],
        "last_video": dates[-1],
        "most_active_day": most_active_day,
        "most_active_count": most_active_count,
        "videos_per_year": dict(sorted(per_year.items())),
        "top_days": [(d, c) for d, c in per_day.most_common(10)],
        # Other activities
        "likes": _analyze_activity(likes),
        "shares": _analyze_activity(shares),
        "comments": _analyze_activity(comments),
    }
