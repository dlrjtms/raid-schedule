"""Copy the game into the APK and bundle its web fonts so it runs with no internet.
Run from the repo root: python3 boxing-android/bundle_assets.py"""
import os, re, shutil, urllib.request
SRC = 'boxing'
DST = 'boxing-android/app/src/main/assets'
os.makedirs(DST, exist_ok=True)
html = open(os.path.join(SRC, 'index.html'), encoding='utf-8').read()
for f in ('icon-192.png', 'icon-512.png', 'manifest.webmanifest'):
    if os.path.exists(os.path.join(SRC, f)):
        shutil.copy(os.path.join(SRC, f), DST)
# the APK has no service worker to cache things, so drop the registration
html = re.sub(r"navigator\.serviceWorker\.register\([^)]*\)", "Promise.resolve()", html)
m = re.search(r'<link rel="stylesheet" href="(https://fonts\.googleapis\.com/css2[^"]+)">', html)
if m:
    try:
        UA = 'Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Mobile Safari/537.36'
        req = urllib.request.Request(m.group(1).replace('&amp;', '&'), headers={'User-Agent': UA})
        css = urllib.request.urlopen(req, timeout=60).read().decode()
        os.makedirs(os.path.join(DST, 'fonts'), exist_ok=True)
        n = 0
        def grab(mm):
            global n
            url = mm.group(1); n += 1
            name = 'f%04d.woff2' % n
            data = urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': UA}), timeout=60).read()
            open(os.path.join(DST, 'fonts', name), 'wb').write(data)
            return 'url(fonts/%s)' % name
        css = re.sub(r'url\((https://[^)]+)\)', grab, css)
        open(os.path.join(DST, 'fonts.css'), 'w', encoding='utf-8').write(css)
        html = html.replace(m.group(0), '<link rel="stylesheet" href="fonts.css">')
        html = html.replace('<link rel="preconnect" href="https://fonts.googleapis.com">', '')
        print('bundled', n, 'font files')
    except Exception as e:
        print('font bundling skipped:', e)
open(os.path.join(DST, 'index.html'), 'w', encoding='utf-8').write(html)
ver = re.search(r"const APP_VER='([^']+)'", html)
print('APP_VER', ver.group(1) if ver else '?')
with open(os.environ.get('GITHUB_ENV', os.devnull), 'a') as e:
    e.write('APP_VER=%s\n' % (ver.group(1) if ver else 'dev'))
