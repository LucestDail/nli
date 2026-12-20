"""스토리 데모(demo.html) 생성 v2 — 스크롤 스냅·배경 그래픽·호버/탭 카드·마스킹·데이터 마퀴.
정적·경량. 실데이터 계산하되 추천/가성비 '값'은 마스킹(제품가치 보호). 출처 32종은 마퀴로 노출.
실행: ./venv/bin/python pipeline/build_demo.py
"""
import json, bisect, collections, yaml

G = json.load(open("data/processed/nli_map.geojson", encoding="utf-8"))
F = [f["properties"] for f in G["features"] if (f["properties"].get("pop_total") or 0) > 0]
DS = yaml.safe_load(open("data/datasets.yml", encoding="utf-8"))["datasets"]
DK = [f"D{i}" for i in range(1, 10)]
SH = {"D1": "의료", "D2": "교육", "D3": "생활편의", "D4": "문화·여가", "D5": "교통", "D6": "안전", "D7": "환경", "D8": "복지", "D9": "반려"}
MET = {"D1": "의료·건강", "D2": "교육·보육", "D3": "생활편의·상업", "D4": "문화·여가·체육", "D5": "교통·이동", "D6": "안전", "D7": "환경·기후", "D8": "복지·돌봄", "D9": "반려·동물"}
IC = {"D1": '<svg class="i" viewBox="0 0 24 24" width="1em" height="1em" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M19 14c1.49-1.46 3-3.21 3-5.5A5.5 5.5 0 0 0 16.5 3c-1.76 0-3 .5-4.5 2-1.5-1.5-2.74-2-4.5-2A5.5 5.5 0 0 0 2 8.5c0 2.3 1.5 4.05 3 5.5l7 7Z"/><path d="M3.22 12H9.5l.5-1 2 4.5 2-7 1.5 3.5h5.27"/></svg>', "D2": '<svg class="i" viewBox="0 0 24 24" width="1em" height="1em" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M22 10v6M2 10l10-5 10 5-10 5z"/><path d="M6 12v5c3 3 9 3 12 0v-5"/></svg>', "D3": '<svg class="i" viewBox="0 0 24 24" width="1em" height="1em" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="8" cy="21" r="1"/><circle cx="19" cy="21" r="1"/><path d="M2.05 2.05h2l2.66 12.42a2 2 0 0 0 2 1.58h9.78a2 2 0 0 0 1.95-1.57l1.65-7.43H5.12"/></svg>', "D4": '<svg class="i" viewBox="0 0 24 24" width="1em" height="1em" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M2 9a3 3 0 0 1 0 6v2a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2v-2a3 3 0 0 1 0-6V7a2 2 0 0 0-2-2H4a2 2 0 0 0-2 2Z"/><path d="M13 5v2M13 17v2M13 11v2"/></svg>', "D5": '<svg class="i" viewBox="0 0 24 24" width="1em" height="1em" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M8 6v6M15 6v6M2 12h19.6M18 18h3s.5-1.7.8-2.8c.1-.4.2-.8.2-1.2 0-.4-.1-.8-.2-1.2l-1.4-5C20.1 6.8 19.1 6 18 6H4a2 2 0 0 0-2 2v10h3"/><circle cx="7" cy="18" r="2"/><path d="M9 18h5"/><circle cx="16" cy="18" r="2"/></svg>', "D6": '<svg class="i" viewBox="0 0 24 24" width="1em" height="1em" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z"/></svg>', "D7": '<svg class="i" viewBox="0 0 24 24" width="1em" height="1em" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M11 20A7 7 0 0 1 9.8 6.1C15.5 5 17 4.48 19 2c1 2 2 4.18 2 8 0 5.5-4.78 10-10 10Z"/><path d="M2 21c0-3 1.85-5.36 5.08-6C9.5 14.52 12 13 13 12"/></svg>', "D8": '<svg class="i" viewBox="0 0 24 24" width="1em" height="1em" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87M16 3.13a4 4 0 0 1 0 7.75"/></svg>', "D9": '<svg class="i" viewBox="0 0 24 24" width="1em" height="1em" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="11" cy="4" r="2"/><circle cx="18" cy="8" r="2"/><circle cx="20" cy="16" r="2"/><path d="M9 10a5 5 0 0 1 5 5v3.5a3.5 3.5 0 0 1-6.84 1.045Q6.52 17.48 4.46 16.84A3.5 3.5 0 0 1 5.5 10Z"/></svg>'}
PURPOSE = {"D1": "아플 때 얼마나 가까운가", "D2": "아이 키우고 배우기 좋은가", "D3": "일상 장보기·편의가 가까운가",
           "D4": "즐기고 쉴 곳이 있는가", "D5": "오가기 편한가", "D6": "안전한가",
           "D7": "환경·기후에 대응돼 있나", "D8": "돌봄이 필요할 때 받쳐주나", "D9": "반려동물과 살기 좋은가"}
COMPUTE = "인구 1만명당·면적 ㎢당 시설 수(공급밀도)와 가장 가까운 시설까지 거리(근접성)를 전국 백분위로 환산해 합산."
IND_BY_DOM = collections.defaultdict(list)
for d in DS:
    IND_BY_DOM[d["domain"]].append(d["name"])
NDONG = len(G["features"])


def nli(p):
    s = [p["score_" + d] for d in DK if p.get("score_" + d) is not None]
    return sum(s) / len(s)


def top_domains(p, n=2):
    ds = sorted(((p["score_" + d], SH[d]) for d in DK if p.get("score_" + d) is not None), reverse=True)[:n]
    return "·".join(d for _, d in ds)


# ── 큐레이션(마스킹해서 보여줄 실데이터) ──
pr = [p for p in F if p.get("price") and (p.get("pop_total") or 0) >= 3000]
nS = sorted(nli(p) for p in pr); pS = sorted(p["price"] for p in pr)
value = sorted(pr, key=lambda p: -(bisect.bisect_left(nS, nli(p)) / len(nS) - bisect.bisect_left(pS, p["price"]) / len(pS)))[:18]
W = {"D1": 1.4, "D2": 2, "D3": 1, "D4": 1.3, "D5": 1, "D6": 1.6, "D7": 1, "D8": 1.2, "D9": 1}
def wn(p):
    s = t = 0
    for d in DK:
        v = p.get("score_" + d)
        if v is not None:
            s += W[d] * v; t += W[d]
    return s / t
rec = sorted([p for p in F if p.get("price") and p["price"] * 3.3058 <= 3000], key=lambda p: -wn(p))[:18]

# ── 진단(사각지대 최다 지자체) ──
Gs = collections.defaultdict(list)
for p in F:
    q = (p.get("full_nm") or "").split()
    if len(q) >= 2:
        Gs[(q[0], q[1])].append(p)
def blindn(L):
    return sum(1 for p in L for d in DK if (p.get("pop_total") or 0) >= 10000 and p.get("score_" + d) is not None and p["score_" + d] <= 20)
nat = {d: sum(p["score_" + d] for L in Gs.values() for p in L if p.get("score_" + d) is not None) /
          sum(1 for L in Gs.values() for p in L if p.get("score_" + d) is not None) for d in DK}
(dsi, dsg), dL = sorted(Gs.items(), key=lambda kv: -blindn(kv[1]))[0]
ddom = {d: sum(p["score_" + d] for p in dL if p.get("score_" + d) is not None) / max(1, len([p for p in dL if p.get("score_" + d) is not None])) for d in DK}
dweak = sorted(((d, round(ddom[d] - nat[d])) for d in DK), key=lambda x: x[1])[:3]
maxa = max(1, max(abs(v) for _, v in dweak))

# ── HTML 조립 ──
STYLE = """
*{box-sizing:border-box;margin:0}
:root{--ink:#17232c;--mid:#4e5c66;--light:#616c77;--terra:#a4583a;--ocean:#173a4b;--green:#2f6b4e;--bg:#f6f5f1;--line:#e6e2da;--line2:#f2efe9}
html{scroll-snap-type:y mandatory;scroll-behavior:smooth;-webkit-overflow-scrolling:touch}
body{font-family:"Pretendard Variable",Pretendard,-apple-system,"Malgun Gothic",sans-serif;color:var(--ink);background:var(--bg);line-height:1.65;-webkit-font-smoothing:antialiased;font-variant-numeric:tabular-nums;overflow-x:hidden}
b,strong{font-weight:600}
svg.i{vertical-align:-.125em;flex-shrink:0}
:focus-visible{outline:2px solid var(--ocean);outline-offset:2px}
.nav{position:fixed;top:0;left:0;right:0;height:56px;display:flex;align-items:center;gap:8px;padding:0 24px;background:var(--ocean);color:#eaf1f2;z-index:100}
.nav .brand{display:flex;align-items:center;gap:10px;font-size:16px}.nav .sp{margin-left:auto;display:flex;gap:4px}
.nav a{color:#d5e0e4;text-decoration:none;font-size:14px;padding:8px 12px;border-radius:8px;white-space:nowrap;transition:background-color .15s,color .15s}
.nav a:hover{background:rgba(255,255,255,.1);color:#fff}
.nav a.p{background:#fff;color:var(--ink);font-weight:500}
@media(max-width:760px){.nav{padding:0 16px}.nav .sp{display:none}}
section{min-height:100vh;scroll-snap-align:start;scroll-snap-stop:always;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center;padding:88px 24px 48px;position:relative;border-bottom:1px solid var(--line)}
section:nth-of-type(even){background:#fff}
.wrap{max-width:900px;width:100%;margin:0 auto}
/* 첫 화면: 글 왼쪽, 실제 화면 오른쪽 */
.s1{text-align:left;align-items:stretch}
.hero{display:grid;grid-template-columns:minmax(0,5fr) minmax(0,7fr);gap:48px;align-items:center;max-width:1320px;width:100%;margin:0 auto}
.shot{border:1px solid var(--line);border-radius:12px;overflow:hidden;background:#fff}
.shot img{display:block;width:100%;height:auto}
.shot figcaption{font-size:12px;color:var(--light);padding:8px 12px;border-top:1px solid var(--line)}
@media(max-width:960px){.hero{grid-template-columns:minmax(0,1fr);gap:32px}.s1{text-align:center}}
.kick{color:var(--mid);font-weight:500;font-size:14px;margin-bottom:12px}
h1{font-size:clamp(30px,4vw,44px);line-height:1.25;font-weight:600;word-break:keep-all}
h2{font-size:clamp(24px,4vw,36px);line-height:1.3;font-weight:600;word-break:keep-all}
.sub{color:var(--mid);font-size:clamp(15px,2vw,18px);margin:16px auto 0;max-width:600px;word-break:keep-all}
.s1 .sub{margin-left:0}
.kpis{display:flex;gap:12px;flex-wrap:wrap;justify-content:center;margin-top:24px}
.s1 .kpis{justify-content:flex-start}
@media(max-width:960px){.s1 .kpis{justify-content:center}.s1 .sub{margin-left:auto}}
.kpi{position:relative;background:#fff;border:1px solid var(--line);border-radius:12px;padding:12px 20px;cursor:help;text-align:left}
.kpi b{display:block;font-size:28px;font-weight:500;color:var(--ink);line-height:1.3}.kpi span{font-size:13px;color:var(--mid)}
.badge{margin-top:16px;font-size:14px;color:var(--mid)}
.domg{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin-top:24px}
.dg{position:relative;background:#fff;border:1px solid var(--line);border-radius:12px;padding:16px 8px;font-size:14px;font-weight:500;cursor:help;transition:border-color .15s}
.dg:hover{border-color:#b8b1a4}.dg>span.i{display:block;font-size:20px;line-height:1;margin-bottom:8px;color:var(--mid)}
/* 호버/탭 카드 */
.tip{position:absolute;left:50%;bottom:calc(100% + 8px);margin-left:-125px;transform:translateY(4px);width:250px;background:var(--ocean);color:#eef4f2;border-radius:10px;padding:12px 16px;font-size:12.5px;font-weight:400;line-height:1.55;text-align:left;opacity:0;pointer-events:none;transition:opacity .15s,transform .15s;z-index:50}
.tip b{color:#fff}.tip .t{font-weight:600;font-size:13px;display:block;margin-bottom:4px}.tip .m{color:#c3d3d8;font-size:12px;margin-top:8px}
.tip::after{content:"";position:absolute;left:50%;margin-left:-6px;top:100%;border:6px solid transparent;border-top-color:var(--ocean)}
.kpi:hover .tip,.dg:hover .tip,.has.open .tip{opacity:1;transform:translateY(0);pointer-events:auto}
/* 가장자리 카드 툴팁 화면밖 잘림 방지 — 좌열은 좌측·우열은 우측 정렬 */
.domg .dg:nth-child(3n+1) .tip{left:0;right:auto;margin-left:0}
.domg .dg:nth-child(3n+1) .tip::after{left:26px;margin-left:0}
.domg .dg:nth-child(3n) .tip{left:auto;right:0;margin-left:0}
.domg .dg:nth-child(3n) .tip::after{left:auto;right:26px;margin-left:0}
.kpis .kpi:first-child .tip{left:0;right:auto;margin-left:0}
.kpis .kpi:first-child .tip::after{left:26px;margin-left:0}
.kpis .kpi:last-child .tip{left:auto;right:0;margin-left:0}
.kpis .kpi:last-child .tip::after{left:auto;right:26px;margin-left:0}
.p{color:var(--terra);font-weight:600}
/* 순위 목록(가구맞춤·가성비) — 값 마스킹 유지, 목록 안에서 스크롤 */
.vmarq{position:relative;max-width:580px;margin:24px auto 0;height:344px;overflow-y:auto;border:1px solid var(--line);border-radius:12px;background:#fff}
.vtrack{display:flex;flex-direction:column}
.vr{display:flex;align-items:center;gap:12px;border-bottom:1px solid var(--line2);padding:12px 16px;text-align:left}
.vr:last-child{border-bottom:0}
.vrk{flex-shrink:0;width:24px;text-align:right;color:var(--light);font-size:13px}
.vnm{font-weight:500;font-size:15px;flex:1;min-width:0}
.vreg{display:block;font-size:12px;color:var(--mid);font-weight:400}
.vsc{text-align:right;font-size:12px;color:var(--mid);white-space:nowrap}
.vsc b{color:var(--ink);font-size:14px}
.vsub{display:block;font-size:12px;color:var(--mid)}
.bars{max-width:480px;margin:24px auto 0;background:#fff;border:1px solid var(--line);border-radius:12px;padding:20px}
.bar{display:flex;align-items:center;gap:12px;margin:8px 0}
.bl{width:104px;flex-shrink:0;text-align:left;font-size:13px;font-weight:500;display:flex;align-items:center;gap:8px}
.bl>span.i{display:inline-flex;color:var(--mid)}
.bt{flex:1;height:12px;background:var(--line2);border-radius:4px;overflow:hidden}
.bf{display:block;height:100%;border-radius:4px;background:var(--terra)}
.bv{width:40px;flex-shrink:0;text-align:right;font-weight:500;font-size:13px;color:var(--terra)}
.btn{text-decoration:none;padding:12px 24px;border-radius:8px;font-weight:500;font-size:15px;border:1px solid var(--ocean);color:var(--ocean);background:#fff;transition:background-color .15s;white-space:nowrap}
.btn.p{background:var(--ocean);color:#fff}
.links{display:grid;grid-template-columns:1fr 1fr;gap:12px;max-width:640px;margin:24px auto 0}
.lc{position:relative;display:block;text-decoration:none;text-align:left;background:#fff;border:1px solid var(--line);border-radius:12px;padding:20px;color:var(--ink);transition:border-color .15s}
.lc:hover{border-color:var(--ocean)}
.lc b{font-size:16px;display:block}.lc .d{font-size:13px;color:var(--mid);display:block;margin-top:4px}
.lc .ar{position:absolute;top:20px;right:20px;color:var(--mid);font-size:16px}
@media(max-width:640px){.links{grid-template-columns:1fr}}
.note{color:var(--mid);font-size:13px;margin-top:16px}.hi{color:var(--terra);font-weight:600}.hg{color:var(--green);font-weight:600}
/* 데이터 출처 32종 */
.marq{margin:24px auto 0;max-width:960px;width:100%;padding:0 24px}
.track{display:flex;flex-wrap:wrap;gap:8px;justify-content:center}
.src{background:#fff;border:1px solid var(--line);border-radius:8px;padding:8px 12px;font-size:13px;font-weight:500}
.src span{color:var(--mid);font-weight:400;font-size:12px}
.foot{text-align:center;color:var(--mid);font-size:12px;padding:24px 20px;scroll-snap-align:none}
@media(max-width:640px){.domg{grid-template-columns:repeat(3,1fr);gap:8px}.dg{padding:12px 4px;font-size:12px}
  .tip{width:210px;margin-left:-105px}.kpi{padding:12px 16px}.kpi b{font-size:22px}
  .vmarq{height:300px}.vnm{font-size:14px}}
"""

DOMG = "".join(
    f'<div class="dg has" tabindex="0"><span class="i">{IC[d]}</span>{MET[d]}'
    f'<div class="tip"><span class="t">{MET[d]}</span>{PURPOSE[d]}. '
    f'<b>지표</b>: {" · ".join(IND_BY_DOM[d])}.<div class="m">산출: {COMPUTE}</div></div></div>'
    for d in DK)

def part(n):
    # 앞자리만 노출, 나머지 * (예: 78→7*, 2258→2***)
    s = str(int(round(n)))
    return s[0] + "*" * (len(s) - 1)

def masq(n):
    # 마스킹: 앞자리+*(제품가치 보호). 호버 공개 없음.
    return f'<span class="p">{part(n)}</span>'

def vrow(rank, name, reg, big, sub):
    return (f'<div class="vr"><span class="vrk">{rank}</span>'
            f'<span class="vnm">{name}<span class="vreg">{reg}</span></span>'
            f'<span class="vsc">{big}<span class="vsub">{sub}</span></span></div>')

def vlist(items):
    # 고정 목록 · 칸 안에서 스크롤
    b = "".join(items)
    return f'<div class="vmarq" tabindex="0" role="region" aria-label="동네 순위 목록"><div class="vtrack">{b}</div></div>'

VREC = vlist([vrow(i, p["full_nm"].split(" ", 1)[1], p["full_nm"].split()[0][:2],
                   f'<b>{masq(wn(p))}점</b>',
                   f'평당 {masq(p["price"] * 3.3058)}만') for i, p in enumerate(rec, 1)])
VVAL = vlist([vrow(i, p["full_nm"].split(" ", 1)[1], p["full_nm"].split()[0][:2],
                   f'<b>살기 {masq(nli(p))}점</b>',
                   f'평당 {masq(p["price"] * 3.3058)}만 · 강점 {top_domains(p)}') for i, p in enumerate(value, 1)])
DBARS = "".join(
    f'<div class="bar"><span class="bl"><span class="i">{IC[d]}</span>{SH[d]}</span>'
    f'<span class="bt"><span class="bf" style="width:{abs(v)/maxa*100:.0f}%"></span></span>'
    f'<span class="bv">{v}</span></div>' for d, v in dweak)

# 데이터 출처(32종)
srcs = [f'<span class="src">{d["name"]} <span>· {d["source"]}</span></span>' for d in DS]
row1 = "".join(srcs)

BODY = f"""
<div class="nav"><span class="brand"><svg viewBox="0 0 20 20" width="20" height="20" aria-hidden="true"><rect x="1" y="1" width="8" height="8" rx="2" fill="#2f6b4e"/><rect x="11" y="1" width="8" height="8" rx="2" fill="#6f9e86"/><rect x="1" y="11" width="8" height="8" rx="2" fill="#d4a056"/><rect x="11" y="11" width="8" height="8" rx="2" fill="#b0603f"/></svg><b class="brand-lb">동네살기지수</b></span>
  <div class="sp">
    <a href="index.html"><span class="lb">지도</span></a>
    <a href="index.html#v=find"><span class="lb">내 동네 찾기</span></a>
    <a href="index.html#v=insight"><span class="lb">인사이트</span></a>
    <a class="p" href="mailto:lucestdail@kakao.com?subject=%5B%EB%8F%99%EB%84%A4%EC%82%B4%EA%B8%B0%EC%A7%80%EC%88%98%5D%20%EB%AC%B8%EC%9D%98"><span class="lb">문의</span></a>
  </div></div>

<section class="s1"><div class="hero"><div class="rev"><div class="kick">공공데이터로 답하다</div>
  <h1>어디가 살기 좋은 동네일까?<br>전국 {NDONG:,}개 읍면동을 비교합니다</h1>
  <div class="sub">아파트값만 보면 모릅니다. 의료·교육·교통·안전·복지까지,<br>전국 읍면동을 <b>9가지 생활 도메인</b>으로 채점하고<br><b>아파트 실거래가·대중교통 소요시간</b>까지 결합했습니다.</div>
  <div class="kpis">
    <div class="kpi has" tabindex="0"><b>{NDONG:,}</b><span>읍면동</span><div class="tip"><span class="t">전국 읍면동(행정동)</span>실제 생활권 단위. 시군구(약 250개)보다 <b>14배 정밀</b>한 해상도로 채점.</div></div>
    <div class="kpi has" tabindex="0"><b>9</b><span>생활 도메인</span><div class="tip"><span class="t">9개 생활 도메인</span>의료·교육·생활편의·문화여가·교통·안전·환경·복지·반려. 삶에 매일 닿는 영역으로 종합.</div></div>
    <div class="kpi has" tabindex="0"><b>{len(DS)}</b><span>공공데이터 지표</span><div class="tip"><span class="t">32개 공공데이터 지표</span>9개 도메인을 32종 공개 데이터로 정량화. 100% 재현 가능.</div></div>
  </div>
  <div class="badge">아파트 실거래가와 대중교통 소요시간도 함께 봅니다</div>
  <div class="note">아래로 넘겨 살펴보세요</div></div>
  <figure class="shot"><img src="assets/preview.jpg" width="1440" height="900" alt="동네살기지수 지도 화면. 서울 강남구 역삼1동을 고르면 종합 지수 69.1, S등급, 도메인별 점수와 시설 수가 오른쪽 패널에 나옵니다"><figcaption>지도 화면 · 강남구 역삼1동 상세</figcaption></figure></div></section>

<section class="s2"><div class="wrap rev"><div class="kick">무엇으로 재나</div>
  <h2>'살기 좋음'은 9가지입니다</h2>
  <div class="sub">집값·평수로는 안 보입니다.<br>병원이 가까운지, 아이 학교·안전은, 버스는 자주 오는지<br>매일의 삶을 만드는 건 이 <b>9가지</b>입니다.</div>
  <div class="domg">{DOMG}</div></div></section>

<section class="s3"><div class="wrap rev"><div class="kick">당신에게 맞는</div>
  <h2>가구에 맞는 동네는 다릅니다</h2>
  <div class="sub">육아 가구라면 교육·안전·의료를 더 중요하게<br>가중치를 바꿔 다시 계산합니다.</div>
  {VREC}</div></section>

<section class="s4"><div class="wrap rev"><div class="kick">가격 대비</div>
  <h2>싸고 살기 좋은 곳이 있다</h2>
  <div class="sub"><span class="hg">살기지수는 높은데 아파트값은 낮은</span> 가성비 동네<br>비싼 동네가 꼭 살기 좋은 건 아닙니다.</div>
  {VVAL}</div></section>

<section class="s5"><div class="wrap rev"><div class="kick">지역 진단</div>
  <h2>우리 지역, 뭐가 부족할까?</h2>
  <div class="sub">인구는 많은데 특정 생활 인프라가 하위 20%인<br><span class="hi">사각지대</span>를 찾아냅니다. 시설 입지·예산 배분의 근거.</div>
  <div class="bars"><div style="text-align:left;font-weight:500;margin-bottom:12px">가장 부족한 3개 영역 <span style="color:var(--mid);font-weight:400;font-size:12px">(전국 평균 대비 부족폭)</span></div>{DBARS}</div></div></section>

<section class="s6"><div class="wrap rev"><div class="kick">믿을 수 있나</div>
  <h2>100% 공공데이터 · 투명·재현</h2>
  <div class="sub">{len(DS)}개 지표 모두 공개된 공공데이터입니다.<br>출처는 아래와 같습니다.</div></div>
  <div class="marq"><div class="track">{row1}</div></div>
  <div class="wrap rev"><div class="note">점수는 전국 읍면동 상대평가(백분위) 기반 참고용입니다.</div></div></section>

<section class="s7" style="min-height:88vh"><div class="wrap rev">
  <h2>이제 직접 확인해보세요</h2>
  <div class="sub">데모는 여기까지. 실제 데이터·수치는 도구에서 직접.</div>
  <div class="links">
    <a class="lc" href="index.html"><b>지도</b><span class="d">전국을 9도메인으로 · 동별 색칠 · 11종 시설 · 클릭 상세</span><span class="ar">→</span></a>
    <a class="lc" href="index.html#v=find"><b>내 동네 찾기</b><span class="d">가구·예산·통근 맞춤 추천 + 가성비 + 순위</span><span class="ar">→</span></a>
    <a class="lc" href="index.html#v=insight"><b>우리 지역 진단</b><span class="d">취약 도메인·사각지대 동 진단 + 통계 분석</span><span class="ar">→</span></a>
    <a class="lc" href="mailto:lucestdail@kakao.com?subject=%5B%EB%8F%99%EB%84%A4%EC%82%B4%EA%B8%B0%EC%A7%80%EC%88%98%5D%20%EB%AC%B8%EC%9D%98"><b>문의</b><span class="d">프로젝트 관련 연락</span><span class="ar">→</span></a>
  </div>
  <div class="foot" style="margin-top:32px">동네살기지수(NLI) · 공공데이터로 만든 읍면동 생활여건 지수</div></div></section>
"""

JS = """
<script>
// 진입 시 항상 최상단(모바일 스냅/스크롤복원이 2번째 섹션으로 튀는 것 방지)
history.scrollRestoration='manual';
addEventListener('load',()=>scrollTo(0,0));setTimeout(()=>scrollTo(0,0),0);
// 모바일 탭 카드: .has 클릭 시 open 토글(터치 기기)
document.querySelectorAll('.has').forEach(el=>{
  el.addEventListener('click',ev=>{ev.stopPropagation();
    const was=el.classList.contains('open');
    document.querySelectorAll('.has.open').forEach(x=>x.classList.remove('open'));
    if(!was)el.classList.add('open');});
});
document.addEventListener('click',()=>document.querySelectorAll('.has.open').forEach(x=>x.classList.remove('open')));
</script>
"""

HTML = ("<!doctype html><html lang=ko><head><meta charset=utf-8>"
        "<meta name=viewport content=\"width=device-width,initial-scale=1\">"
        "<link rel=stylesheet href=\"https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable.min.css\">"
        "<title>동네살기지수 — 어디가 살기 좋을까?</title>"
        "<meta name=description content=\"공공데이터로 전국 읍면동을 9가지 생활 도메인으로 채점. 살기지수 × 아파트값 × 대중교통.\">"
        "<meta property=\"og:title\" content=\"동네살기지수 — 어디가 살기 좋을까?\">"
        "<meta property=\"og:description\" content=\"전국 읍면동을 9가지로 채점 · 살기지수 × 아파트값. 나에게 맞는 동네 찾기.\">"
        "<meta property=\"og:image\" content=\"https://lucestdail.github.io/nli/assets/og.png\">"
        "<meta property=\"og:image:width\" content=\"1200\"><meta property=\"og:image:height\" content=\"630\">"
        "<meta property=\"og:type\" content=\"website\">"
        "<meta name=\"twitter:card\" content=\"summary_large_image\"><meta name=\"twitter:image\" content=\"https://lucestdail.github.io/nli/assets/og.png\">"
        f"<style>{STYLE}</style></head><body>{BODY}{JS}</body></html>")

open("demo.html", "w", encoding="utf-8").write(HTML)
print(f"생성: demo.html ({len(HTML)//1024}KB) · 스냅·툴팁·마스킹·출처 {len(DS)}종 · 진단 {dsi} {dsg} 사각지대 {blindn(dL)}")
