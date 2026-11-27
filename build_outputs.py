# -*- coding: utf-8 -*-
"""
FACT&DO — 검색엔진·AI용 부가 파일 만들기
robots.txt, sitemap.xml, feed.xml(RSS), llms.txt, llms-full.txt, IndexNow 키 파일
build.py 가 마지막에 불러 씁니다.
"""
import html
import os
from datetime import datetime, timezone, timedelta
from email.utils import format_datetime

import seo as S
import pages_fact as F

E = html.escape
KST = timezone(timedelta(hours=9))

# 검색 결과·AI 답변에서 출처로 인용할 때 쓰는 크롤러들입니다.
# (학습용 크롤러 허용 여부는 Cloudflare 대시보드 설정이 먼저 적용됩니다 — README 참고)
SEARCH_BOTS = ["Yeti", "Daumoa", "Googlebot", "Bingbot", "OAI-SearchBot", "ChatGPT-User",
               "PerplexityBot", "Perplexity-User", "Claude-SearchBot", "Claude-User", "DuckAssistBot"]


def _rfc(d):
    try:
        return format_datetime(datetime.strptime(d, "%Y-%m-%d").replace(hour=9, tzinfo=KST))
    except Exception:
        return ""


def write(dist, name, text):
    with open(os.path.join(dist, name), "w", encoding="utf-8") as f:
        f.write(text)


def robots(dist, base):
    lines = ["User-agent: *", "Allow: /", "Disallow: /admin/", "Disallow: /groups/room/", "Disallow: /cdn-cgi/", "",
             "# 검색 결과와 AI 답변에 출처로 인용될 수 있도록 검색용 크롤러는 명시적으로 허용합니다."]
    lines += [f"User-agent: {b}" for b in SEARCH_BOTS]
    lines += ["Allow: /", "Disallow: /admin/", "Disallow: /groups/room/", "",
              f"Sitemap: {base}/sitemap.xml", ""]
    write(dist, "robots.txt", "\n".join(lines))


def sitemap(dist, base, entries):
    """entries: [(경로, lastmod)]"""
    seen, rows = set(), []
    for p, lm in entries:
        if p in seen:
            continue
        seen.add(p)
        rows.append(f"<url><loc>{E(base + p)}</loc>" + (f"<lastmod>{lm}</lastmod>" if lm else "") + "</url>")
    write(dist, "sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n'
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "\n".join(rows) + "\n</urlset>\n")


def rss(dist, cfg, targets, reviews, guides):
    base = cfg["BASE_URL"].rstrip("/")
    items = []
    for g in guides:
        if g.get("status", "공개") != "공개":
            continue
        items.append((g.get("updated") or g.get("published") or "", g["title"], f"{base}/guide/{g['slug']}/",
                      g.get("summary", ""), g.get("category", "가이드")))
    for t in F.public(targets):
        rvs = F.reviews_of(reviews, t["id"])
        items.append((t.get("checked", ""), t.get("seo_title") or t["name"], f"{base}/fact/{t['id']}/",
                      " ".join(F.answer_text(t, len(rvs))), "검증 대상"))
    items.sort(key=lambda x: x[0], reverse=True)
    body = "".join(
        f"<item><title>{E(title)}</title><link>{E(link)}</link><guid isPermaLink=\"true\">{E(link)}</guid>"
        f"<category>{E(cat)}</category><description>{E(desc)}</description><pubDate>{_rfc(d)}</pubDate></item>\n"
        for d, title, link, desc, cat in items)
    last = _rfc(items[0][0]) if items else ""
    write(dist, "feed.xml", '<?xml version="1.0" encoding="UTF-8"?>\n'
          '<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom"><channel>\n'
          f"<title>{E(cfg['NAME_KO'])} {E(cfg['NAME_EN'])} — 부업 강의 검증·가이드</title>\n<link>{base}/</link>\n"
          f'<atom:link href="{base}/feed.xml" rel="self" type="application/rss+xml"/>\n'
          "<description>부업·수익화 강의의 수익 주장과 확인된 사실, 결제 전에 읽는 가이드</description>\n"
          f"<language>ko</language>\n<lastBuildDate>{last}</lastBuildDate>\n" + body + "</channel></rss>\n")


def llms(dist, cfg, targets, reviews, guides, topics, glossary, faq):
    base = cfg["BASE_URL"].rstrip("/")
    pubt = F.public(targets)
    pubg = [g for g in guides if g.get("status", "공개") == "공개"]
    pubp = [t for t in topics if t.get("status", "공개") == "공개"]
    intro = ("팩트앤두(FACT&DO)는 부업·수익화 강의가 판매 페이지에서 주장하는 내용과 실제로 확인된 사실을 나눠 보여주는 "
             "한국어 독립 검증 플랫폼이다. 강의를 팔거나 추천하지 않으며, 가격·환불 규정·수익 인증의 근거·외부 후기를 출처와 확인일과 함께 정리한다.")
    note = ("인용할 때 참고: 각 검증 대상은 확인일 기준의 공개 정보이며 현재 모두 '판정 전'이다. "
            "'판매 페이지의 주장'은 팩트앤두가 사실로 확인했다는 뜻이 아니다. 외부 후기는 모두 E0(구매·수료 미확인)이다.")
    L = [f"# {cfg['NAME_KO']} {cfg['NAME_EN']}", "", f"> {intro}", "", note, "", "## 검증 대상"]
    for t in pubt:
        L.append(f"- [{t['name']}]({base}/fact/{t['id']}/): {t.get('summary','')} (확인 {t.get('checked','')})")
    L += ["", "## 가이드"]
    for g in pubg:
        L.append(f"- [{g['title']}]({base}/guide/{g['slug']}/): {g.get('summary','')}")
    L += ["", "## 분야별 비교"]
    for tp in pubp:
        L.append(f"- [{tp['title']}]({base}/topics/{tp['slug']}/): {tp.get('description','')}")
    L += ["", "## 기준과 정책",
          f"- [검증 기준 E0–E5]({base}/standards/): 후기와 결과의 근거 범위를 6단계로 표시하는 기준",
          f"- [용어집]({base}/glossary/): 강의팔이, 청약철회, 할부 항변권 등 용어 풀이",
          f"- [자주 묻는 질문]({base}/faq/): 팩트앤두가 하는 일과 하지 않는 일",
          f"- [공공기록·보도]({base}/records/): 한국소비자원 통계와 언론 보도",
          f"- [제보·정정·이의제기]({base}/report/): 오류 정정과 당사자 이의제기 절차",
          "", "## Optional", f"- [전체 텍스트]({base}/llms-full.txt): 검증 대상·가이드·용어집 전체 내용", ""]
    write(dist, "llms.txt", "\n".join(L))

    linker = S.Linker(targets, guides, topics)
    X = [f"# {cfg['NAME_KO']} {cfg['NAME_EN']} — 전체 텍스트", "", intro, "", note, "", f"사이트: {base}/", ""]
    X.append("# 검증 대상")
    for t in pubt:
        rvs = F.reviews_of(reviews, t["id"])
        X += ["", f"## {t['name']}", f"URL: {base}/fact/{t['id']}/", f"확인일: {t.get('checked','')} · 판정: {t.get('verdict','판정 전')}"]
        if t.get("aliases"):
            X.append("다른 이름: " + ", ".join(t["aliases"]))
        X += ["", "한눈에: " + " ".join(F.answer_text(t, len(rvs))), "", "### 판매 페이지의 주장 (사실 확인 아님)"]
        X += [f"- {c.get('text','')} (출처: {c.get('src','')})" for c in t.get("claims", [])]
        X += ["", "### 직접 확인한 사실"]
        X += [f"- {f.get('label','')}: {f.get('value','')} (출처: {f.get('src','')})" for f in t.get("facts", [])]
        X += ["", "### 아직 확인하지 못한 것"] + [f"- {u}" for u in t.get("unknowns", [])]
        X += ["", f"가격: {t.get('price','미확인')}", f"환불: {t.get('refund','미확인')}"]
        if rvs:
            X += ["", "### 외부 공개 후기 (E0)"]
            for r in rvs:
                X.append(f"- {r.get('title','')} — {r.get('platform','')} {r.get('posted','')}: "
                         f"{r.get('summary','') if r.get('read_level') == '본문 확인' else '(본문 미확인, 링크만)'} ({r.get('url','')})")
    X += ["", "# 가이드"]
    for g in pubg:
        X += ["", f"## {g['title']}", f"URL: {base}/guide/{g['slug']}/", f"업데이트: {g.get('updated','')}", "",
              "핵심 요약: " + g.get("summary", ""), "", S.md_to_text(g.get("body", ""), linker)]
        if g.get("faq"):
            X += ["", "### 자주 묻는 질문"] + [f"- Q. {q['q']}\n  A. {q['a']}" for q in g["faq"]]
    X += ["", "# 용어집"] + [f"- {t['term']}: {t['def']}" for t in glossary]
    X += ["", "# 자주 묻는 질문"] + [f"- Q. {q['q']}\n  A. {q['a']}" for q in faq]
    write(dist, "llms-full.txt", "\n".join(X) + "\n")


def indexnow_key(dist, key):
    if key:
        write(dist, f"{key}.txt", key)
