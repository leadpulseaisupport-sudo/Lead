import re
import requests
import streamlit as st
from concurrent.futures import ThreadPoolExecutor
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
from openai import OpenAI

JUNK_D = ("reddit.com", "instagram.com", "facebook.com", "houzz.com", "justdial.com", "sulekha.com", "yelp.com", "linkedin.com", "youtube.com", "clutch.co", "goodfirms.co", "indiamart.com", "tradeindia.com", "urbancompany.com", "quora.com", "wedmegood.com", "architecturaldigest.in", "homify.in")

def clean_domain(url):
    return urlparse(url.lower()).netloc.replace("www.", "").strip()

def is_auth(title, url, query=""):
    t_low = title.lower().strip()
    u_low = url.lower()
    if not u_low.startswith("http") or any(d in u_low for d in JUNK_D):
        return False
    if any(t_low.startswith(w) for w in ("top ", "best ", "find ", "hire ", "compare ", "list of")):
        return False
    if any(w in t_low for w in ("list of", "directory", "near me", "top 10", "best 10", "top 15", "best 15")):
        return False
    clean_nm = re.sub(r"\b(in|at|near)\b", "", re.split(r"[\|\-\:\—]", t_low).pop(0)).strip()
    clean_q = re.sub(r"\b(in|at|near)\b", "", query.lower()).strip()
    if clean_nm and clean_q and " ".join(clean_nm.split()) == " ".join(clean_q.split()):
        return False
    return True

def get_mail(base_url, soup):
    pat = r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}"
    bad = (".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp", ".js", ".css", "wixpress.com", "sentry.io", "example.com")
    hits = [e for e in set(re.findall(pat, str(soup))) if not any(e.lower().endswith(x) for x in bad)]
    if hits:
        return hits.pop()
    for a in soup.find_all("a", href=True):
        if "contact" in a["href"].lower():
            try:
                r = requests.get(urljoin(base_url, a["href"]), headers={"User-Agent": "Mozilla/5.0"}, timeout=3)
                sub = [e for e in set(re.findall(pat, r.text)) if not any(e.lower().endswith(x) for x in bad)]
                if sub:
                    return sub.pop()
            except Exception:
                pass
            break
    return ""

def fetch_leads(query, count, sender_name, sender_role, offer, tone, or_key, srp_key):
    hdr = {"X-API-KEY": srp_key.strip(), "Content-Type": "application/json"}
    res, seen_dom, seen_nm = [], set(), set()
    queries = [
        ("places", {"q": query, "num": 20}),
        ("search", {"q": query, "num": 20, "page": 1}),
        ("search", {"q": query, "num": 20, "page": 2}),
        ("search", {"q": f"{query} official website", "num": 20, "page": 1}),
        ("search", {"q": query, "num": 20, "page": 3}),
    ]

    for ep, body in queries:
        if len(res) >= count:
            break
        r = requests.post(f"https://google{chr(46)}serper{chr(46)}dev/{ep}", headers=hdr, json=body, timeout=6)
        if r.status_code != 200:
            if ep == "search" and not res:
                st.error(f"Serper API Error ({r.status_code}): {r.text}")
                return []
            continue
        d = r.json()
        for x in d.get("places", []) + d.get("organic", []):
            link = x.get("website") or x.get("link") or ""
            title = x.get("title") or "Company"
            dom = clean_domain(link)
            nm_key = re.sub(r"[^a-z0-9]", "", re.split(r"[\|\-\:\—]", title.lower()).pop(0))
            if dom and dom not in seen_dom and nm_key not in seen_nm and is_auth(title, link, query):
                seen_dom.add(dom)
                if nm_key:
                    seen_nm.add(nm_key)
                res.append({"title": title, "link": link, "snippet": x.get("snippet") or x.get("address") or ""})
            if len(res) >= count:
                break

    if not res:
        return []

    ai = OpenAI(base_url=f"https://openrouter{chr(46)}ai/api/v1", api_key=or_key.strip())

    def process_one(it):
        nm = re.split(r"[\|\-\:\—]", it["title"]).pop(0).strip()
        u, txt, em = it["link"], it["snippet"], ""
        try:
            soup = BeautifulSoup(requests.get(u, headers={"User-Agent": "Mozilla/5.0"}, timeout=3.5).text, "html.parser")
            em = get_mail(u, soup)
            ct = " ".join(soup.get_text().split())[:1500]
            if len(ct) > 100:
                txt = ct
        except Exception:
            pass
        p = f"Write a natural, human 3-paragraph cold email (120 words) signed by {sender_name} ({sender_role}) offering {offer}, addressed to {nm}. Tone: {tone}. Website context: {txt}. Turn brief keywords into smooth sentences. Line 1 MUST be: Subject: <short natural subject>. Line 2 blank. Paragraph 1: genuine observation about {nm}. Paragraph 2: how we help with {offer}. Paragraph 3: relaxed closing question + sign-off from {sender_name}."
        try:
            raw = ai.chat.completions.create(model="openai/gpt-4o-mini", temperature=0.7, timeout=10, messages=[{"role": "user", "content": p}]).choices.pop(0).message.content.strip()
            pts = raw.split("\n", 1)
            first = pts.pop(0)
            sb = first.replace("Subject:", "").replace("subject:", "").strip() if first.lower().startswith("subject:") else f"Quick thought for {nm}"
            bd = pts.pop(0).strip() if pts and first.lower().startswith("subject:") else raw
        except Exception:
            sb = f"Quick question for {nm}"
            bd = f"Hi {nm} team,\n\nI came across your website while looking into businesses in your space and really appreciated the work you do.\n\nI'm {sender_name}, reaching out from {sender_role}. We help teams like yours with {offer.lower()} so your day-to-day operations stay smooth and reliable.\n\nWould you be open to a quick chat this week to see if this could be helpful for {nm}?\n\nBest,\n{sender_name}"
        return {"business": nm, "website": u, "email": em, "subject": sb, "body": bd, "sent": False}

    with ThreadPoolExecutor(max_workers=5) as ex:
        return list(ex.map(process_one, res))