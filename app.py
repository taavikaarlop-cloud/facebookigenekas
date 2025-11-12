#!/usr/bin/env python3
"""
Facebook Post Generator - Web Application
Flask web interface for generating Facebook posts from URLs.
"""

from flask import Flask, render_template, request, jsonify, send_file, url_for
from datetime import datetime
from pathlib import Path
import os
import sys

# Import functions from generate_post.py
from generate_post import extract_article_data, generate_facebook_image

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Ensure output directory exists
OUTPUT_DIR = Path('output')
OUTPUT_DIR.mkdir(exist_ok=True)

# Ensure static directory exists for generated images
STATIC_DIR = Path('static/generated')
STATIC_DIR.mkdir(parents=True, exist_ok=True)


@app.route('/')
def index():
    """Render the main page."""
    return render_template('index.html')


@app.route('/generate', methods=['POST'])
def generate():
    """Generate Facebook post image from URL."""
    try:
        data = request.get_json()
        url = data.get('url', '').strip()

        if not url:
            return jsonify({'error': 'URL on kohustuslik'}), 400

        # Validate URL
        if not url.startswith(('http://', 'https://')):
            return jsonify({'error': 'URL peab algama http:// või https://'}), 400

        # Extract article data
        article_data = extract_article_data(url)

        # Generate timestamp-based filename
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'facebook_post_{timestamp}.png'
        output_path = STATIC_DIR / filename

        # Generate image
        generate_facebook_image(article_data, output_path)

        # Return success with image URL
        image_url = url_for('static', filename=f'generated/{filename}')

        return jsonify({
            'success': True,
            'image_url': image_url,
            'filename': filename,
            'article': {
                'title': article_data['title'],
                'description': article_data['description'][:100] + '...' if len(article_data.get('description', '')) > 100 else article_data.get('description', ''),
                'date': article_data.get('date', 'N/A')
            }
        })

    except Exception as e:
        return jsonify({'error': f'Viga: {str(e)}'}), 500


@app.route('/download/<filename>')
def download(filename):
    """Download generated image."""
    try:
        file_path = STATIC_DIR / filename
        if not file_path.exists():
            return jsonify({'error': 'Faili ei leitud'}), 404

        return send_file(
            file_path,
            as_attachment=True,
            download_name=filename
        )
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/gallery')
def gallery():
    """Show gallery of generated images."""
    try:
        # Get all PNG files from static/generated directory
        images = []
        if STATIC_DIR.exists():
            for file in sorted(STATIC_DIR.glob('*.png'), reverse=True):
                images.append({
                    'filename': file.name,
                    'url': url_for('static', filename=f'generated/{file.name}'),
                    'created': datetime.fromtimestamp(file.stat().st_mtime).strftime('%Y-%m-%d %H:%M:%S')
                })

        return render_template('gallery.html', images=images)
    except Exception as e:
        return render_template('gallery.html', images=[], error=str(e))


if __name__ == '__main__':
    print("=" * 60)
    print("Facebook Postituste Generaator")
    print("=" * 60)
    print(f"Veebirakendus kaivitub aadressil: http://localhost:5000")
    print(f"Genereeritud pildid salvestatakse: {STATIC_DIR.absolute()}")
    print("=" * 60)
    print("\nVajuta Ctrl+C rakenduse sulgemiseks\n")

    app.run(debug=True, host='0.0.0.0', port=5000)
