from flask import Flask, render_template, request
import json
import os
import tempfile
import logging
from datetime import datetime

# Helper utilities
from helpers import extract_json_from_zip, pretty_date_filter
from analyzer import analyze_tiktok_data

app = Flask(__name__)

# Max file size = 200MB (prevent large uploads)
app.config['MAX_CONTENT_LENGTH'] = 200 * 1024 * 1024

# Register custom Jinja filter for date formatting
app.jinja_env.filters['pretty_date'] = pretty_date_filter

def allowed_file(filename: str) -> bool:
    """Check whether the filename has an allowed extension."""
    return filename.lower().endswith((".json", ".zip"))

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload')
def upload():
    return render_template('upload.html')

@app.route('/process_upload', methods=['POST'])
def process_upload():
    uploaded_file = request.files.get('tiktokFile')

    if not uploaded_file or not uploaded_file.filename:
        return render_template("error.html", message="No file uploaded. Please select a file."), 400

    filename = uploaded_file.filename
    if not allowed_file(filename):
        return render_template(
            "error.html",
            message="Invalid file type. Please upload a .json or .zip file."
        ), 400

    json_path = None

    try:
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = os.path.join(temp_dir, filename)
            uploaded_file.save(temp_path)

            # JSON upload case
            if filename.lower().endswith('.json'):
                json_path = temp_path
            # ZIP upload case
            elif filename.lower().endswith('.zip'):
                json_path = extract_json_from_zip(temp_path, temp_dir)
                if not json_path:
                    return render_template(
                        "error.html",
                        message="No JSON file found inside the ZIP."
                    ), 400
            
            if not json_path:
                return render_template(
                    "error.html",
                    message="Failed to process file."
                ), 400
            
            # Load the JSON file
            try:
                with open(json_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
            except json.JSONDecodeError:
                app.logger.exception("Uploaded file is not valid JSON")
                return render_template(
                    'error.html',
                    message='Uploaded file is not valid JSON.'
                ), 400
            
            # Analyze the data
            result = analyze_tiktok_data(data)
            if not result:
                 return render_template(
                    "error.html",
                    message="Could not find watch history in this file. Make sure it's valid TikTok data."
                ), 400

            # Render slideshow directly and embed the full analysis result
            return render_template("slideshow.html", result=result)

    except Exception:
        app.logger.exception("Unexpected error while processing upload")
        return render_template("error.html", message="Failed to process file."), 400

# Main app launcher
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    app.run(port=5000, debug=False)
