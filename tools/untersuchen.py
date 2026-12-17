"""Temporär: JOIN-Seitenstruktur und GetYourGuide-Bewerbungssystem untersuchen."""
import json, re, sys
from pathlib import Path
import requests
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from jobalarm import http  # noqa
from tools.check_sources import detect  # noqa

H = {"User-Agent": http.BROWSER_UA, "Accept": "text/html,application/json"}
out = []
def p(s=""): print(s, flush=True); out.append(str(s))

for slug in ("simpleclub", "gameduell"):
    url = f"https://join.com/companies/{slug}"
    r = requests.get(url, headers=H, timeout=20)
    p(f"## JOIN {slug}: HTTP {r.status_code}, {len(r.text)} Zeichen, final {r.url}")
    t = r.text
    p(f"- __NEXT_DATA__: {'__NEXT_DATA__' in t}; self.__next_f: {t.count('self.__next_f.push')}; ld+json: {t.count('application/ld+json')}")
    links = sorted(set(re.findall(rf'/companies/{slug}/(\d+[A-Za-z0-9-]*)', t)))
    p(f"- Job-Links: {len(links)} {links[:8]}")
    for m in re.finditer(r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>', t, re.S):
        p("- ld+json: " + m.group(1)[:600])
    for pat in (r'"title":"([^"]{5,120})"', r'\\"title\\":\\"([^"\\]{5,120})'):
        p(f"- titles {pat[:14]}: {re.findall(pat, t)[:10]}")
    i = t.find('idParam')
    p("- idParam-Kontext: " + (t[max(0,i-400):i+400].replace('\n',' ') if i >= 0 else "kein idParam"))
    for api in (f"https://join.com/api/public/companies/{slug}/jobs", f"https://join.com/api/companies/{slug}/jobs?page=1"):
        try:
            a = requests.get(api, headers=H, timeout=15)
            p(f"- {api}: HTTP {a.status_code} {a.headers.get('content-type')} {a.text[:300]!r}")
        except Exception as e:
            p(f"- {api}: {e}")

p("## GetYourGuide")
for url in ("https://careers.getyourguide.com", "https://careers.getyourguide.com/jobs", "https://www.getyourguide.com/careers"):
    try:
        r = requests.get(url, headers=H, timeout=20)
        d, o = detect(r.text)
        p(f"- {url}: HTTP {r.status_code} → {r.url}; erkannt {d}; andere {o}")
        p("  Links: " + str(sorted(set(re.findall(r'https?://[^"\'\s<>]*(?:greenhouse|lever|ashby|personio|workday|smartrecruiters|recruitee|workable|teamtailor|join\.com|pinpoint|gem\.com|rippling)[^"\'\s<>]*', r.text)))[:12]))
    except Exception as e:
        p(f"- {url}: {e}")
for u in ("https://boards-api.eu.greenhouse.io/v1/boards/getyourguide/jobs", "https://api.ashbyhq.com/posting-api/job-board/getyourguide",
          "https://api.lever.co/v0/postings/getyourguide?mode=json", "https://api.eu.lever.co/v0/postings/getyourguide?mode=json",
          "https://api.smartrecruiters.com/v1/companies/GetYourGuide/postings", "https://getyourguide.teamtailor.com/jobs.rss"):
    try:
        r = requests.get(u, headers=H, timeout=15)
        p(f"- {u}: HTTP {r.status_code} {r.text[:200]!r}")
    except Exception as e:
        p(f"- {u}: {e}")
Path(__file__).with_name("untersuchung.md").write_text("\n".join(out) + "\n", encoding="utf-8")
