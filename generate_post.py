#!/usr/bin/env python3
"""
Facebook Post Generator
Generates Facebook-optimized images (1200x630px) from web article URLs.
"""

import argparse
import os
import sys
from datetime import datetime
from pathlib import Path
from urllib.parse import urlparse, unquote
import re

import requests
from bs4 import BeautifulSoup
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from io import BytesIO
import numpy as np


# Design constants based on jaegel.ee
DESIGN = {
    'bg_color': '#121212',          # Primary dark background
    'card_bg': '#2D2D2D',           # Card background
    'text_color': '#FFFFFF',        # White text
    'accent_color': '#F68D40',      # Orange accent
    'divider_color': '#535455',     # Gray divider
    'width': 1200,
    'height': 630,
    'padding': 60,
    'line_spacing': 1.5,
}


def hex_to_rgb(hex_color):
    """Convert hex color to RGB tuple."""
    hex_color = hex_color.lstrip('#')
    return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))


def extract_article_data(url):
    """
    Extract article data from URL.
    Returns dict with title, description, image_url, and date.
    """
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()

        soup = BeautifulSoup(response.content, 'html.parser')

        # Extract title
        title = None
        # Try Open Graph
        og_title = soup.find('meta', property='og:title')
        if og_title:
            title = og_title.get('content')
        # Try regular title tag
        if not title:
            title_tag = soup.find('title')
            if title_tag:
                title = title_tag.string
        # Try h1
        if not title:
            h1 = soup.find('h1')
            if h1:
                title = h1.get_text(strip=True)

        # Extract description
        description = None
        # Try Open Graph
        og_desc = soup.find('meta', property='og:description')
        if og_desc:
            description = og_desc.get('content')
        # Try meta description
        if not description:
            meta_desc = soup.find('meta', attrs={'name': 'description'})
            if meta_desc:
                description = meta_desc.get('content')
        # Try first paragraph
        if not description:
            paragraphs = soup.find_all('p')
            for p in paragraphs:
                text = p.get_text(strip=True)
                if len(text) > 50:  # Minimum meaningful length
                    description = text
                    break

        # Extract image URL - prioritize product images STRONGLY
        image_url = None

        # STEP 1: Try ONLY product-images div first
        product_image_div = soup.find('div', id='Images', class_='product-images')
        if product_image_div:
            product_candidates = []

            # Get all product image URLs
            img_link = product_image_div.find('a', class_='image_links')
            if img_link and img_link.get('href'):
                product_candidates.append(img_link.get('href'))

            main_img = product_image_div.find('img', id='main_pic')
            if main_img and main_img.get('src'):
                product_candidates.append(main_img.get('src'))

            zoom_img = product_image_div.find('img', attrs={'data-zoom-image': True})
            if zoom_img and zoom_img.get('data-zoom-image'):
                product_candidates.append(zoom_img.get('data-zoom-image'))

            # Try to use product image IMMEDIATELY
            for candidate in product_candidates:
                # Make absolute URL
                if candidate.startswith('/'):
                    parsed = urlparse(url)
                    candidate = f"{parsed.scheme}://{parsed.netloc}{candidate}"
                elif candidate.startswith('//'):
                    candidate = 'https:' + candidate

                # Try both encoded and decoded
                urls_to_try = [candidate, unquote(candidate)]

                for url_variant in urls_to_try:
                    try:
                        response = requests.head(url_variant, timeout=5, allow_redirects=True)
                        if response.status_code == 200:
                            image_url = url_variant
                            print(f"SUCCESS: Using product image: {url_variant}")
                            break
                    except:
                        try:
                            response = requests.get(url_variant, timeout=5, stream=True)
                            if response.status_code == 200:
                                image_url = url_variant
                                print(f"SUCCESS: Using product image: {url_variant}")
                                break
                        except:
                            continue

                if image_url:
                    break  # Found working product image, STOP HERE

        # STEP 2: Only if product image failed, try fallbacks
        if not image_url:
            fallback_candidates = []

            # Try Open Graph
            og_image = soup.find('meta', property='og:image')
            if og_image and og_image.get('content'):
                fallback_candidates.append(og_image.get('content'))

            # Try Twitter Card
            twitter_image = soup.find('meta', attrs={'name': 'twitter:image'})
            if twitter_image and twitter_image.get('content'):
                fallback_candidates.append(twitter_image.get('content'))

            # Try fallbacks
            for candidate in fallback_candidates:
                urls_to_try = [candidate, unquote(candidate)]
                for url_variant in urls_to_try:
                    try:
                        response = requests.head(url_variant, timeout=5, allow_redirects=True)
                        if response.status_code == 200:
                            image_url = url_variant
                            print(f"FALLBACK: Using meta image: {url_variant}")
                            break
                    except:
                        continue
                if image_url:
                    break

        # Extract date
        date = None
        # Try article:published_time
        og_date = soup.find('meta', property='article:published_time')
        if og_date:
            date = og_date.get('content')
        # Try time tag
        if not date:
            time_tag = soup.find('time')
            if time_tag:
                date = time_tag.get('datetime') or time_tag.get_text(strip=True)

        return {
            'title': title or 'Pealkiri puudub',
            'description': description or '',
            'image_url': image_url,
            'date': date,
            'source_url': url
        }

    except requests.RequestException as e:
        raise Exception(f"Viga veebilehe laadimisel: {str(e)}")
    except Exception as e:
        raise Exception(f"Viga sisu ekstraktimisel: {str(e)}")


def remove_white_background(img):
    """Remove white background from image."""
    try:
        # Convert to RGBA if needed
        if img.mode != 'RGBA':
            img = img.convert('RGBA')

        # Convert to numpy array
        data = np.array(img)

        # Get RGB channels
        r, g, b, a = data[:,:,0], data[:,:,1], data[:,:,2], data[:,:,3]

        # Define white color (with tolerance)
        white_threshold = 240  # Pixels with RGB > 240 are considered white

        # Create mask for white pixels (all channels > threshold)
        white_mask = (r > white_threshold) & (g > white_threshold) & (b > white_threshold)

        # Set alpha to 0 for white pixels
        data[:,:,3] = np.where(white_mask, 0, a)

        # Convert back to PIL Image
        return Image.fromarray(data)
    except Exception as e:
        print(f"Hoiatus: Tausta eemaldamine ebaonnestus: {str(e)}")
        return img


def download_image(url):
    """Download image from URL and return PIL Image object with background removed."""
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        img = Image.open(BytesIO(response.content))

        # Convert to RGBA for transparency support
        if img.mode != 'RGBA':
            img = img.convert('RGBA')

        # Remove white background
        print("Eemaldan valge tausta...")
        img = remove_white_background(img)
        print("Taust eemaldatud!")

        return img
    except Exception as e:
        print(f"Hoiatus: Pildi laadimine ebaonnestus: {str(e)}")
        return None


def wrap_text(text, font, max_width):
    """Wrap text to fit within max_width."""
    words = text.split()
    lines = []
    current_line = []

    for word in words:
        test_line = ' '.join(current_line + [word])
        bbox = font.getbbox(test_line)
        width = bbox[2] - bbox[0]

        if width <= max_width:
            current_line.append(word)
        else:
            if current_line:
                lines.append(' '.join(current_line))
                current_line = [word]
            else:
                # Word is too long, force it
                lines.append(word)

    if current_line:
        lines.append(' '.join(current_line))

    return lines


def generate_facebook_image(article_data, output_path):
    """Generate Facebook post image with article data - image.png style."""

    # Create base image with transparent background
    width = DESIGN['width']
    height = DESIGN['height']

    # Start with transparent background
    img = Image.new('RGBA', (width, height), (0, 0, 0, 0))  # Fully transparent
    draw = ImageDraw.Draw(img)

    # Try to load fonts - prioritize Roboto (jaegel.ee font)
    try:
        # Try Roboto first (jaegel.ee font)
        title_font = ImageFont.truetype('C:\\Windows\\Fonts\\Roboto-Bold.ttf', 80)
        url_font = ImageFont.truetype('C:\\Windows\\Fonts\\Roboto-Regular.ttf', 28)
    except:
        try:
            # Fallback to Arial Bold
            title_font = ImageFont.truetype('arialbd.ttf', 80)
            url_font = ImageFont.truetype('arial.ttf', 28)
        except:
            title_font = ImageFont.load_default()
            url_font = ImageFont.load_default()

    # Colors from jaegel.ee
    jaegel_orange = (246, 141, 64, 255)  # #F68D40 - jaegel.ee accent color
    red = (255, 0, 0, 255)  # Red for title text
    white = (255, 255, 255, 255)

    # STEP 1: Draw orange diagonal triangle (bottom left) - jaegel.ee style
    triangle_points = [
        (0, height),           # Bottom left
        (0, height - 350),     # Top left (larger)
        (450, height)          # Bottom right (wider)
    ]
    draw.polygon(triangle_points, fill=jaegel_orange)

    # STEP 2: Add product image (right side, large)
    article_image = None
    if article_data['image_url']:
        article_image = download_image(article_data['image_url'])

    if article_image:
        try:
            # Ensure RGBA mode
            if article_image.mode != 'RGBA':
                article_image = article_image.convert('RGBA')

            # Make image VERY LARGE - 520px height, positioned right/center
            img_height = 520
            aspect_ratio = article_image.width / article_image.height
            new_width = int(img_height * aspect_ratio)
            new_height = img_height

            # Resize
            article_image = article_image.resize((new_width, new_height), Image.Resampling.LANCZOS)

            # Position: right side, vertically centered
            img_x = width - new_width - 30  # 30px from right edge (closer)
            img_y = (height - new_height) // 2 + 10  # Nearly centered

            # Paste image
            img.paste(article_image, (img_x, img_y), article_image)

        except Exception as e:
            print(f"Hoiatus: Pildi tootlemine ebaonnestus: {str(e)}")

    # STEP 3: Add title (top left, jaegel.ee style: orange-white-orange)
    title = article_data['title'].upper()  # Make uppercase for impact

    # Split title into 3 parts (roughly equal)
    words = title.split()
    third = len(words) // 3

    if third == 0:
        third = 1

    line1 = ' '.join(words[:third]) if words[:third] else ''
    line2 = ' '.join(words[third:third*2]) if words[third:third*2] else ''
    line3 = ' '.join(words[third*2:]) if words[third*2:] else ''

    # If we don't have 3 lines, redistribute
    if not line3:
        line3 = line2
        line2 = line1
        line1 = ' '.join(words[:1])

    # Draw title lines with alternating colors - RED-WHITE-RED style
    title_x = 60
    title_y = 50
    line_height = 90

    # Line 1 - RED
    if line1:
        draw.text((title_x, title_y), line1, font=title_font, fill=red)
        title_y += line_height

    # Line 2 - WHITE
    if line2:
        draw.text((title_x, title_y), line2, font=title_font, fill=white)
        title_y += line_height

    # Line 3 - RED
    if line3:
        draw.text((title_x, title_y), line3, font=title_font, fill=red)

    # STEP 4: Add URL on orange triangle (bottom left)
    url_text = "www.jaegel.ee"
    url_x = 40
    url_y = height - 60
    draw.text((url_x, url_y), url_text, font=url_font, fill=white)

    # STEP 5: Add jaegel logo (bottom right)
    try:
        logo_url = "https://files2.machineric.com/clients/jaegel/services/client-web/full-website/navbar-header-logo/JAEGELLOGO%20(dark%20bg).jpg"
        logo_response = requests.get(logo_url, timeout=10)
        if logo_response.status_code == 200:
            logo_img = Image.open(BytesIO(logo_response.content))
            if logo_img.mode != 'RGBA':
                logo_img = logo_img.convert('RGBA')

            # Resize logo (height 45px - slightly larger)
            logo_height = 45
            logo_aspect = logo_img.width / logo_img.height
            logo_width = int(logo_height * logo_aspect)
            logo_img = logo_img.resize((logo_width, logo_height), Image.Resampling.LANCZOS)

            # Position logo bottom right
            logo_x = width - logo_width - 45
            logo_y = height - logo_height - 40

            # Paste logo
            img.paste(logo_img, (logo_x, logo_y), logo_img)
    except Exception as e:
        print(f"Hoiatus: Logo laadimine ebaonnestus: {str(e)}")
        # Fallback: Draw JAEGEL text with Roboto font
        branding_text = "JAEGEL"
        draw.text(
            (width - 150, height - 65),
            branding_text,
            font=url_font,
            fill=jaegel_orange
        )

    # Save image
    img.save(output_path, 'PNG', quality=95)
    return output_path


def main():
    parser = argparse.ArgumentParser(
        description='Genereeri Facebook postituse pilt veebilehe URL-ist'
    )
    parser.add_argument(
        '--url',
        required=True,
        help='Veebilehe URL, millest postitus luua'
    )
    parser.add_argument(
        '--output',
        help='Väljundi faili nimi (vaikimisi: output/facebook_post_[timestamp].png)'
    )

    args = parser.parse_args()

    try:
        # Create output directory
        output_dir = Path('output')
        output_dir.mkdir(exist_ok=True)

        # Extract article data
        print("Laen ja analuusin veebilehte...")
        article_data = extract_article_data(args.url)

        print(f"Leitud: {article_data['title'][:50]}...")

        # Generate output filename
        if args.output:
            output_path = Path(args.output)
        else:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            output_path = output_dir / f'facebook_post_{timestamp}.png'

        # Generate image
        print("Genereerin pilti...")
        generate_facebook_image(article_data, output_path)

        print(f"Postitus genereeritud edukalt: {output_path}")

        return 0

    except KeyboardInterrupt:
        print("\nKatkestatud kasutaja poolt")
        return 1
    except Exception as e:
        print(f"Viga: {str(e)}", file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
