"""Fetch the public demo catalogue photographs and redistributable font files."""
from pathlib import Path
import json
import re
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / 'frontend/public/assets'
DEST.mkdir(parents=True, exist_ok=True)
PHOTOS = {
    'shirt.jpg': 'photo-1598033129183-c4f50c736f10',
    'cotton.jpg': 'photo-1602810318383-e386cc2a3ccf',
    'trousers.jpg': 'photo-1624378439575-d8705ad7ae80',
    'dress.jpg': 'photo-1595777457583-95e059d581b8',
    'cardigan.jpg': 'photo-1434389677669-e08b4cac3105',
    'tee.jpg': 'photo-1521572163474-6864f9cf17ab',
    'jeans.jpg': 'photo-1542272604-787c3835535d',
    'scarf.jpg': 'photo-1706901801996-8a82f379d6b9',
    'collection.jpg': 'photo-1445205170230-053b83016050',
}
manifest = {}
for name, photo in PHOTOS.items():
    url = f'https://images.unsplash.com/{photo}?auto=format&fit=crop&w=1000&q=85'
    try:
        urllib.request.urlretrieve(url, DEST / name)
        manifest[name] = {'source': url, 'provider': 'Unsplash', 'usage': 'Synthetic demo catalogue illustration, not evidence of actual merchandise.'}
        print(name, (DEST / name).stat().st_size)
    except Exception as exc:
        print(name, type(exc).__name__)
for family, slug in [('Lora', 'lora'), ('Be Vietnam Pro', 'be-vietnam-pro')]:
    url = 'https://fonts.googleapis.com/css2?family='+family.replace(' ', '+')+':wght@400;500;600;700&display=swap'
    request = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    css = urllib.request.urlopen(request).read().decode()
    replacements = {}
    for i, remote in enumerate(dict.fromkeys(re.findall(r'url\((https://[^)]+)\)', css))):
        filename = f'{slug}-{i}.woff2'
        urllib.request.urlretrieve(remote, DEST / filename)
        replacements[remote] = f'/assets/{filename}'
    for before, after in replacements.items():
        css = css.replace(before, after)
    (DEST / f'{slug}.css').write_text(css, encoding='utf-8')
    license_url = f'https://raw.githubusercontent.com/google/fonts/main/ofl/{family.lower().replace(" ", "")}/OFL.txt'
    urllib.request.urlretrieve(license_url, DEST / f'{slug}-OFL.txt')
    manifest[family] = {'css_source': url, 'license_source': license_url, 'license': 'SIL Open Font License 1.1'}
(DEST / 'provenance.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding='utf-8')
