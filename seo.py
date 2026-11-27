# -*- coding: utf-8 -*-
"""
FACT&DO — 검색 노출(SEO·AEO·GEO)용 공통 도구
- 구조화 데이터(JSON-LD) 만들기
- 가이드 글용 간단한 마크다운 변환(표준 라이브러리만 사용)
- 한국어 조사(은/는, 이/가) 처리
"""
import html
import json
import re

E = html.escape


# ─────────────────────────────────────────────────────────────
# 한국어 조사
def _last_hangul(word):
    for ch in reversed(str(word)):
        if "가" <= ch <= "힣":
            return ch
        if ch.isalnum():  # 영문·숫자로 끝나면 받침 판단 불가 → 받침 없음 취급
            return None
    return None


def josa(word, with_batchim, without_batchim):
    ch = _last_hangul(word)
    if ch is None:
        return f"{word}{without_batchim}"
    has = (ord(ch) - 0xAC00) % 28 != 0
    return f"{word}{with_batchim if has else without_batchim}"


def clip(text, n):
    text = re.sub(r"\s+", " ", str(text or "")).strip()
    if len(text) <= n:
        return text
    cut = text[:n - 1]
    sp = cut.rfind(" ")
    if sp > n * 0.6:
        cut = cut[:sp]
    return cut.rstrip(" ,.·") + "…"


# ─────────────────────────────────────────────────────────────
# JSON-LD
def ld_script(objs):
    """objs: dict 또는 dict 목록 → <script type="application/ld+json"> 문자열"""
    if not objs:
        return ""
    if isinstance(objs, dict):
        objs = [objs]
    data = {"@context": "https://schema.org", "@graph": objs} if len(objs) > 1 else {"@context": "https://schema.org", **objs[0]}
    txt = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    txt = txt.replace("</", "<\\/")  # 스크립트 조기 종료 방지
    return f'<script type="application/ld+json">{txt}</script>'


def org_ld(cfg):
    base = cfg["BASE_URL"].rstrip("/")
    o = {"@type": "Organization", "@id": base + "/#org", "name": f"{cfg['NAME_KO']} {cfg['NAME_EN']}",
         "alternateName": [cfg["NAME_KO"], cfg["NAME_EN"], "팩트 앤 두", "FACT and DO", "factanddo"],
         "url": base + "/", "logo": base + "/assets/img/mark-512.png",
         "slogan": cfg["SLOGAN"],
         "description": "부업·수익화 강의의 수익 주장과 실제로 확인된 사실을 나눠 보여주는 독립 검증 플랫폼"}
    if cfg.get("CONTACT_EMAIL"):
        o["email"] = cfg["CONTACT_EMAIL"]
    same = [u for u in (cfg.get("SAME_AS") or []) if u]
    if same:
        o["sameAs"] = same
    return o


def website_ld(cfg):
    base = cfg["BASE_URL"].rstrip("/")
    return {"@type": "WebSite", "@id": base + "/#website", "name": cfg["NAME_KO"],
            "alternateName": [cfg["NAME_EN"], "팩트앤두 FACT&DO"], "url": base + "/", "inLanguage": "ko-KR",
            "publisher": {"@id": base + "/#org"},
            "potentialAction": {"@type": "SearchAction",
                                "target": {"@type": "EntryPoint", "urlTemplate": base + "/fact/?q={search_term_string}"},
                                "query-input": "required name=search_term_string"}}


def publisher(cfg):
    base = cfg["BASE_URL"].rstrip("/")
    return {"@type": "Organization", "@id": base + "/#org", "name": f"{cfg['NAME_KO']} {cfg['NAME_EN']}",
            "url": base + "/", "logo": {"@type": "ImageObject", "url": base + "/assets/img/mark-512.png"}}


def crumbs_ld(cfg, items):
    """items: [(이름, 경로), ...] — 마지막은 현재 페이지"""
    base = cfg["BASE_URL"].rstrip("/")
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": base + p} for i, (n, p) in enumerate(items)]}


def crumbs_html(items):
    parts = []
    for i, (n, p) in enumerate(items):
        if i == len(items) - 1:
            parts.append(f'<span aria-current="page">{E(n)}</span>')
        else:
            parts.append(f'<a href="{E(p)}">{E(n)}</a>')
    return '<nav class="crumb mono" aria-label="현재 위치">' + " / ".join(parts) + "</nav>"


def faq_ld(qa):
    qa = [x for x in qa if x.get("q") and x.get("a")]
    if not qa:
        return None
    return {"@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": x["q"], "acceptedAnswer": {"@type": "Answer", "text": x["a"]}} for x in qa]}


def faq_html(qa, title="자주 묻는 질문", eyebrow="FAQ"):
    qa = [x for x in qa if x.get("q") and x.get("a")]
    if not qa:
        return ""
    items = "".join(
        f'<details class="faq-item"{" open" if i == 0 else ""}><summary><h3>{E(x["q"])}</h3></summary><p>{E(x["a"])}</p></details>'
        for i, x in enumerate(qa))
    return (f'<section class="faq-block" aria-labelledby="faq-h"><span class="eyebrow">{E(eyebrow)}</span>'
            f'<h2 id="faq-h">{E(title)}</h2><div class="faq-list">{items}</div></section>')


def article_ld(cfg, path, headline, desc, published, modified, image=None, about=None, section=None, keywords=None):
    base = cfg["BASE_URL"].rstrip("/")
    a = {"@type": "Article", "headline": clip(headline, 110), "description": desc,
         "mainEntityOfPage": {"@type": "WebPage", "@id": base + path},
         "url": base + path, "inLanguage": "ko-KR",
         "datePublished": published or modified, "dateModified": modified or published,
         "author": {"@type": "Organization", "name": f"{cfg['NAME_KO']} 편집팀", "url": base + "/about/"},
         "publisher": publisher(cfg),
         "image": image or (base + "/assets/og.png")}
    if about:
        a["about"] = about
    if section:
        a["articleSection"] = section
    if keywords:
        a["keywords"] = ", ".join(keywords)
    return a


def itemlist_ld(cfg, items):
    """items: [(이름, 경로)]"""
    base = cfg["BASE_URL"].rstrip("/")
    return {"@type": "ItemList", "numberOfItems": len(items), "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "url": base + p} for i, (n, p) in enumerate(items)]}


# ─────────────────────────────────────────────────────────────
# 마크다운 (가이드 글 전용 — 필요한 문법만)
_SC = re.compile(r"\[\[(target|guide|topic):([a-z0-9-]+)\]\]")
_LINK = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")
_BOLD = re.compile(r"\*\*(.+?)\*\*")
_CODE = re.compile(r"`([^`]+)`")


def slugify(text, used):
    s = re.sub(r"[^0-9a-zA-Z가-힣]+", "-", text).strip("-").lower()[:40] or "sec"
    base, n = s, 2
    while s in used:
        s = f"{base}-{n}"
        n += 1
    used.add(s)
    return s


class Linker:
    """[[target:id]] 같은 짧은 표기를 실제 링크로 바꿉니다."""
    def __init__(self, targets=None, guides=None, topics=None):
        self.t = {x["id"]: x for x in (targets or [])}
        self.g = {x["slug"]: x for x in (guides or [])}
        self.p = {x["slug"]: x for x in (topics or [])}
        self.missing = []

    def resolve(self, kind, key):
        if kind == "target" and key in self.t:
            return self.t[key]["name"], f"/fact/{key}/"
        if kind == "guide" and key in self.g:
            return self.g[key]["title"], f"/guide/{key}/"
        if kind == "topic" and key in self.p:
            return self.p[key]["title"], f"/topics/{key}/"
        self.missing.append(f"{kind}:{key}")
        return None, None


def _inline(text, linker):
    """이스케이프 후 인라인 문법 적용"""
    out = []
    pos = 0
    tokens = []
    # 먼저 짧은 표기·링크를 자리표시자로 빼 둡니다
    def keep(html_str):
        tokens.append(html_str)
        return f"\x00{len(tokens) - 1}\x00"

    def sc(m):
        name, url = linker.resolve(m.group(1), m.group(2)) if linker else (None, None)
        return keep(f'<a href="{E(url)}">{E(name)}</a>') if url else m.group(0)

    def lk(m):
        label, url = m.group(1), m.group(2)
        if url.startswith("/") or url.startswith("#"):
            return keep(f'<a href="{E(url)}">{E(label)}</a>')
        return keep(f'<a href="{E(url)}" target="_blank" rel="noopener">{E(label)}</a>')

    text = _SC.sub(sc, text)
    text = _LINK.sub(lk, text)
    text = E(text, quote=False)
    text = _BOLD.sub(r"<strong>\1</strong>", text)
    text = _CODE.sub(r"<code>\1</code>", text)
    text = re.sub(r"\x00(\d+)\x00", lambda m: tokens[int(m.group(1))], text)
    return text


def md_to_html(src, linker=None):
    """반환: (html, toc[(id, 제목)])"""
    lines = str(src or "").replace("\r\n", "\n").split("\n")
    out, toc, used = [], [], set()
    i = 0
    para = []

    def flush():
        if para:
            out.append("<p>" + _inline(" ".join(para), linker) + "</p>")
            para.clear()

    while i < len(lines):
        ln = lines[i].rstrip()
        s = ln.strip()
        if not s:
            flush(); i += 1; continue
        m = re.match(r"^(#{2,3})\s+(.*)$", s)
        if m:
            flush()
            lvl, txt = len(m.group(1)), m.group(2).strip()
            hid = slugify(txt, used)
            if lvl == 2:
                toc.append((hid, txt))
            out.append(f'<h{lvl} id="{hid}">{_inline(txt, linker)}</h{lvl}>')
            i += 1; continue
        if s.startswith(">"):
            flush()
            buf = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                buf.append(lines[i].strip()[1:].strip()); i += 1
            out.append('<blockquote class="note">' + _inline(" ".join(buf), linker) + "</blockquote>")
            continue
        if s.startswith("|"):
            flush()
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append(lines[i].strip()); i += 1
            cells = [[c.strip() for c in r.strip("|").split("|")] for r in rows]
            body_rows = [c for c in cells if not all(re.fullmatch(r":?-{2,}:?", x) for x in c)]
            if body_rows:
                head, rest = body_rows[0], body_rows[1:]
                th = "".join(f"<th scope=\"col\">{_inline(c, linker)}</th>" for c in head)
                trs = "".join("<tr>" + "".join(f"<td>{_inline(c, linker)}</td>" for c in r) + "</tr>" for r in rest)
                out.append(f'<div class="table-wrap"><table class="md-table"><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table></div>')
            continue
        if re.match(r"^[-*]\s+", s):
            flush()
            items = []
            while i < len(lines) and re.match(r"^\s*[-*]\s+", lines[i]):
                items.append(re.sub(r"^\s*[-*]\s+", "", lines[i]).strip()); i += 1
            out.append("<ul>" + "".join(f"<li>{_inline(x, linker)}</li>" for x in items) + "</ul>")
            continue
        if re.match(r"^\d+\.\s+", s):
            flush()
            items = []
            while i < len(lines) and re.match(r"^\s*\d+\.\s+", lines[i]):
                items.append(re.sub(r"^\s*\d+\.\s+", "", lines[i]).strip()); i += 1
            out.append("<ol>" + "".join(f"<li>{_inline(x, linker)}</li>" for x in items) + "</ol>")
            continue
        para.append(s)
        i += 1
    flush()
    return "\n".join(out), toc


def md_to_text(src, linker=None):
    """llms-full.txt·RSS용 — 짧은 표기만 풀고 마크다운은 그대로 둡니다."""
    def sc(m):
        if not linker:
            return m.group(0)
        name, url = linker.resolve(m.group(1), m.group(2))
        return f"{name}" if name else m.group(0)
    return _SC.sub(sc, str(src or ""))


def reading_minutes(src):
    chars = len(re.sub(r"\s+", "", str(src or "")))
    return max(1, round(chars / 600))
