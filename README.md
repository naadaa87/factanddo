# FACT&DO (팩트앤두) — factanddo.com

**검증에서 실행까지.**
① FACT — 부업·수익화 강의의 주장과 확인된 사실을 나눠 보여주는 검증 (E0–E5 증빙 레벨)
② DO — 4주 실행그룹 (목표 · 주간 체크인 · 산출물 · 결과로그)

GitHub `main` 브랜치에 커밋하면 Cloudflare Pages가 1~2분 안에 자동으로 다시 배포합니다.

---

## 1. 평소 운영은 관리자 화면에서

**https://factanddo.com/admin/**

| 메뉴 | 하는 일 |
|---|---|
| 현황판 | 공개·준비 중 대상 수, 오늘 할 일(재점검 도래·공개 기준 미달·통보 필요·회신 기한), 최근 반영 기록 |
| 검증 대상 | 강의·플랫폼·특강 등록과 수정. 주장 → 확인된 사실 → 미확인을 나눠 적고, 상태(후보·접수·초안·공개·보류·반려)를 관리 |
| 외부 후기 | 블로그·수강평 등 공개 후기를 출처 링크와 요약으로 등록 (원문 복사 금지) |
| 공공기록·보도 | 소비자원 통계, 언론 보도 등 |
| 제보·이의제기 | 받은 요청의 처리 경과 기록 (개인정보는 적지 않음) |
| 생태계 서비스 | `/explore/` 에 나오는 주변 서비스 목록 |
| 사이트 설정 | 문의 메일, 접수 양식 주소, 사전등록 양식, 상단 공지 |
| 연결·백업 | GitHub 토큰 연결, 전체 백업 내려받기 |

### 처음 한 번: GitHub 토큰 연결 (3분)

관리자 화면은 서버 없이 이 저장소에 직접 저장합니다. 그래서 **이 저장소에만 쓸 수 있는 토큰**이 필요합니다.

1. github.com 로그인 → 오른쪽 위 프로필 → **Settings** → 맨 아래 **Developer settings**
2. **Personal access tokens → Fine-grained tokens → Generate new token**
3. Repository access: **Only select repositories** → `naadaa87/factanddo` 만 선택
4. Permissions → Repository permissions → **Contents: Read and write**
5. Generate 후 나온 토큰을 관리자 화면 **연결·백업** 메뉴에 붙여 넣기

토큰은 그 브라우저에만 저장됩니다. 토큰이 없으면 관리자 화면은 읽기 전용으로 열립니다.

### 공개 기준 (자동 점검)

상태를 ‘공개’로 바꾸려면 아래가 모두 충족돼야 저장됩니다.

- 이름·유형·한 줄 소개가 있다
- 주장 또는 확인된 사실이 1개 이상이고 모두 출처 URL이 있다
- 출처 목록과 확인일이 있다
- 미확인 항목을 적었다
- 광고·협찬 관계가 없음을 확인했다
- **판정을 붙였다면 당사자에게 통보했다** (‘판정 전’이면 공개 정보 정리만 싣는 것이므로 통과)

---

## 2. 저장소 구성

| 경로 | 역할 |
|---|---|
| `data/targets.json` | 검증 대상 |
| `data/reviews.json` | 외부 공개 후기 (요약 + 링크) |
| `data/records.json` | 공공기록·보도 |
| `data/cases.json` | 제보·이의제기 처리 경과 |
| `data/services.json` | 생태계 서비스 |
| `data/site.json` | 사이트 설정 (메일·양식 주소·공지·검색엔진 확인 코드) |
| `data/guides.json` | 가이드 글 (마크다운 본문·자주 묻는 질문·출처) |
| `data/topics.json` | 분야별 비교 페이지 |
| `data/glossary.json`, `data/faq.json` | 용어집, 자주 묻는 질문 |
| `build.py` | 사이트 생성기 (표준 라이브러리만 사용) |
| `pages_fact.py` | 검증 대상·후기·공공기록·제보 페이지 |
| `pages_guides.py` | 가이드·분야별 비교·용어집·자주 묻는 질문 페이지 |
| `seo.py`, `build_outputs.py` | 구조화 데이터·마크다운 변환 / robots·sitemap·RSS·llms.txt·IndexNow |
| `make_og.py` | 글별 대표 이미지 만들기(로컬 전용, Pillow) |
| `content_ko.py` | 정책 초안, E0–E5 기준, 평가 7차원 |
| `assets/` | 스타일·스크립트·이미지 (`admin.js`, `admin.css` 는 관리자 화면) |
| `dist/` | 빌드 결과물 (자동 생성, 커밋하지 않음) |

로컬 미리보기: `python3 build.py` → `cd dist && python3 -m http.server 8000`

Cloudflare Pages 빌드 설정: Build command `python3 build.py` · Output `dist` · `PYTHON_VERSION = 3.12` 이상

## 3. 생성되는 페이지

홈 `/` · 검증 대상 `/fact/` + 대상별 상세 `/fact/<id>/` · 팩트리뷰 `/reviews/` + 작성 `/reviews/new/` ·
실행그룹 `/groups/` · 결과 `/results/` · 검증 기준 `/standards/` · 공공기록·보도 `/records/` ·
제보·정정·이의제기 `/report/` · 생태계 탐색 `/explore/` · 소개 · 사전등록 · 정책 3종 · 관리자 `/admin/` ·
`sitemap.xml` · `feed.xml` · `robots.txt` · 네이버 소유확인 파일

## 4. 편집 원칙 (코드에 반영된 것)

- 주장과 확인된 사실을 분리하고, 모르는 것은 ‘미확인’으로 적는다
- 모든 사실에 출처 URL과 확인일을 붙인다
- 외부 후기는 원문을 옮기지 않고 요약과 링크만 싣는다. 본문을 못 읽은 글은 링크만 안내한다
- 수집한 후기는 모두 E0(미인증)으로 표시한다
- 판정은 당사자 통보 뒤에만 공개한다
- 허위 평점·이용자 수·후기 수를 만들지 않는다. 평가점수와 검색 순위는 판매하지 않는다

---

## 5. 검색 노출(SEO·AEO·GEO) 운영

### 사이트에 들어가 있는 것
- **페이지마다**: 검색 제목·설명, 대표 이미지(카카오톡·SNS 공유용), 표준 주소(canonical), 구조화 데이터(JSON-LD — 글·경로·자주 묻는 질문·용어집), 색인 지시(robots)
- **검증 대상 상세**: ‘한눈에 보기’ 답변 문단, 자동 생성 자주 묻는 질문 5개(가격·환불·운영 회사·후기·믿어도 될까), 다른 이름(별칭), 같은 분야 비교·관련 가이드 링크
- **가이드 글** `/guide/` · **분야별 비교** `/topics/` · **용어집** `/glossary/` · **자주 묻는 질문** `/faq/`
- **sitemap.xml**(수정일 포함) · **feed.xml**(RSS — 가이드+검증 대상) · **robots.txt**(검색·AI 검색 크롤러 허용)
- **llms.txt / llms-full.txt** — ChatGPT·Claude·Perplexity 같은 AI 검색이 사이트 내용을 정확히 읽도록 정리한 요약본
- **IndexNow** — main에 반영되면 3분 뒤 바뀐 주소를 네이버·빙에 자동으로 알림(`.github/workflows/indexnow.yml`), 관리자 화면 > 연결·백업에도 수동 버튼

### 새 글을 쓸 때 (관리자 화면 > 가이드 글)
1. **검색 제목**: 사람들이 실제로 치는 말을 앞에 (예: ‘온라인 강의 환불 규정’). 45자 이내.
2. **핵심 요약**: 질문에 바로 답하는 2~3문장. 검색 결과와 AI 답변에 그대로 인용되기 좋은 형태.
3. **본문**: `##` 소제목 3개 이상, 다른 페이지 링크 2개 이상(`[[target:대상ID]]`, `[[guide:글주소]]`).
4. **자주 묻는 질문**: 실제 검색 문장처럼 2개 이상.
5. 편집 화면 오른쪽 **SEO 점검**이 모두 ✓가 되도록 채우고 [사이트에 반영].
6. 대표 이미지는 `python3 make_og.py` 로 만들 수 있습니다(선택 — 없으면 기본 이미지).

### 표현 원칙
- 업체명 옆에 ‘사기’, ‘먹튀’ 같은 단정 표현을 쓰지 않습니다(명예훼손 위험). 신뢰를 묻는 검색은 ‘믿어도 될까요?’ 질문과 업체를 특정하지 않는 구별법 가이드로 받습니다.

### 운영자가 직접 해야 하는 설정 (한 번만)
| 할 일 | 어디서 |
|---|---|
| 네이버 서치어드바이저: 소유확인 → 사이트맵 `https://factanddo.com/sitemap.xml` 제출 → RSS `https://factanddo.com/feed.xml` 제출 | searchadvisor.naver.com |
| 구글 서치콘솔: 속성 추가 → HTML 태그 코드를 관리자 화면 > 사이트 설정 > ‘구글 서치콘솔 확인 코드’에 입력 → 사이트맵 제출 | search.google.com/search-console |
| 빙 웹마스터: 구글 서치콘솔에서 가져오기(가장 쉬움) | bing.com/webmasters |
| **Cloudflare AI 크롤러 차단 확인**: 현재 Cloudflare가 robots.txt 앞에 AI 학습용 크롤러 차단 규칙을 자동으로 붙이고 있습니다. AI 검색 답변(ChatGPT·Claude·Perplexity)에 출처로 더 많이 나오려면 Cloudflare 대시보드 > 해당 도메인 > AI Crawl Control(또는 Security > Bots)에서 관리형 robots.txt·AI 봇 차단 설정을 검토하세요. | dash.cloudflare.com |
| (선택) Cloudflare > Caching > Configuration > **Crawler Hints** 켜기 — IndexNow 자동 전송을 Cloudflare도 함께 해 줍니다 | dash.cloudflare.com |

© 2026 팩트앤두 · FACT&DO
