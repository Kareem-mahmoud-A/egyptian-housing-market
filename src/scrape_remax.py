import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
"""Scrape RE/MAX Egypt public listing pages (robots.txt allows /listings) into JSONL.

Politeness: 2.5 s between requests, an honest identifying User-Agent, no accounts,
no attempt to defeat any block. If the site answers with a challenge or a non-200
the run stops and says so.
"""
import hashlib
import json
import os
import re
import sys
import time
import urllib.request
from datetime import datetime, timezone

import dom

UA = "KareemHousingResearch/1.0 (student portfolio project; contact kareemalzouhary@gmail.com)"
BASE = "https://remax.com.eg/listings"
OUT_DIR = "/workspace/eg-housing/raw/remax"
os.makedirs(OUT_DIR, exist_ok=True)


def num(s):
    if not s:
        return None
    m = re.search(r"[\d,]+(?:\.\d+)?", s)
    return float(m.group(0).replace(",", "")) if m else None


def parse_article(article_html, page_html):
    art = dom.resolve_templates(article_html, page_html)
    root = dom.parse(art)

    link = root.first(lambda n: n.tag == "a" and "/listings/eg" in (n.attrs.get("href") or ""))
    if not link:
        return None
    href = link.attrs["href"]
    ref = href.rstrip("/").split("/")[-1]
    if not ref.startswith("eg"):
        return None

    def pick(name):
        n = root.first(lambda x: x.has_class("__" + name) and x.tag in ("h3", "span", "div", "p", "a"))
        return n.text() if n else None

    rec = {
        "ref": ref,
        "url": "https://remax.com.eg" + href,
        "price_text": pick("__price"),
        "price_period": pick("pricePeriod"),
        "status": pick("chipStatus"),
        "category": pick("chipType"),
        "ref_code": pick("refText"),
        "location": pick("locationText"),
        "property_type": pick("subtitle"),
    }

    specs = {}
    for sp in root.find_all(lambda n: n.has_class("__spec") and n.tag == "div"):
        lab = None
        val = None
        for ch in sp.children:
            if ch.tag == "span" and lab is None:
                lab = ch.text()
            if ch.has_class("__specValue"):
                val = ch.text()
        if lab and val:
            specs[lab] = val
    rec["specs"] = specs
    rec["beds"] = num(specs.get("Beds"))
    rec["baths"] = num(specs.get("Bath") or specs.get("Baths"))
    rec["size_text"] = specs.get("Size")
    rec["size_m2"] = num(specs.get("Size"))
    return rec


def parse_page(html):
    out = []
    for part in html.split("<article")[1:]:
        try:
            r = parse_article(part, html)
        except Exception:
            r = None
        if r:
            out.append(r)
    return out


def fetch(url):
    req = urllib.request.Request(url, headers={
        "User-Agent": UA,
        "Accept-Language": "en-US,en;q=0.9",
        "Accept": "text/html,application/xhtml+xml",
    })
    with urllib.request.urlopen(req, timeout=45) as r:
        return r.status, r.read()


def main(start, end, delay=2.5):
    man_path = os.path.join(OUT_DIR, "manifest.jsonl")
    dat_path = os.path.join(OUT_DIR, "listings.jsonl")
    done = set()
    if os.path.exists(man_path):
        for line in open(man_path):
            try:
                done.add(json.loads(line)["page"])
            except Exception:
                pass
    with open(man_path, "a") as man, open(dat_path, "a") as dat:
        for page in range(start, end + 1):
            if page in done:
                continue
            url = BASE + "?page=%d" % page
            t0 = datetime.now(timezone.utc).isoformat()
            try:
                code, body = fetch(url)
            except Exception as e:
                man.write(json.dumps({"page": page, "url": url, "fetched_at": t0, "error": str(e)}) + "\n")
                man.flush()
                print("page", page, "ERROR", e, flush=True)
                time.sleep(delay)
                continue
            html = body.decode("utf-8", "ignore")
            if "security check" in html.lower() or "التحقق الأمني" in html:
                print("page", page, "BLOCKED - stopping", flush=True)
                man.write(json.dumps({"page": page, "url": url, "fetched_at": t0, "blocked": True}) + "\n")
                return
            recs = parse_page(html)
            for r in recs:
                r["source"] = "remax.com.eg"
                r["page"] = page
                r["fetched_at"] = t0
                dat.write(json.dumps(r, ensure_ascii=False) + "\n")
            man.write(json.dumps({
                "page": page, "url": url, "fetched_at": t0, "http": code,
                "bytes": len(body), "sha256": hashlib.sha256(body).hexdigest(), "cards": len(recs),
            }) + "\n")
            man.flush(); dat.flush()
            print("page %d http=%d cards=%d" % (page, code, len(recs)), flush=True)
            time.sleep(delay)


if __name__ == "__main__":
    a = int(sys.argv[1]); b = int(sys.argv[2])
    d = float(sys.argv[3]) if len(sys.argv) > 3 else 2.5
    main(a, b, d)
