"""Collect source illustrations and prepare bounded, local JPEG assets for rendering."""
import hashlib
import io
import re
import time
import urllib.parse
import urllib.request
import warnings
from pathlib import Path

from bs4 import BeautifulSoup

MAX_CANDIDATES = 12
MAX_DOWNLOADS = 4
MAX_IMAGE_BYTES = 6_000_000


def candidate(url, base, caption='', paragraph=''):
    url = urllib.parse.urljoin(base, (url or '').strip()).split('#')[0]
    parts = urllib.parse.urlsplit(url)
    if parts.scheme != 'https' or not parts.hostname or parts.username or parts.password:
        return None
    if re.search(r'\.(svg|gif|ico)(?:$|\?)|shields\.io|badge|tracking|pixel', url, re.I):
        return None
    # GitHub blob links are HTML, while raw links can be downloaded as images.
    if parts.hostname == 'github.com' and '/blob/' in parts.path:
        url = 'https://raw.githubusercontent.com' + parts.path.replace('/blob/', '/', 1)
    return {'url': url, 'caption': re.sub(r'\s+', ' ', str(caption)).strip()[:240],
            'paragraph': paragraph}


def html_images(soup, body, base):
    result = []
    for image in body.select('img'):
        if image.find_parent(['aside', 'nav', 'footer']) or image.find_parent(class_=re.compile(r'related|advert|recommend', re.I)):
            continue
        if any(str(image.get(k, '')).isdigit() and int(image[k]) < 100 for k in ('width', 'height')):
            continue
        parent = image.find_parent(['figure', 'p', 'div'])
        caption = image.get('alt', '')
        if parent:
            figcaption = parent.find('figcaption')
            if figcaption:
                caption += ' ' + figcaption.get_text(' ', strip=True)
        near = image.find_next(['p', 'h2', 'h3'])
        paragraph = re.sub(r'\s+', ' ', near.get_text(' ', strip=True)).strip() if near else ''
        raw = image.get('data-original') or image.get('data-src') or image.get('src')
        item = candidate(raw, base, caption, paragraph)
        if item:
            result.append(item)
    for meta in soup.select('meta[property="og:image"], meta[name="twitter:image"]'):
        item = candidate(meta.get('content'), base, 'Ảnh đại diện nguồn')
        if item:
            result.append(item)
    unique = {item['url']: item for item in reversed(result)}
    return list(reversed(list(unique.values())))[:MAX_CANDIDATES]


def markdown_images(markdown, base):
    images = []
    for alt, url in re.findall(r'!\[([^\]]*)\]\(\s*(<[^>]+>|[^\s)]+)(?:\s+[^)]*)?\)', markdown):
        item = candidate(url.strip('<>'), base, alt)
        if item:
            images.append(item)
    soup = BeautifulSoup(markdown, 'html.parser')
    images += html_images(soup, soup, base)
    return list({item['url']: item for item in images}.values())[:MAX_CANDIDATES]


def download_image(url, destination):
    from PIL import Image, ImageOps
    from prepare_content import validate_url, PublicRedirects
    validate_url(url)
    opener = urllib.request.build_opener(PublicRedirects())
    request = urllib.request.Request(url, headers={'User-Agent': 'VideoStudio/1.0', 'Accept': 'image/*'})
    with opener.open(request, timeout=6) as response:
        validate_url(response.url)
        mime = response.headers.get('Content-Type', '').split(';')[0].lower()
        if mime not in ('image/jpeg', 'image/png', 'image/webp'):
            raise ValueError('Unsupported source image type')
        data = response.read(MAX_IMAGE_BYTES + 1)
    if len(data) > MAX_IMAGE_BYTES:
        raise ValueError('Source image exceeds size limit')
    with warnings.catch_warnings():
        warnings.simplefilter('error', Image.DecompressionBombWarning)
        with Image.open(io.BytesIO(data)) as opened:
            if opened.format not in ('JPEG', 'PNG', 'WEBP'):
                raise ValueError('Unsupported image encoding')
            width, height = opened.size
            if width < 400 or height < 220 or width * height < 250_000 or width * height > 25_000_000:
                raise ValueError('Source image dimensions unsuitable')
            image = ImageOps.exif_transpose(opened).convert('RGBA')
            image.thumbnail((1600, 1600))
            background = Image.new('RGB', image.size, 'white')
            background.paste(image, mask=image.getchannel('A'))
            background.save(destination, 'JPEG', quality=88, optimize=True)
    return hashlib.sha256(data).hexdigest()


def terms(text):
    return set(re.findall(r'[^\W_]{3,}', text.lower()))


def attach_images(story, sources, output, downloader=None):
    """Keep image attribution tied to a cited source, without another AI request."""
    downloader = downloader or download_image
    folder = Path(output) / 'images'
    folder.mkdir(parents=True, exist_ok=True)
    assets, seen_urls, seen_content = [], set(), set()
    deadline = time.monotonic() + 36
    attempts = 0
    for source in sources:
        for image in source.get('images', []):
            if len(assets) >= MAX_DOWNLOADS or attempts >= 8 or time.monotonic() >= deadline:
                break
            if image['url'] in seen_urls:
                continue
            attempts += 1
            seen_urls.add(image['url'])
            name = 'source-' + str(len(assets)) + '.jpg'
            target = folder / name
            try:
                digest = downloader(image['url'], target)
                if digest in seen_content:
                    target.unlink(missing_ok=True)
                    continue
                seen_content.add(digest)
                assets.append({'path': 'images/' + name, 'url': image['url'],
                               'sourceId': source['id'], 'sourceUrl': source['url'],
                               'caption': image.get('caption', ''), 'paragraph': image.get('paragraph', '')})
            except Exception:
                # A blocked/deleted/invalid illustration must not prevent a video.
                target.unlink(missing_ok=True)
    used = {}
    for scene in story['scenes']:
        scene.pop('image', None)  # Never trust an image path from supplied storyboard JSON.
        cited = {ref.split(':')[0] for ref in scene.get('source_refs', [])}
        eligible = [a for a in assets if a['sourceId'] in cited]
        if not eligible:
            continue
        words = terms(scene.get('title', '') + ' ' + scene.get('text', ''))
        image = max(eligible, key=lambda a: (len(words & terms(a['caption'] + ' ' + a['paragraph'])), -used.get(a['path'], 0)))
        used[image['path']] = used.get(image['path'], 0) + 1
        scene['image'] = {k: image[k] for k in ('path', 'url', 'sourceId', 'sourceUrl', 'caption')}
    return {'downloaded': len(assets), 'attempted': attempts,
            'illustrated_scenes': sum(bool(s.get('image')) for s in story['scenes'])}
