import json
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

root = Path(__file__).resolve().parent
server = subprocess.Popen([sys.executable, 'server.py'], cwd=root, env={**__import__('os').environ, 'PORT': '8011'}, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
try:
    time.sleep(0.8)
    with urllib.request.urlopen('http://127.0.0.1:8011/api/v1/textbook-link?subject=math&grade=senior-3') as response:
        payload = json.load(response)
        print('link_status', response.status, 'url', payload.get('url'))
    with urllib.request.urlopen('http://127.0.0.1:8011' + payload['url']) as response:
        chunk = response.read(5)
        print('pdf_status', response.status, 'content_type', response.headers.get('Content-Type'), 'magic', chunk)
finally:
    server.terminate()
    server.wait(timeout=5)
    print('server_stderr', server.stderr.read().decode('utf-8', errors='replace'))
