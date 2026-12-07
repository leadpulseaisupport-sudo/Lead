import re
import smtplib
import requests
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from bs4 import BeautifulSoup
from urllib.parse import urljoin
from openai import OpenAI

JUNK_D = ("reddit.com", "instagram.com", "facebook.com", "houzz.com", "justdial.com", "sulekha.com", "yelp.com", "linkedin.com", "youtube.com", "clutch.co", "goodfirms.co", "indiamart.com", "tradeindia.com", "urbancompany.com", "quora.com")
JUNK_W = ("top 10", "top 15", "top 20", "best 10", "best 15", "best 20", "list of", "directory")

def is_auth(title, url):
    return not any(d in url.lower() for d in JUNK_D) and not any(w in title.lower() for w in JUNK_W)

def get_mail(base_url, soup):
    pat = r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}"
    bad = (".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp", ".js", ".css", "wixpress.com", "sentry.io")
    hits = [e for e in set(re.findall(pat, str(soup))) if not any(e.lower().endswith(x) for x in bad)]
    if hits:
        return hits.pop()
    for a in soup.find_all("a", href=True):
        if "contact" in a["href"].lower() or "about" in a["href"].lower():
            try:
                r = requests.get(urljoin(base_url, a["href"]), headers={"User-Agent": "Mozilla/5.0"}, timeout=5)
                sub = [e for e in set(re.findall(pat, r.text)) if not any(e.lower().endswith(x) for x in bad)]
                if sub:
                    return sub.pop()
            except Exception:
                pass
    return ""

def send_mail(snd, pwd, to, sb, bd):
    m = MIMEMultipart()
    m["From"], m["To"], m["Subject"] = snd, to, sb
    m.attach(MIMEText(bd, "plain"))
    with smtplib.SMTP_SSL("smtp." + "gmail.com", 465) as s:
        s.login(snd, pwd)
        s.send_message(m)

def fetch_leads(query, count, offer, or_key, srp_key):
    r = requests.post("https://" + "google.serper.dev/search", headers={"X-API-KEY": srp_key, "Content-Type": "application/json"}, json={"q": f"{query} -site:reddit.com -site:instagram.com -site:houzz.com -site:justdial.com", "num": count + 10})
    res = [x for x in r.json().get("organic", []) if is_auth(x.get("title", ""), x.get("link", ""))][:count]
    ai = OpenAI(base_url="https://" + "openrouter.ai/api/v1", api_key=or_key)
    out = []
    for it in res:
        nm = it.get("title", "Company").split("|").pop(0).split("-").pop(0).strip()
        u, txt, em = it.get("link", ""), it.get("snippet", ""), ""
        try:
            soup = BeautifulSoup(requests.get(u, headers={"User-Agent": "Mozilla/5.0"}, timeout=7).text, "html.parser")
            em = get_mail(u, soup)
            ct = " ".join(soup.get_text().split())[:2000]
            if len(ct) > 100:
                txt = ct
        except Exception:
            pass
        try:
            p = f"Company: {nm}\nWebsite: {txt}\nOffer: {offer}\nWrite a 3-sentence cold email. Line 1 MUST be: Subject: <subject>\nLine 2 blank, then body mentioning one real detail from their site."
            raw = ai.chat.completions.create(model="anthropic/claude-3.5-haiku", messages=[{"role": "user", "content": p}]).choices.pop(0).message.content.strip()
            pts = raw.split("\n", 1)
            first = pts.pop(0)
            sb = first.replace("Subject:", "").replace("subject:", "").strip() if first.lower().startswith("subject:") else f"Quick idea for {nm}"
            bd = pts.pop(0).strip() if pts and first.lower().startswith("subject:") else raw
        except Exception:
            sb, bd = f"Quick question for {nm}", f"Hi {nm} team,\n\nSaw your work online. {offer} Open to a quick chat?"
        out.append({"business": nm, "website": u, "email": em, "subject": sb, "body": bd, "sent": False})
    return out

def send_daily_digest(snd, pwd, target_email, query, leads_list):
    lines = [f"Daily LeadPulse AI Report for: {query}\n" + "=" * 40]
    for i, item in enumerate(leads_list, 1):
        lines.append(f"\n{i}. {item['business']}\n   Website: {item['website']}\n   Email: {item['email'] or 'Not listed'}\n   Draft Subject: {item['subject']}")
    send_mail(snd, pwd, target_email, f"⚡ Daily LeadPulse Report ({len(leads_list)} Fresh Leads)", "\n".join(lines))
