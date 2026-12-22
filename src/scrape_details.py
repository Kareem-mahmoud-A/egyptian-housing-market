import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
"""Fetch RE/MAX Egypt listing detail pages for a set of refs and extract full listing fields.

Detail pages are the same public site, robots.txt allows /listings/*. One request per
listing, 1 s apart, honest UA, resume-safe.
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
OUT = "/workspace/eg-housing/raw/remax"
os.makedirs(OUT, exist_ok=True)


def fetch(url):
    req = urllib.request.Request(url, headers={
        "User-Agent": UA,
        "Accept-Language": "en-US,en;q=0.9",
        "Accept": "text/html,application/xhtml+xml",
    })
    with urllib.request.urlopen(req, timeout=45) as r:
        return r.status, r.read()


def brace_obj(text, start):
    depth = 0
    in_str = False
    esc = False
    i = start
    while i < len(text):
        ch = text[i]
        if in_str:
            if esc:
                esc = False
            elif ch == "\\":
                esc = True
            elif ch == '"':
                in_str = False
        else:
            if ch == '"':
                in_str = True
            elif ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    return text[start:i + 1]
        i += 1
    return None


def parse_detail(html, ref):
    flat = html.replace('\\"', '"')
    rec = {"ref": ref, "url": "https://remax.com.eg/listings/" + ref}

    # inline brochure object for this listing
    m = re.search(r'"favorite":\{"kind":"listing","ref":"%s"\},\s*"brochure":' % re.escape(ref), flat)
    start = None
    if m:
        start = flat.find("{", m.end())
    if start is None:
        m2 = re.search(r'"brochure":\{"fileName"', flat)
        if m2:
            start = flat.find("{", m2.start() + 5)
    if start is not None:
        obj = brace_obj(flat, start)
        try:
            br = json.loads(obj)
        except Exception:
            br = {}
        rec["title"] = br.get("title")
        rec["location"] = br.get("location")
        rec["price_raw"] = br.get("price")
        rec["currency"] = br.get("currency")
        rec["price_period"] = br.get("pricePeriodKey")
        rec["status_tags"] = [t.get("labelKey") for t in (br.get("zone3Tags") or []) if isinstance(t, dict)]
        rec["paragraphs"] = br.get("paragraphs") or []
        rec["office"] = ((br.get("agent") or {}).get("office"))
        rec["agent"] = ((br.get("agent") or {}).get("name"))

    # main listing specs come first in document order (similar listings follow)
    root = dom.parse(html)
    specs = {}
    for sp in root.find_all(lambda n: n.has_class("__spec") and n.tag == "div"):
        lab = None
        val = None
        for ch in sp.children:
            if ch.tag == "span" and lab is None:
                lab = ch.text()
            if ch.has_class("__specValue"):
                val = ch.text()
        if lab and val and len(val) < 40 and lab not in specs:
            specs[lab] = val
    rec["specs"] = specs
    rec["beds"] = num(specs.get("Beds"))
    rec["baths"] = num(specs.get("Bath") or specs.get("Baths"))
    rec["size_m2"] = num(specs.get("Size"))
    return rec


def num(s):
    if not s:
        return None
    m = re.search(r"[\d,]+(?:\.\d+)?", str(s))
    return float(m.group(0).replace(",", "")) if m else None


def main(refs_path, delay=1.0):
    refs = [l.strip() for l in open(refs_path) if l.strip()]
    man_path = os.path.join(OUT, "detail_manifest.jsonl")
    dat_path = os.path.join(OUT, "details.jsonl")
    done = set()
    if os.path.exists(dat_path):
        for line in open(dat_path):
            try:
                done.add(json.loads(line)["ref"])
            except Exception:
                pass
    with open(man_path, "a") as man, open(dat_path, "a") as dat:
        for ref in refs:
            if ref in done:
                continue
            url = "https://remax.com.eg/listings/" + ref
            t0 = datetime.now(timezone.utc).isoformat()
            try:
                code, body = fetch(url)
            except Exception as e:
                man.write(json.dumps({"ref": ref, "fetched_at": t0, "error": str(e)}) + "\n")
                man.flush()
                print(ref, "ERR", e, flush=True)
                time.sleep(delay)
                continue
            html = body.decode("utf-8", "ignore")
            if "التحقق الأمني" in html or "security check" in html.lower():
                print(ref, "BLOCKED - stopping", flush=True)
                man.write(json.dumps({"ref": ref, "fetched_at": t0, "blocked": True}) + "\n")
                return
            try:
                rec = parse_detail(html, ref)
            except Exception as e:
                rec = {"ref": ref, "error": str(e)}
            rec["fetched_at"] = t0
            dat.write(json.dumps(rec, ensure_ascii=False) + "\n")
            man.write(json.dumps({"ref": ref, "http": code, "bytes": len(body), "fetched_at": t0,
                                  "sha256": hashlib.sha256(body).hexdigest()}) + "\n")
            dat.flush(); man.flush()
            print(ref, code, "size=", rec.get("size_m2"), "price=", rec.get("price_raw"), flush=True)
            time.sleep(delay)


if __name__ == "__main__":
    main(sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 1.0)
