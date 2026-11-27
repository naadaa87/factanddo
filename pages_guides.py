# -*- coding: utf-8 -*-
"""
FACT&DO — 가이드 글 · 주제별 모아보기 · 용어집 · 자주 묻는 질문 페이지
데이터: data/guides.json, topics.json, glossary.json, faq.json
"""
import html
import seo as S

E = html.escape


def public(items):
    return [i for i in items if i.get("status", "공개") == "공개"]


def _target_mini(t, reviews):
    n_rv = len([r for r in reviews if r.get("target_id") == t["id"] and r.get("status") == "공개"])
    return (f'<a class="mini-card" href="/fact/{E(t["id"])}/"><span class="mini-kind">{E(t.get("kind",""))}</span>'
            f'<b>{E(t["name"])}</b><span class="mini-meta mono">가격 {E(S.clip(t.get("price","미확인"), 26))} · 후기 {n_rv}건</span></a>')


def _guide_mini(g):
    return (f'<a class="mini-card guide" href="/guide/{E(g["slug"])}/"><span class="mini-kind">{E(g.get("category","가이드"))}</span>'
            f'<b>{E(g["title"])}</b><span class="mini-meta">{E(S.clip(g.get("summary",""), 70))}</span></a>')


def guide_cards(guides, limit=None):
    gs = public(guides)[:limit] if limit else public(guides)
    return "".join(f"""<article class="card guide-card">
  <span class="layer-tag">{E(g.get('category','가이드'))}</span>
  <h3><a href="/guide/{E(g['slug'])}/">{E(g['title'])}</a></h3>
  <p>{E(S.clip(g.get('summary',''), 120))}</p>
  <div class="ex-foot"><span class="mono dim">업데이트 {E(g.get('updated',''))} · {S.reading_minutes(g.get('body',''))}분</span><a class="btn-mini" href="/guide/{E(g['slug'])}/">읽기</a></div>
</article>""" for g in gs)


# ─────────────────────────────────────────────────────────────
def build_guide(ctx, g, guides, topics, targets, reviews):
    C = ctx.CONFIG
    linker = S.Linker(targets, guides, topics)
    body_html, toc = S.md_to_html(g.get("body", ""), linker)
    ctx.link_missing.extend(f"guide/{g['slug']} → {m}" for m in linker.missing)
    path = f"/guide/{g['slug']}/"
    crumbs = [("홈", "/"), ("가이드", "/guide/"), (g["title"], path)]
    tb = {t["id"]: t for t in targets if t.get("status") == "공개"}
    rel_t = [tb[i] for i in g.get("related_targets", []) if i in tb]
    gb = {x["slug"]: x for x in public(guides)}
    rel_g = [gb[s] for s in g.get("related_guides", []) if s in gb and s != g["slug"]]
    toc_html = ("<nav class=\"toc\" aria-label=\"목차\"><b>목차</b><ul>" +
                "".join(f'<li><a href="#{E(h)}">{E(t)}</a></li>' for h, t in toc) + "</ul></nav>") if len(toc) >= 3 else ""
    srcs = "".join(f'<li><a href="{E(s["url"])}" target="_blank" rel="noopener">{E(s["title"])}</a></li>'
                   for s in g.get("sources", []) if s.get("url"))
    rel_html = ""
    if rel_t:
        rel_html += f'<section class="rel-block"><h2>이 글에서 다룬 검증 대상</h2><div class="mini-grid">{"".join(_target_mini(t, reviews) for t in rel_t)}</div></section>'
    if rel_g:
        rel_html += f'<section class="rel-block"><h2>함께 읽으면 좋은 글</h2><div class="mini-grid">{"".join(_guide_mini(x) for x in rel_g)}</div></section>'
    og = ctx.og_for("guide", g["slug"])
    body = f"""
<article class="guide">
<header class="page-head slim">
  <div class="wrap narrow">
    {S.crumbs_html(crumbs)}
    <span class="eyebrow t-cobalt">GUIDE · {E(g.get('category','가이드'))}</span>
    <h1>{E(g['title'])}</h1>
    <p class="g-meta mono">업데이트 <time datetime="{E(g.get('updated',''))}">{E(g.get('updated',''))}</time> · 읽는 시간 {S.reading_minutes(g.get('body',''))}분 · 팩트앤두 편집팀</p>
  </div>
</header>
<div class="wrap narrow guide-body">
  <section class="answer-box" aria-label="핵심 요약">
    <b>핵심 요약</b>
    <p>{E(g.get('summary',''))}</p>
  </section>
  {toc_html}
  <div class="prose">
{body_html}
  </div>
  {S.faq_html(g.get('faq', []))}
  {rel_html}
  {f'<section class="src-block"><h2>참고한 자료</h2><ul>{srcs}</ul></section>' if srcs else ''}
  <aside class="g-cta card">
    <b>이 글에 틀린 내용이 있나요?</b>
    <p>법령이나 판매 조건은 바뀔 수 있습니다. 바뀐 내용이나 오류를 알려 주시면 확인 후 고칩니다.</p>
    <a class="link-more t-cobalt" href="/report/">정정 요청하기 →</a>
  </aside>
</div>
</article>
"""
    ld = [S.article_ld(C, path, g["title"], g.get("description", ""), g.get("published"), g.get("updated"),
                       image=C["BASE_URL"].rstrip("/") + og, section=g.get("category"), keywords=g.get("keywords")),
          S.crumbs_ld(C, crumbs)]
    f = S.faq_ld(g.get("faq", []))
    if f:
        ld.append(f)
    return ctx.page(path, g.get("seo_title") or g["title"], g.get("description", ""), body, active="/guide/",
                    ld=ld, og_type="article", og_image=og, published=g.get("published"), modified=g.get("updated"))


def build_guide_index(ctx, guides, topics):
    C = ctx.CONFIG
    gs = public(guides)
    cats = []
    for g in gs:
        if g.get("category") not in cats:
            cats.append(g.get("category"))
    sections = "".join(f"""<section class="g-cat"><h2>{E(c)}</h2><div class="ex-list">{guide_cards([g for g in gs if g.get('category') == c])}</div></section>""" for c in cats)
    tps = "".join(f'<a class="topic-chip" href="/topics/{E(t["slug"])}/">{E(t["title"])}</a>' for t in public(topics))
    crumbs = [("홈", "/"), ("가이드", "/guide/")]
    body = f"""
<section class="page-head">
  <div class="wrap">
    {S.crumbs_html(crumbs)}
    <span class="eyebrow t-cobalt">GUIDE · 가이드</span>
    <h1>부업 강의, 결제 전에 읽는 가이드</h1>
    <p>환불 규정, 수익 인증 읽는 법, 무료 특강 대처법처럼 강의를 고르기 전에 알아야 할 것을 정리했습니다.
    법령과 통계는 출처를 밝히고, 바뀌면 고칩니다.</p>
  </div>
</section>
<section class="sec">
  <div class="wrap">
    {sections}
  </div>
</section>
<section class="sec alt">
  <div class="wrap">
    {ctx.sec_head("TOPICS", "분야별로 모아보기", "같은 분야의 강의를 한 표로 비교합니다.")}
    <div class="topic-row">{tps}</div>
    <p class="fine">낯선 말이 있다면 <a class="t-cobalt" href="/glossary/">용어집</a>, 팩트앤두가 궁금하다면 <a class="t-cobalt" href="/faq/">자주 묻는 질문</a>을 보세요.</p>
  </div>
</section>
"""
    ld = [S.crumbs_ld(C, crumbs), S.itemlist_ld(C, [(g["title"], f"/guide/{g['slug']}/") for g in gs])]
    return ctx.page("/guide/", "부업 강의 가이드 — 환불 규정·수익 인증·무료 특강 대처법",
                    "부업·수익화 강의를 결제하기 전에 알아야 할 환불 규정, 수익 인증 읽는 법, 무료 특강 대처법, 피해 신고 방법을 출처와 함께 정리했습니다.",
                    body, active="/guide/", ld=ld)


def build_topic(ctx, tp, targets, reviews, guides):
    C = ctx.CONFIG
    tb = {t["id"]: t for t in targets if t.get("status") == "공개"}
    ts = [tb[i] for i in tp.get("target_ids", []) if i in tb]
    path = f"/topics/{tp['slug']}/"
    crumbs = [("홈", "/"), ("검증 대상", "/fact/"), (tp["title"], path)]

    def nrv(t):
        return len([r for r in reviews if r.get("target_id") == t["id"] and r.get("status") == "공개"])
    rows = "".join(f"""<tr>
  <th scope="row"><a href="/fact/{E(t['id'])}/">{E(t['name'])}</a><small>{E(t.get('provider',''))}</small></th>
  <td>{E(t.get('kind',''))}</td><td>{E(t.get('price','미확인'))}</td><td>{E(t.get('refund','미확인'))}</td>
  <td class="num">{len(t.get('unknowns', []))}</td><td class="num">{nrv(t)}</td><td class="mono">{E(t.get('checked',''))}</td>
</tr>""" for t in ts)
    gb = {g["slug"]: g for g in public(guides)}
    gl = [gb[s] for s in tp.get("guide_slugs", []) if s in gb]
    tips = "".join(f"<li>{E(x)}</li>" for x in tp.get("tips", []))
    body = f"""
<section class="page-head">
  <div class="wrap">
    {S.crumbs_html(crumbs)}
    <span class="eyebrow t-cobalt">TOPIC · 분야별 비교</span>
    <h1>{E(tp['title'])}</h1>
    <p>{E(tp.get('intro',''))}</p>
    <p class="beta-note"><span class="beta-tag">기준</span>모든 항목은 판매 페이지와 공개 자료를 확인한 내용이며, 팩트앤두는 특정 강의를 추천하지 않습니다. 확인일 이후 조건이 바뀌었을 수 있습니다.</p>
  </div>
</section>
<section class="sec">
  <div class="wrap">
    <h2 class="sub-h">한눈에 비교</h2>
    <div class="table-wrap"><table class="std-table cmp-table">
      <thead><tr><th scope="col">대상</th><th scope="col">유형</th><th scope="col">가격</th><th scope="col">환불</th><th scope="col">미확인</th><th scope="col">외부 후기</th><th scope="col">확인일</th></tr></thead>
      <tbody>{rows}</tbody>
    </table></div>
    <p class="fine">‘미확인’은 판매 페이지에서 확인하지 못한 항목 수입니다. 이름을 누르면 주장·확인된 사실·후기를 자세히 볼 수 있습니다.</p>
  </div>
</section>
<section class="sec alt">
  <div class="wrap split">
    <div class="split-copy">
      {ctx.sec_head("CHECK", "이 분야 강의를 고를 때")}
      <ul class="rule-list">{tips}</ul>
    </div>
    <div class="split-copy">
      {ctx.sec_head("READ", "먼저 읽어 볼 글")}
      <div class="mini-grid one">{''.join(_guide_mini(g) for g in gl)}</div>
    </div>
  </div>
</section>
<section class="sec">
  <div class="wrap narrow">{S.faq_html(tp.get('faq', []))}</div>
</section>
"""
    ld = [S.crumbs_ld(C, crumbs), S.itemlist_ld(C, [(t["name"], f"/fact/{t['id']}/") for t in ts]),
          {"@type": "CollectionPage", "name": tp["title"], "url": C["BASE_URL"].rstrip("/") + path,
           "description": tp.get("description", ""), "dateModified": tp.get("updated"), "inLanguage": "ko-KR"}]
    f = S.faq_ld(tp.get("faq", []))
    if f:
        ld.append(f)
    return ctx.page(path, tp.get("seo_title") or tp["title"], tp.get("description", ""), body, active="/fact/",
                    ld=ld, og_image=ctx.og_for("topic", tp["slug"]), modified=tp.get("updated"))


def build_glossary(ctx, terms):
    C = ctx.CONFIG
    crumbs = [("홈", "/"), ("가이드", "/guide/"), ("용어집", "/glossary/")]
    idx = "".join(f'<a href="#{E(t["id"])}">{E(t["term"])}</a>' for t in terms)
    rows = "".join(f"""<div class="term" id="{E(t['id'])}">
  <dt>{E(t['term'])}{('<small>' + E(' · '.join(t['aka'])) + '</small>') if t.get('aka') else ''}</dt>
  <dd>{E(t['def'])}{(' <a class="t-cobalt" href="' + E(t['link']) + '">자세히 →</a>') if t.get('link') else ''}</dd>
</div>""" for t in terms)
    body = f"""
<section class="page-head slim">
  <div class="wrap narrow">
    {S.crumbs_html(crumbs)}
    <span class="eyebrow">GLOSSARY · 용어집</span>
    <h1>부업 강의 용어집</h1>
    <p>판매 페이지와 환불 규정, 후기에서 자주 보이는 말을 쉽게 풀었습니다.</p>
  </div>
</section>
<section class="sec">
  <div class="wrap narrow">
    <nav class="term-index" aria-label="용어 바로가기">{idx}</nav>
    <dl class="term-list">{rows}</dl>
  </div>
</section>
"""
    base = C["BASE_URL"].rstrip("/")
    ld = [S.crumbs_ld(C, crumbs), {"@type": "DefinedTermSet", "@id": base + "/glossary/#set", "name": "팩트앤두 부업 강의 용어집",
          "url": base + "/glossary/", "inLanguage": "ko-KR",
          "hasDefinedTerm": [{"@type": "DefinedTerm", "@id": base + "/glossary/#" + t["id"], "name": t["term"],
                              "alternateName": t.get("aka") or None, "description": t["def"],
                              "inDefinedTermSet": base + "/glossary/#set"} for t in terms]}]
    for d in ld[1]["hasDefinedTerm"]:
        if not d["alternateName"]:
            d.pop("alternateName")
    return ctx.page("/glossary/", "부업 강의 용어집 — 강의팔이·청약철회·할부 항변권 뜻",
                    "강의팔이, 무료 특강, 수익 인증, 청약철회, 할부 항변권, 통신판매중개자, 1/3·1/2 반환 기준 등 부업 강의를 고를 때 자주 보는 용어를 쉽게 풀었습니다.",
                    body, active="/guide/", ld=ld)


def build_faq(ctx, faq):
    C = ctx.CONFIG
    crumbs = [("홈", "/"), ("자주 묻는 질문", "/faq/")]
    body = f"""
<section class="page-head slim">
  <div class="wrap narrow">
    {S.crumbs_html(crumbs)}
    <span class="eyebrow">FAQ</span>
    <h1>팩트앤두 자주 묻는 질문</h1>
    <p>팩트앤두가 무엇을 하고, 무엇을 하지 않는지 정리했습니다.</p>
  </div>
</section>
<section class="sec">
  <div class="wrap narrow">{S.faq_html(faq, title="질문과 답", eyebrow="Q&A")}
    <p class="fine">더 궁금한 점은 <a class="t-cobalt" href="/report/">제보·문의</a> 안내에 따라 보내 주세요.</p>
  </div>
</section>
"""
    ld = [S.crumbs_ld(C, crumbs)]
    f = S.faq_ld(faq)
    if f:
        ld.append(f)
    return ctx.page("/faq/", "자주 묻는 질문 — 팩트앤두는 어떤 곳인가요",
                    "팩트앤두가 부업 강의를 어떻게 검증하는지, 후기를 어디서 가져오는지, 광고를 받는지, 틀린 내용은 어떻게 고치는지 답했습니다.",
                    body, active="", ld=ld)


def home_guides_section(ctx, guides, faq):
    home_q = [x for x in faq if x.get("home")]
    return f"""
<section class="sec alt">
  <div class="wrap">
    {ctx.sec_head("GUIDE", "결제 전에 읽는 가이드", "환불 규정, 수익 인증 읽는 법, 무료 특강 대처법을 출처와 함께 정리했습니다.")}
    <div class="ex-list">{guide_cards(guides, 4)}</div>
    <p class="center" style="margin-top:22px"><a class="btn btn-ghost" href="/guide/">가이드 전체 보기</a></p>
  </div>
</section>
<section class="sec">
  <div class="wrap narrow">
    <div class="define-box">
      <b>팩트앤두란?</b>
      <p>팩트앤두(FACT&amp;DO)는 부업·수익화 강의가 판매 페이지에서 주장하는 내용과 실제로 확인된 사실을 나눠 보여주는 독립 검증 플랫폼입니다.
      가격, 환불 규정, 수익 인증의 근거, 외부 후기를 출처와 확인일과 함께 정리하고, 비슷한 목표를 가진 사람들이 4주 동안 함께 실행해 결과를 남기는 실행그룹을 운영합니다.</p>
    </div>
    {S.faq_html(home_q)}
    <p class="fine center"><a class="t-cobalt" href="/faq/">자주 묻는 질문 전체 보기 →</a></p>
  </div>
</section>
""", S.faq_ld(home_q)
