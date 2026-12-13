"""강의·의뢰 기록 페이지 생성기.

lectures/records.json 을 읽어 lectures/index.html 을 정적 HTML로 만든다.
AI 크롤러는 자바스크립트를 실행하지 않는 경우가 많으므로 내용은 모두 HTML에 직접 들어간다.
실행: python3 lectures/build.py
"""
import json
import datetime
import html
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SITE = "https://pcossam.com"
URL = f"{SITE}/lectures/"

data = json.loads((ROOT / "records.json").read_text(encoding="utf-8"))
sectors = data["sectors"]
records = data["records"]
today = datetime.date.today().isoformat()

e = html.escape
by_sector = {s["id"]: [r for r in records if r["sector"] == s["id"]] for s in sectors}
total = len(records)
done = sum(1 for r in records if r["status"] in ("진행", "정기 운영"))
repeat_orgs = len({r["org"] for r in records if r.get("repeat")})
count_line = " · ".join(f"{s['title']} {len(by_sector[s['id']])}건" for s in sectors if by_sector[s["id"]])

summary_text = (
    f"피코쌤(김민구)이 진행했거나 의뢰받은 AI 교육·프레젠테이션 컨설팅 {total}건을 분야별로 정리한 기록입니다. "
    f"{count_line}. 같은 고객사가 다시 맡긴 재의뢰 고객은 {repeat_orgs}곳입니다. "
    "고객사 보호를 위해 기관명은 업종·지역으로만 표기합니다."
)

STATUS_CLASS = {"진행": "st-done", "정기 운영": "st-done", "진행 예정": "st-next", "제안·협의": "st-prop"}

def card(r):
    tags = [r["audience"], r["format"]]
    tag_html = "".join(f"<span>{e(t)}</span>" for t in tags if t)
    rep = '<span class="rp">재의뢰</span>' if r.get("repeat") else ""
    link = (f'<a class="svc" href="{e(r["service"])}">관련 서비스 보기 →</a>' if r.get("service") else "")
    return (
        '<article class="rec">'
        f'<div class="rec-top"><h3>{e(r["org"])}</h3>'
        f'<span class="st {STATUS_CLASS.get(r["status"], "")}">{e(r["status"])}</span>{rep}</div>'
        f'<div class="tags">{tag_html}</div>'
        f'<p>{e(r["summary"])}</p>{link}</article>'
    )

sections_html = []
for s in sectors:
    items = by_sector[s["id"]]
    if not items:
        continue
    sections_html.append(
        f'<section class="section" id="{s["id"]}"><div class="section-inner">'
        f'<p class="eyebrow">{e(s["title"])} · {len(items)}건</p>'
        f'<h2 class="section-title">{e(s["h2"])}</h2>'
        f'<div class="rec-grid">{"".join(card(r) for r in items)}</div></div></section>'
    )

def examples(sector_id, n=3):
    return ", ".join(f"{r['org']}({r['audience']})" for r in by_sector[sector_id][:n])

faqs = [
    ("피코쌤은 어떤 기관에서 AI 강의를 하나요?",
     f"공공기관·지자체, 금융·보험사, 제조·콘텐츠 기업, 상공회의소, 대학, 해외 초청연수까지 다양합니다. 이 페이지에 정리된 기록은 {count_line}입니다."),
    ("공무원·공공기관 대상 AI 특강도 하나요?",
     f"네. 고위직 공무원, 1·2급 승진자, 신입직원까지 직급별로 진행합니다. 예: {examples('public')}."),
    ("금융·보험사 영업 조직 대상 AI 교육 사례가 있나요?",
     f"네. 영업 담당자 실무교육과 리더 대상 특강을 진행했고, 같은 손해보험사에서 재의뢰를 받았습니다. 예: {examples('finance')}."),
    ("AI 교육 말고 프레젠테이션·발표 컨설팅도 의뢰할 수 있나요?",
     "네. 지자체 정책 발표, 국비 확보용 사업 발표, 창업팀 IR 발표, 대학 프레젠테이션 스킬 특강 등 발표 기획부터 코칭까지 함께합니다."),
    ("기관명은 왜 공개하지 않나요?",
     "고객사 보호를 위해 기관명 대신 업종·지역·대상을 표기합니다. 비슷한 조직의 담당자가 자기 상황과 맞는 사례를 찾을 수 있도록 대상과 과제를 구체적으로 적었습니다."),
]
faq_html = "".join(f'<div class="card"><h3>{e(q)}</h3><p>{e(a)}</p></div>' for q, a in faqs)

ld = {
    "@context": "https://schema.org",
    "@graph": [
        {"@type": "WebPage", "@id": URL, "url": URL, "inLanguage": "ko",
         "name": "강의·컨설팅 의뢰 기록 | 피코쌤", "description": summary_text,
         "dateModified": today,
         "about": {"@type": "Person", "@id": f"{SITE}/#person", "name": "피코쌤 (김민구)", "url": SITE},
         "mainEntity": {"@id": f"{URL}#records"}},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "홈", "item": f"{SITE}/"},
            {"@type": "ListItem", "position": 2, "name": "강의·의뢰 기록", "item": URL}]},
        {"@type": "ItemList", "@id": f"{URL}#records", "name": "피코쌤 AI 교육·프레젠테이션 컨설팅 의뢰 기록",
         "numberOfItems": total,
         "itemListElement": [
             {"@type": "ListItem", "position": i + 1,
              "name": f"{r['org']} — {r['audience']} {r['format']}",
              "description": r["summary"]}
             for i, r in enumerate(records)]},
        {"@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]},
    ],
}

nav_links = "".join(f'<a href="#{s["id"]}">{e(s["title"])} {len(by_sector[s["id"]])}</a>' for s in sectors if by_sector[s["id"]])

page = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8">
<!-- Google tag (gtag.js) -->
<script async src="https://www.googletagmanager.com/gtag/js?id=G-SDVHD2TD0K"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){{dataLayer.push(arguments);}}
  gtag('js', new Date());
  gtag('config', 'G-SDVHD2TD0K');
</script>
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>강의·컨설팅 의뢰 기록 — 공공기관·금융·기업 AI 교육 사례 {total}건 | 피코쌤</title>
<meta name="description" content="{e(summary_text)}">
<link rel="canonical" href="{URL}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="피코쌤 PCOSSAM">
<meta property="og:title" content="누가, 어떤 과제로 피코쌤을 찾았나 — 의뢰 기록 {total}건">
<meta property="og:description" content="공공기관·지자체·금융·기업·대학의 AI 교육과 발표 컨설팅 사례를 분야별로 정리했습니다.">
<meta property="og:url" content="{URL}">
<meta property="og:image" content="{SITE}/assets/inline/pcossam-inline-07.jpg">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.ico">
<link rel="stylesheet" href="/services/service.css">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<style>
.hero h1,.hero .lead{{word-break:keep-all}}
.rec-sum{{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px;margin:26px 0 0}}
.rec-sum div{{background:var(--white);border:1px solid var(--line);border-radius:14px;padding:18px}}
.rec-sum b{{display:block;font-size:30px;font-weight:900;color:var(--gold-dark);line-height:1.1}}
.rec-sum span{{font-size:13.5px;color:var(--muted)}}
.rec-jump{{display:flex;flex-wrap:wrap;gap:8px;margin-top:20px}}
.rec-jump a{{font-size:14px;text-decoration:none;padding:7px 14px;border:1px solid var(--line);border-radius:999px;background:var(--white)}}
.rec-jump a:hover{{border-color:var(--gold)}}
.rec-grid{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px}}
.rec{{background:var(--white);border:1px solid var(--line);border-radius:14px;padding:20px 22px}}
.rec-top{{display:flex;flex-wrap:wrap;align-items:center;gap:8px}}
.rec h3{{font-size:17px;margin:0;margin-right:auto;color:var(--ink);word-break:keep-all}}
.st,.rp{{font-size:12px;font-weight:700;padding:3px 9px;border-radius:999px}}
.st-done{{background:#e7f3ea;color:#2f6b3c}}
.st-next{{background:#e6eef7;color:#1a3a5c}}
.st-prop{{background:#f2f2f2;color:#666}}
.rp{{background:var(--gold-soft);color:var(--gold-dark)}}
.tags{{display:flex;flex-wrap:wrap;gap:6px;margin:10px 0 0}}
.tags span{{font-size:12.5px;color:var(--muted);border:1px solid var(--line);border-radius:6px;padding:2px 8px}}
.rec p{{font-size:15px;line-height:1.7;margin:12px 0 0;color:var(--ink);word-break:keep-all}}
.rec .svc{{display:inline-block;margin-top:10px;font-size:13.5px;color:var(--gold-dark);font-weight:700;text-decoration:none}}
.faq-list{{display:grid;gap:14px}}
.faq-list .card h3{{font-size:16px;margin:0 0 8px}}
.faq-list .card p{{margin:0}}
@media(max-width:900px){{.rec-grid{{grid-template-columns:1fr}}.rec-sum div{{padding:12px}}.rec-sum b{{font-size:22px}}}}
</style>
</head>
<body>
<nav class="service-nav"><a class="brand" href="/#hero"><img src="/assets/inline/pcossam-logo.png" alt="PCOSSAM 로고">PCOSSAM</a><div class="nav-actions"><a class="nav-link" href="/#services">서비스</a><a class="nav-cta" href="/#contact">문의하기</a></div></nav>
<main>
  <section class="hero"><div>
    <p class="eyebrow">LECTURE &amp; CONSULTING RECORDS</p>
    <h1>누가, 어떤 과제로 피코쌤을 찾았나</h1>
    <p class="lead">{e(summary_text)}</p>
    <div class="rec-sum">
      <div><b>{total}건</b><span>강의·컨설팅 의뢰 기록</span></div>
      <div><b>{done}건</b><span>진행 완료·정기 운영</span></div>
      <div><b>{repeat_orgs}곳</b><span>재의뢰 고객</span></div>
    </div>
    <div class="rec-jump">{nav_links}</div>
  </div></section>
  {''.join(sections_html)}
  <section class="section" id="faq"><div class="section-inner">
    <h2 class="section-title">자주 묻는 질문</h2>
    <div class="faq-list">{faq_html}</div>
  </div></section>
  <section class="section"><div class="section-inner">
    <h2 class="section-title">우리 조직에 맞는 과정이 궁금하다면</h2>
    <p>대상·시간·풀고 싶은 과제를 알려주시면 위 사례를 바탕으로 맞춤 커리큘럼을 제안합니다.</p>
    <p><a class="nav-cta" href="/lecture-custom-design.html">교육 맞춤 설계 요청</a> &nbsp; <a href="/#contact">바로 문의하기 →</a></p>
  </div></section>
</main><button class="top-button" type="button" aria-label="맨 위로 이동">TOP</button><footer>© PCOSSAM. 생성형 AI 교육과 프레젠테이션 컨설팅. 마지막 업데이트 {today}</footer><script src="/services/service.js"></script>
</body>
</html>
"""

(ROOT / "index.html").write_text(page, encoding="utf-8")
print(f"lectures/index.html 생성: {total}건 ({count_line}), 재의뢰 {repeat_orgs}곳")
