#!/usr/bin/env python3
"""Best-effort public-page code discovery. Third-party finds are unverified."""
import json, re, os
from datetime import datetime, timezone
from urllib.request import Request, urlopen
from html import unescape
from pathlib import Path

SOURCES = [
    ("Mr. Believer Hub", "https://mrbelieverhub.com/fcmobile-redeem-codes"),
    ("EA FC Mobile", "https://www.ea.com/games/ea-sports-fc/fc-mobile"),
]
OUT = Path("codes.json")
CODE_RE = re.compile(r"\b[A-Z0-9]{6,20}\b")
# Exclude common non-code labels and generic web terms.
EXCLUDE = {"REDEEM","MOBILE","REWARDS","REWARD","ACCOUNT","OFFICIAL","ACTIVE","EXPIRED","YOUTUBE","GOOGLE","ANDROID","DOWNLOAD","EAFCMOBILE","CRYPTOGHOST","BELIEVER","LATEST","WORKING","FOLLOW","SUBSCRIBE","HTTPS","HTTP","DOCTYPE","SCRIPT","STYLE","CONTENT","SEARCH","SOURCE","PLAYER","PLAYERS","UPDATE","UPDATES","JANUARY","FEBRUARY","MARCH","APRIL","MAY","JUNE","JULY","AUGUST","SEPTEMBER","OCTOBER","NOVEMBER","DECEMBER","FCMOBILE"}

def fetch(url):
    req=Request(url,headers={"User-Agent":"Mozilla/5.0 (compatible; CryptoGhostCodeTracker/1.0)"})
    with urlopen(req,timeout=20) as r:
        return r.read().decode("utf-8","ignore")

def clean_html(s):
    s=re.sub(r"(?is)<(script|style|noscript).*?>.*?</\1>"," ",s)
    s=re.sub(r"(?s)<[^>]+>"," ",s)
    return re.sub(r"\s+"," ",unescape(s))

def main():
    found={}
    for name,url in SOURCES:
        try:
            text=clean_html(fetch(url))
            # Only retain code-like uppercase alphanumeric tokens containing a digit.
            for token in CODE_RE.findall(text.upper()):
                if not any(ch.isdigit() for ch in token) or token in EXCLUDE or len(token)<6:
                    continue
                found.setdefault(token,{"code":token,"reward":"Not confirmed by source parser","date_added":datetime.now(timezone.utc).date().isoformat(),"source_name":name,"source_url":url,"verification":"unverified"})
        except Exception as e:
            print(f"Could not scan {url}: {e}")
    old={}
    if OUT.exists():
        try:
            old={x["code"]:x for x in json.loads(OUT.read_text()).get("codes",[])}
        except Exception:
            pass
    # Preserve existing records; add newly discovered candidates. Do not guess expiry or claim validity.
    old.update(found)
    payload={"last_scan":datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),"codes":list(old.values()),"expired":[],"note":"Automatically discovered candidates are unverified. Test only at the official EA portal."}
    OUT.write_text(json.dumps(payload,indent=2),encoding="utf-8")
    print(f"Saved {len(payload['codes'])} candidate code(s).")

if __name__=="__main__": main()
