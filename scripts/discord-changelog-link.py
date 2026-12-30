import json
import os
import pathlib
import re
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

SITE = 'https://emergency-hannover-roadmap.mk-weiss.workers.dev'
API = SITE + '/api/changelogs'
ARTICLE_ID = re.compile(r'\d{4}-\d{2}-\d{2}(?:-[a-z0-9]+(?:-[a-z0-9]+)*)?\Z')
SHA = re.compile(r'[a-f0-9]{40}\Z')


def normalized(text):
    return text.replace('\r\n', '\n').replace('\r', '\n')


def article_payload(article, revision):
    if not ARTICLE_ID.fullmatch(article) or not SHA.fullmatch(revision) or len(article) > 100:
        raise ValueError('Ungültiger Changelog-Pfad oder Commit')
    query = urllib.parse.urlencode({'view': 'changelogs', 'article': article})
    date = article[:10].split('-')
    kind = ('Nachträglicher Tageschangelog' if '-nachtrag' in article else
            'Vorab-Changelog' if '-vorab' in article else
            'Release-Changelog' if '-release' in article else 'Tageschangelog')
    return {'embeds': [{'color': 0xD9344C,
                       'title': f'Neuer Artikel: EMERGENCY Hannover | {kind} · {date[2]}.{date[1]}.{date[0]}',
                       'url': SITE + '/?' + query,
                       'description': 'Der vollständige Changelog ist auf unserer Website verfügbar.',
                       'image': {'url': SITE + '/changelog-banner.webp'}}],
            'allowed_mentions': {'parse': []}}


def wait_for_article(article, revision, expected):
    query = urllib.parse.urlencode({'article': article})
    for attempt in range(1, 16):
        try:
            request = urllib.request.Request(API + '?' + query, headers={'User-Agent': 'EmergencyHannover/1.0'})
            with urllib.request.urlopen(request, timeout=15) as result:
                data = json.load(result)
            if data.get('id') == article and not data.get('archived') and normalized(data.get('markdown', '')) == normalized(expected):
                print(f'Website-Artikel geprüft: {article} ({revision[:8]})')
                return
        except (OSError, ValueError, TypeError):
            pass
        if attempt < 15:
            time.sleep(12)
    raise SystemExit('Website-Artikel konnte nicht verifiziert werden; keine Discord-Nachricht verschickt.')


def publish(path, revision):
    if path.parent != pathlib.Path('daily-changelogs') or path.suffix != '.md':
        raise ValueError('Ungültiger Changelog-Pfad')
    payload = article_payload(path.stem, revision)
    expected = path.read_text(encoding='utf-8')
    if not expected.strip():
        raise ValueError('Leerer Changelog')
    wait_for_article(path.stem, revision, expected)
    webhook = os.environ.get('WEBHOOK', '')
    if not webhook.startswith('https://discord.com/api/webhooks/'):
        raise SystemExit('Fehlender oder ungültiger Discord-Webhook')
    webhook += ('&' if '?' in webhook else '?') + 'wait=true'
    request = urllib.request.Request(webhook, data=json.dumps(payload).encode('utf-8'), headers={'Content-Type': 'application/json', 'User-Agent': 'EmergencyHannover/1.0'}, method='POST')
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            result = json.load(response)
            print('Discord HTTP', response.status, 'message ID:', result.get('id', 'unknown'))
    except urllib.error.HTTPError as error:
        raise SystemExit(f'Discord-Linkversand fehlgeschlagen (HTTP {error.code}); kein automatischer Neuversand.') from None
    except (OSError, ValueError):
        raise SystemExit('Discord-Linkversand unbestätigt; kein automatischer Neuversand.') from None


if __name__ == '__main__':
    if len(sys.argv) < 3:
        raise SystemExit('Usage: discord-changelog-link.py COMMIT FILE...')
    if sys.argv[1] == '--check':
        path = pathlib.Path(sys.argv[2])
        if path.parent != pathlib.Path('daily-changelogs') or path.suffix != '.md' or not ARTICLE_ID.fullmatch(path.stem):
            raise SystemExit('Ungültiger Changelog-Pfad')
        wait_for_article(path.stem, '0'*40, path.read_text(encoding='utf-8'))
        sys.exit(0)
    revision = sys.argv[1]
    for filename in sys.argv[2:]:
        publish(pathlib.Path(filename), revision)
