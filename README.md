# TikTok Wrapped

#### Video Demo:
https://youtu.be/r0kxwrANePA 

#### Description:

TikTok Wrapped is a web application that analyzes your TikTok data export to show you personalized statistics about your usage, similar to Spotify Wrapped. Upload your TikTok data file and see insights like total videos watched, watch time and most active days through an animated slideshow and detailed analysis page.

## How to Use

1. **Get your TikTok data**: In the TikTok app, go to Settings → Account → Download your data → Request data (choose JSON format). This might take an hour or two.

2. **Install dependencies**:
   ```
   pip install -r requirements.txt
   ```

3. **Run the application**:
   ```
   python app.py
   ```

4. **Open your browser** to `http://localhost:5000`

5. **Upload your file**: Click "I already have my TikTok data" and upload the `.zip` or `.json` file

6. **View your stats**: Watch the animated slideshow, then see the full analysis

## Files

- `app.py` - Flask web server and routing logic
- `analyzer.py` - Core analysis functions that process TikTok data
- `helpers.py` - Utility functions for date parsing and formatting
- `requirements.txt` - Python dependencies (just Flask)
- `templates/` - HTML templates using Jinja2
  - `layout.html` - Base template with common structure
  - `index.html` - Home page
  - `upload.html` - File upload page
  - `slideshow.html` - Animated stats slideshow
  - `analysis.html` - Detailed statistics page
  - `error.html` - Error messages
- `static/` - CSS and JavaScript
  - `styles.css` - All styling with dark theme and gradients
  - `js/main.js` - Slideshow animations and UI interactions

## Key Features

- **Session Detection**: Since TikTok only provides video start times, I estimate viewing sessions by treating any gap over 10 minutes as a new session. Watch time is calculated from gaps between consecutive videos.

- **Privacy First**: all processing happens in memory and temporary files are immediately deleted. Your data never leaves your computer.

- **Flexible Upload**: Accepts both `.zip` files directly from TikTok or extracted `.json` files.

## Testing

A sample TikTok data file (`sample_data.json`) is included in the project folder for testing purposes. You can upload this file to see how the application works without needing to download your own TikTok data.

To test:
1. Run `python app.py`
2. Navigate to `http://localhost:5000`
3. Click "I already have my TikTok data, continue"
4. Upload the `sample_data.json` file
5. View the slideshow and full analysis