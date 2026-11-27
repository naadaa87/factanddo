# -*- coding: utf-8 -*-
"""
글별 대표 이미지(1200×630) 만들기 — 카카오톡·SNS 공유, 검색 결과 썸네일용
- 실행: python3 make_og.py   (Pillow 필요 · 로컬에서만 실행, 결과 PNG를 저장소에 올립니다)
- Cloudflare 빌드에서는 실행하지 않습니다. 이미지가 없는 글은 기본 이미지(assets/og.png)를 씁니다.
"""
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1200, 630
NAVY, COBALT, CORAL, MUT, LINE, PAPER = "#172238", "#315EFB", "#FF6B4A", "#5B6478", "#E1E7F2", "#F6F8FC"
FONT_DIR = "/usr/share/fonts/opentype/noto"
OUT = "assets/og"


def font(weight, size):
    path = os.path.join(FONT_DIR, f"NotoSansCJK-{weight}.ttc")
    for idx in (1, 0, 2, 3):  # 1 = KR
        try:
            f = ImageFont.truetype(path, size, index=idx)
            if f.getbbox("한")[2] > 0:
                return f
        except Exception:
            continue
    return ImageFont.load_default()


def wrap(draw, text, f, max_w, max_lines):
    words, lines, cur = text.split(" "), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=f) <= max_w:
            cur = trial
            continue
        if cur:
            lines.append(cur)
        cur = w
        while draw.textlength(cur, font=f) > max_w:  # 공백 없는 긴 단어
            cut = len(cur)
            while cut > 1 and draw.textlength(cur[:cut], font=f) > max_w:
                cut -= 1
            lines.append(cur[:cut]); cur = cur[cut:]
    if cur:
        lines.append(cur)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        while draw.textlength(lines[-1] + "…", font=f) > max_w and len(lines[-1]) > 1:
            lines[-1] = lines[-1][:-1]
        lines[-1] += "…"
    return lines


def card(path, label, title, sub, foot):
    im = Image.new("RGB", (W, H), "#FFFFFF")
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 10], fill=NAVY)
    d.rectangle([W - 300, 10, W, H], fill=PAPER)
    # 오른쪽 증빙 막대 (브랜드 모티프)
    for i in range(6):
        x = W - 262 + i * 40
        d.rounded_rectangle([x, 150, x + 28, 420], radius=8, fill=COBALT if i < 2 else "#DCE3F1")
    d.text((W - 262, 438), "E0 · E1 · E2 · E3 · E4 · E5", font=font("Medium", 17), fill=MUT)
    d.rounded_rectangle([W - 262, 486, W - 46, 492], radius=3, fill=CORAL)
    # 로고
    try:
        mark = Image.open("assets/img/mark-512.png").convert("RGBA").resize((58, 58))
        im.paste(mark, (72, 58), mark)
    except Exception:
        pass
    fb = font("Black", 34)
    d.text((142, 66), "FACT", font=fb, fill=NAVY)
    x = 142 + d.textlength("FACT", font=fb)
    d.text((x, 66), "&", font=fb, fill=CORAL)
    d.text((x + d.textlength("&", font=fb), 66), "DO", font=fb, fill=COBALT)
    # 라벨
    fl = font("Bold", 22)
    lw = d.textlength(label, font=fl)
    d.rounded_rectangle([72, 160, 72 + lw + 36, 202], radius=21, fill="#EEF3FF")
    d.text((90, 167), label, font=fl, fill=COBALT)
    # 제목
    ft = font("Black", 54)
    lines = wrap(d, title, ft, W - 300 - 72 - 60, 3)
    y = 232
    for ln in lines:
        d.text((72, y), ln, font=ft, fill=NAVY)
        y += 72
    # 부제
    if sub:
        fs = font("Medium", 25)
        for ln in wrap(d, sub, fs, W - 300 - 72 - 60, 2):
            d.text((72, y + 10), ln, font=fs, fill=MUT)
            y += 38
    # 바닥
    ff = font("Bold", 24)
    d.text((72, H - 78), "factanddo.com", font=ff, fill=COBALT)
    if foot:
        d.text((72 + d.textlength("factanddo.com", font=ff) + 24, H - 76), foot, font=font("Medium", 21), fill=MUT)
    im.save(path, "PNG", optimize=True)


def main():
    os.makedirs(OUT, exist_ok=True)
    load = lambda n: json.load(open(f"data/{n}.json", encoding="utf-8"))["items"]
    n = 0
    for t in load("targets"):
        if t.get("status") != "공개":
            continue
        card(f"{OUT}/fact-{t['id']}.png", "검증 대상 · " + t.get("kind", ""),
             t.get("short_name") or t["name"], "후기 · 가격 · 환불 규정 · 수익 주장과 확인된 사실",
             f"확인일 {t.get('checked','')} · {t.get('verdict','판정 전')}")
        n += 1
    for g in load("guides"):
        if g.get("status", "공개") != "공개":
            continue
        card(f"{OUT}/guide-{g['slug']}.png", "가이드 · " + g.get("category", ""), g["title"], "",
             f"업데이트 {g.get('updated','')}")
        n += 1
    for tp in load("topics"):
        if tp.get("status", "공개") != "공개":
            continue
        card(f"{OUT}/topic-{tp['slug']}.png", "분야별 비교", tp["title"], "가격 · 환불 · 미확인 항목 · 외부 후기 한 표 비교",
             f"업데이트 {tp.get('updated','')}")
        n += 1
    print(f"대표 이미지 {n}장 → {OUT}/")


if __name__ == "__main__":
    sys.exit(main())
