## TikTok Wrapped - Design Document

## Overview
TikTok Wrapped is a Flask-based web application for analyzing TikTok data exports. The application provides a visual summary of a user's watch history, likes, shares, and comments. It is designed for simplicity and local processing.

## Architecture
The project is divided into three main components:

1. **app.py (Flask Web Server)**
   - Handles HTTP requests, file uploads, and template rendering.
   - Routes:
     - `/` - Home page
     - `/upload` - File upload page
     - `/process_upload` - Endpoint to process uploaded TikTok data
   - Uses Jinja2 templates to render HTML pages with embedded analysis data.
   - Custom Jinja filter `pretty_date` for consistent date formatting.

2. **helpers.py**
   - Utility functions:
     - `extract_json_from_zip` - Extracts JSON from uploaded ZIP files.
     - `parse_raw_datetime` & `extract_dates_from_list` - Converts TikTok timestamps into `datetime` objects.
     - `format_duration` - Converts seconds into human-readable formats like `h+m` or `m+s`.
     - `make_counters` - Generates daily and yearly counts for watch history.
     - `pretty_date_filter` - Jinja filter for readable dates.
   - The reason why I included a helpers.py file is to keep reusable logic separate from web server code.

3. **analyzer.py**
   - Core analytics engine.
   - Functions:
     - `_analyze_activity` – Calculates statistics for likes, shares, and comments.
     - `analyze_tiktok_data` – Main function analyzing watch history:
       - Parses video start times.
       - Groups videos into **sessions** based on consecutive timestamps (session ends if gap > 10 minutes).
       - Computes total watch time, longest session, average session, per-year statistics, most active day, and top days.
       - Returns a structured dictionary for rendering in the web interface.
   - Design decision: keep the analysis logic separated from Flask routes for clarity and testability.

## Key Design Decisions
- **Local Processing**: All uploads are processed in memory or temporary directories. No data is stored permanently.
- **Session Calculation**: TikTok data only includes start times. Sessions are calculated by assuming consecutive videos within a 10-minute gap belong to the same session. The last video in each session gets a small default duration of 5 seconds to avoid ignoring very short sessions.
- **Modular Helpers**: Parsing, date formatting, counters, and duration formatting are abstracted into `helpers.py` to make the code scalable and readable.

## Workflow
1. User uploads a `.json` or `.zip` TikTok export.
2. Flask temporarily stores the file and extracts JSON if necessary.
3. JSON data is parsed using `helpers.py`.
4. `analyzer.py` computes watch history and activity statistics.
5. Results are rendered via Jinja2 templates into a web dashboard.

## Conclusion
This design prioritizes clarity and local data processing. It provides relevant analysis of TikTok activity while keeping the architecture simple and maintainable.
