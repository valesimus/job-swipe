# Facebook: поиск вакансий в постах (американский рынок). ТОЛЬКО по команде run_fb.py, не входит в обычный run.py.
# Читает выдачу поиска Facebook в окне Chrome, где человек сам вошёл в СВОЙ аккаунт (рекомендуем запасной).
# Ничего не публикует, не пишет, не вступает в группы. Объём ограничен, паузы случайные. Приёмы обхода защиты не используются.
# Разбор ленты (_EXTRACT, ссылка на пост) — по образцу проекта аренды кв/sources/facebook.py.
import base64
import hashlib
import json
import random
import re
import time
import urllib.parse

from core.model import make_job

NAME = "facebook"
QUERIES = [
    "hiring remote virtual assistant",
    "hiring vibe coder",
    "hiring AI automation no-code",
    "hiring junior developer remote",
    "hiring data annotation AI trainer remote no experience",
    "hiring remote executive assistant part time",
]
MAX_PER_QUERY = 15
SCROLLS = 4

_RECENT = base64.b64encode(json.dumps(
    {"recent_posts:0": json.dumps({"name": "recent_posts", "args": ""})}).encode()).decode()

_EXTRACT = """
() => Array.from(document.querySelectorAll('div[role="feed"] > div')).map(el => {
  const text = (el.querySelector('div[data-ad-preview="message"], div[data-ad-comet-preview="message"]') || el).innerText || '';
  const links = Array.from(el.querySelectorAll('a[href]')).map(a => ({h: a.href, t: (a.innerText||'').trim()}));
  return {text, links};
})
"""
_PREPARE = """
() => { const feed = document.querySelector('div[role="feed"]'); if (!feed) return 0; let n = 0;
  feed.querySelectorAll('div[role="button"]').forEach(b => { const t=(b.innerText||'').trim();
    if (t === 'See more' || t === 'Ещё') { try { b.click(); n++; } catch (e) {} } });
  feed.querySelectorAll('a[role="link"]').forEach(a => { for (const ev of ['mouseover','mouseenter'])
    a.dispatchEvent(new MouseEvent(ev, {bubbles: true})); }); return n; }
"""

HIRE = ("hiring", "we're looking for", "we are looking for", "looking for a", "seeking a", "join our team",
        "open position", "now hiring", "apply", "send your resume", "send your cv", "dm me", "paid")
SEEKER = ("open to work", "#opentowork", "looking for work", "looking for a job", "hire me", "available for hire",
          "seeking employment", "i am looking for", "i'm looking for")


def url(q):
    return ("https://www.facebook.com/search/posts/?q=" + urllib.parse.quote(q)
            + "&filters=" + urllib.parse.quote(_RECENT))


def post_url(links):
    for l in links:
        h = l["h"]
        if (re.search(r"/groups/[^/]+/(posts|permalink)/\d+", h) or "story_fbid=" in h
                or re.search(r"facebook\.com/[^/?#]+/posts/\w+", h)):
            return h.split("?")[0] if "/posts/" in h or "/permalink/" in h else h
    for l in links:
        m = re.search(r"/groups/([^/?]+)/\?multi_permalinks=(\d+)", l["h"])
        if m:
            return f"https://www.facebook.com/groups/{m.group(1)}/posts/{m.group(2)}/"
    return None


def is_hiring_post(text):
    low = text.lower()
    return len(text) >= 40 and any(w in low for w in HIRE) and not any(w in low for w in SEEKER)


def to_job(p):
    """Пост -> вакансия или None. Ссылка на сам пост обязательна: без неё откликнуться нельзя."""
    text = (p.get("text") or "").strip()
    link = post_url(p.get("links", []))
    if not link or not is_hiring_post(text):
        return None
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    title = lines[0][:90] if lines else "Facebook post"
    author = next((l["t"] for l in p["links"] if 2 < len(l["t"]) < 40 and "\n" not in l["t"]), "")
    job = make_job(NAME, hashlib.md5(text[:300].encode("utf-8")).hexdigest()[:16], title, author, link,
                   "", ["facebook"], text)
    return job


def fetch(queries=None, headless=False, wait_login_min=10):
    """Возвращает список вакансий. Окно входа открывается, если входа нет: войди сам, скрипт ждёт."""
    from pathlib import Path
    from playwright.sync_api import sync_playwright
    root = Path(__file__).resolve().parent.parent
    out, seen = [], set()
    with sync_playwright() as pw:
        opts = dict(user_data_dir=str(root / "fb_profile"), headless=headless, locale="en-US",
                    viewport={"width": 1280, "height": 900})
        ctx = None
        for channel in ("chrome", "msedge"):
            try:
                ctx = pw.chromium.launch_persistent_context(channel=channel, **opts)
                break
            except Exception:
                continue
        if ctx is None:
            raise RuntimeError("Не удалось открыть Chrome/Edge")
        try:
            page = ctx.pages[0] if ctx.pages else ctx.new_page()

            def logged():
                return any(c["name"] == "c_user" and c["value"] for c in ctx.cookies("https://www.facebook.com"))
            page.goto("https://www.facebook.com/", wait_until="domcontentloaded")
            if not logged():
                print(f"Войди в Facebook в открывшемся окне (лучше запасным аккаунтом). Жду до {wait_login_min} мин...")
                end = time.time() + wait_login_min * 60
                while time.time() < end and not logged():
                    time.sleep(3)
                if not logged():
                    print("Вход не выполнен — Facebook пропущен.")
                    return []
                time.sleep(3)
            score_path = root / "data" / "fb_query_score.json"
            try:
                hist = json.loads(score_path.read_text(encoding="utf-8"))
            except Exception:
                hist = {}
            for q in queries or QUERIES:
                if len(hist.get(q, [])) >= 3 and not any(hist[q][-3:]):
                    print(f"  [facebook] «{q}»: последние 3 запуска без результата — пропуск (сброс: удали data/fb_query_score.json)")
                    continue
                try:
                    page.goto(url(q), wait_until="domcontentloaded")
                    page.wait_for_selector('div[role="feed"]', timeout=12000)
                except Exception:
                    print(f"  [facebook] «{q}»: ленты нет (возможно, проверка Facebook) — пропуск")
                    continue
                n_q = 0
                for _ in range(SCROLLS):
                    for _ in range(3):
                        if not page.evaluate(_PREPARE):
                            break
                        page.wait_for_timeout(900)
                    for p in page.evaluate(_EXTRACT):
                        job = to_job(p)
                        if job and job["id"] not in seen and n_q < MAX_PER_QUERY:
                            seen.add(job["id"])
                            out.append(job)
                            n_q += 1
                    page.mouse.wheel(0, 3000)
                    page.wait_for_timeout(random.randint(1500, 2500))
                print(f"  [facebook] «{q}»: объявлений {n_q}")
                hist[q] = (hist.get(q, []) + [n_q])[-10:]
                try:
                    score_path.parent.mkdir(exist_ok=True)
                    score_path.write_text(json.dumps(hist, ensure_ascii=False), encoding="utf-8")
                except OSError:
                    pass
                time.sleep(random.uniform(3, 6))
        finally:
            ctx.close()
    return out
