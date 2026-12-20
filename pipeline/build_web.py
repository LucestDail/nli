"""동네살기지수 NLI — 배포용 SPA 대시보드 빌더 (모던 디자인 + 자동완성).
입력: data/processed/nli_map.geojson · 출력: nli_map.html(경계 인라인) + nli_points.json(옆 파일, 지연로딩)
재생성: ./venv/bin/python build_web.py
"""
import os, shutil, yaml
from collections import defaultdict as _dd

_DS = yaml.safe_load(open("data/datasets.yml", encoding="utf-8"))["datasets"]
_DOMNAME = {"D1":"의료·건강","D2":"교육·보육","D3":"생활편의·상업","D4":"문화·여가·체육","D5":"교통·이동","D6":"안전","D7":"환경·기후","D8":"복지·돌봄","D9":"반려·동물"}
_BASE = [("행정동 경계·인구·연령비중", "SGIS 통계지리정보(통계청)", "2025 2분기"),
         ("주택 — 아파트비율·노후주택비율", "SGIS 통계지리정보(통계청)", "2025 2분기"),
         ("아파트 실거래 평당가", "국토교통부 실거래가", "2026")]
def _srow(nm, src, up):
    return '<tr><td>%s</td><td>%s</td><td class="up">%s</td></tr>' % (nm, src, up or "\u2014")
_rows = '<tr class="grp"><td colspan="3">\uae30\ubc18 \ub370\uc774\ud130</td></tr>' + "".join(_srow(*b) for b in _BASE)
_byd = _dd(list)
for _x in _DS: _byd[_x.get("domain")].append(_x)
for _d in ["D1","D2","D3","D4","D5","D6","D7","D8","D9"]:
    if _d not in _byd: continue
    _rows += '<tr class="grp"><td colspan="3">%s %s</td></tr>' % (_d, _DOMNAME[_d])
    for _x in _byd[_d]:
        _rows += _srow(_x.get("name"), _x.get("source"), _x.get("updated"))
sources_html = '<table class="srctbl"><thead><tr><th>\uc790\ub8cc</th><th>\ucd9c\ucc98</th><th>\uc2dc\uc810</th></tr></thead><tbody>' + _rows + '</tbody></table>'

geojson = open("data/processed/nli_map.geojson", encoding="utf-8").read()
# 시설포인트(약 25MB)는 인라인하지 않고 배포 산출물 옆에 두어 지연로딩(fetch). 초기 로딩 경량화.

TEMPLATE = r'''<!DOCTYPE html>
<html lang="ko"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>동네살기지수 NLI · 어디가 살기 좋은 동네인가</title>
<meta name="description" content="공공데이터로 전국 3,559개 읍면동을 9개 생활 도메인 32개 지표로 정량화 · 아파트 실거래가까지 결합한 '살기지수 × 가격' 대시보드">
<meta property="og:type" content="website">
<meta property="og:title" content="동네살기지수 NLI — 어디가 살기 좋은 동네인가">
<meta property="og:description" content="전국 3,559개 읍면동 · 9도메인 32지표 + 아파트 실거래가. 가성비 좋은 동네를 찾아보세요.">
<meta property="og:site_name" content="동네살기지수 NLI">
<meta property="og:image" content="https://lucestdail.github.io/nli/assets/og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="동네살기지수 NLI">
<meta name="twitter:description" content="전국 읍면동 살기지수 × 아파트값 · 가성비 동네 찾기">
<meta name="twitter:image" content="https://lucestdail.github.io/nli/assets/og.png">
<meta name="theme-color" content="#173a4b">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect x='2' y='2' width='13' height='13' rx='3' fill='%232f6b4e'/%3E%3Crect x='17' y='2' width='13' height='13' rx='3' fill='%236f9e86'/%3E%3Crect x='2' y='17' width='13' height='13' rx='3' fill='%23d4a056'/%3E%3Crect x='17' y='17' width='13' height='13' rx='3' fill='%23b0603f'/%3E%3C/svg%3E">

<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css"/>
<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable.min.css"/>
<style>
 :root{--aside-w:262px;
  /* 강조색은 --ocean 하나. --sky는 링크·포커스용 같은 색, --sage는 호버 테두리용 중성색, --terra는 주의 표시에만 */
  --ocean:#173a4b;--ocean2:#22586c;--sky:#173a4b;--sage:#b8b1a4;--terra:#a4583a;--amber:#d4a056;
  --bg:#f6f5f1;--card:#ffffff;--ink:#17232c;--mid:#4e5c66;--light:#616c77;--line:#e6e2da;--line2:#f2efe9;
  --sans:"Pretendard Variable",Pretendard,-apple-system,BlinkMacSystemFont,"Noto Sans KR",sans-serif;
  --r:12px;--r-lg:14px;--r-xl:16px;
  --sh:none;--sh2:0 8px 24px -12px rgba(20,30,40,.22);
  --grad:var(--ocean);}
 *{box-sizing:border-box}
 html,body{margin:0;height:100%;font-family:var(--sans);color:var(--ink);background:var(--bg);line-height:1.55;-webkit-font-smoothing:antialiased;font-variant-numeric:tabular-nums}
 b,strong{font-weight:600}
 svg.i{vertical-align:-.125em;flex-shrink:0}
 :focus-visible{outline:2px solid var(--ocean);outline-offset:2px}
 #app{display:flex;flex-direction:column;height:100%}
 nav{background:var(--ocean);color:#eaf1f2;display:flex;align-items:center;gap:8px;padding:0 24px;height:56px;flex-shrink:0;position:relative;z-index:1000;border-bottom:1px solid rgba(255,255,255,.06)}
 nav .logo{width:20px;height:20px;display:flex;flex-shrink:0}
 nav .brand{font-weight:600;font-size:16px;margin:0 20px 0 10px;white-space:nowrap;color:#fff}
 nav .brand small{font-weight:400;opacity:.6;font-size:12px;margin-left:6px}
 nav .tab{padding:8px 16px;border-radius:8px;cursor:pointer;font-size:14px;font-weight:500;color:#b7c8ce;transition:background-color .15s,color .15s}
 nav .tab:hover{background:rgba(255,255,255,.08);color:#fff}
 nav .tab.on{background:rgba(255,255,255,.14);color:#fff}
 .tabs{display:flex;align-items:center;gap:2px}
 .iseg{display:flex;gap:6px;padding:9px 16px;background:#fff;border-bottom:1px solid var(--line);flex-shrink:0;z-index:90}
 .iseg button{padding:8px 16px;border:1px solid var(--line);background:#fff;border-radius:999px;cursor:pointer;font-size:13px;font-family:var(--sans);color:var(--mid);font-weight:600;transition:background-color .15s,border-color .15s,color .15s}
 .iseg button.on{background:var(--ocean);color:#fff;border-color:var(--ocean)}
 .gsearch{margin-left:auto;position:relative}
 .gsearch input{padding:9px 15px 9px 34px;border:0;border-radius:999px;font-size:13px;width:250px;background:rgba(255,255,255,.14);color:#fff;font-family:var(--sans);transition:background-color .15s,border-color .15s,color .15s}
 .gsearch input::placeholder{color:#9fb6bf}.gsearch input:focus{background:#fff;color:var(--ink);width:290px;outline:none}
 .gsearch::before{content:"⌕";position:absolute;left:12px;top:50%;transform:translateY(-50%);color:#9fb6bf;font-size:16px;pointer-events:none}
 .gsearch input:focus + .ac,.gsearch:focus-within::before{color:var(--mid)}
 .ac{position:absolute;top:44px;right:0;width:300px;background:#fff;border-radius:var(--r);box-shadow:var(--sh2);overflow:hidden;display:none;z-index:1200;border:1px solid var(--line)}
 .ac-item{padding:10px 14px;font-size:13px;cursor:pointer;display:flex;justify-content:space-between;align-items:center;gap:8px;color:var(--ink)}
 .ac-item:hover{background:var(--line2)}
 .view{flex:1;overflow:auto;min-height:0}
 .view.map{overflow:hidden;position:relative;display:flex}
 .wrap{max-width:1220px;margin:0 auto;padding:16px 32px 32px}
 .hero-t{font-family:var(--serif);font-size:38px;font-weight:600;letter-spacing:-.5px;margin:0 0 6px;color:var(--ocean);line-height:1.1}
 h2{font-size:22px;font-weight:600;margin:0 0 4px;color:var(--ink)}
 .sub{color:var(--mid);font-size:13.5px;margin-bottom:16px;max-width:640px;word-break:keep-all}
 .kpis{display:grid;grid-template-columns:repeat(4,1fr);gap:16px;margin-bottom:30px}
 .kpi{background:var(--card);border:1px solid var(--line);border-radius:var(--r-lg);padding:20px;box-shadow:var(--sh);position:relative;overflow:hidden}
  .kpi b{display:block;font-size:32px;font-weight:500;color:var(--ink);line-height:1.1}
 .kpi span{color:var(--mid);font-size:12.5px;font-weight:500}
 .dkpi{display:grid;grid-template-columns:repeat(2,1fr);gap:14px;margin-top:16px}
 .recgrid{display:grid;grid-template-columns:repeat(2,1fr);gap:12px}
 .grid2{display:grid;grid-template-columns:1fr 1fr;gap:20px}
 .card{background:var(--card);border:1px solid var(--line);border-radius:var(--r-lg);padding:20px}
 .domcard{margin-bottom:0}
 .domgrid{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}
 .domcell{border:1px solid var(--line);border-radius:14px;padding:14px 15px;cursor:pointer;transition:border-color .15s;background:#fff}
 .domcell:hover{border-color:var(--sage)}
 .domhd{display:flex;align-items:center;gap:11px;margin-bottom:9px}
 .domic{width:38px;height:38px;border-radius:11px;display:flex;align-items:center;justify-content:center;font-size:19px;flex-shrink:0}
 .domhd b{font-size:14.5px;color:var(--ink);display:block;line-height:1.2}
 .domn{font-size:11.5px;color:var(--mid);font-weight:600}
 .domtags{display:flex;flex-wrap:wrap;gap:5px}
 .domtags span{font-size:11px;color:var(--mid);background:var(--line2);border-radius:6px;padding:3px 8px;white-space:nowrap}
 @media(max-width:820px){.domgrid{grid-template-columns:repeat(2,1fr)}}
 @media(max-width:560px){.domgrid{grid-template-columns:1fr}}
 .valgrid{display:grid;grid-template-columns:repeat(3,1fr);gap:9px}
 .valcell{display:flex;justify-content:space-between;align-items:center;border:1px solid var(--line);border-radius:10px;padding:7px 11px;cursor:pointer;transition:border-color .15s,background-color .15s;background:#fff}
 .valcell:hover{border-color:var(--sage);background:#faf9f6}
 .faccell{flex-direction:column;align-items:flex-start;gap:4px}.faccell .valv{text-align:left;margin-left:0;white-space:normal}
 .valnm{font-size:12.5px;color:var(--ink)}.valnm span{display:block;font-size:10px;color:var(--light);margin-top:0}
 .valv{text-align:right;font-size:13px;white-space:nowrap}.valv b{color:var(--ocean)}.valv i{display:block;font-style:normal;font-size:11px;color:var(--terra);font-weight:600;margin-top:1px}
 @media(max-width:820px){.valgrid{grid-template-columns:repeat(2,1fr)}}
 @media(max-width:560px){.valgrid,.recgrid{grid-template-columns:1fr}
 #recHouseSeg{flex-wrap:wrap}#recHouseSeg button{flex:1 1 28%;padding:8px 3px}
 .valcell{flex-wrap:wrap;gap:4px}.valcell .valv{margin-left:auto}}
 /* 경로 모달 */
 .rmodal{position:fixed;inset:0;z-index:3000;background:rgba(20,26,20,.42);display:flex;align-items:center;justify-content:center;padding:20px;animation:vin .18s}
 .rmbox{background:#fff;border-radius:var(--r-lg);box-shadow:var(--sh2);width:420px;max-width:100%;max-height:82vh;overflow:auto;padding:20px}
 .rmhd{display:flex;justify-content:space-between;align-items:center;margin-bottom:10px}
 .rmhd b{font-size:16px;color:var(--ink)}.rmclose{cursor:pointer;color:var(--light);font-size:20px;line-height:1}
 .mbody{font-size:13px;line-height:1.72;color:var(--ink)}.mbody h4{font-weight:600;margin:16px 0 4px;font-size:13.5px;color:var(--ocean)}.mbody h4:first-child{margin-top:2px}.mbody p{margin:0 0 4px;color:var(--mid)}.mbody ul{margin:4px 0;padding-left:18px}.mbody li{margin:4px 0;color:var(--mid)}.mbody b{color:var(--ink)}.mbody code{background:var(--line2);padding:1px 5px;border-radius:4px;font-size:12px}
 .srcnote{font-size:12.5px;color:var(--mid);margin:0 0 12px}
 .srctbl{width:100%;border-collapse:collapse;font-size:12px}
 .srctbl th{text-align:left;background:#f3efe8;color:var(--mid);font-size:11px;padding:6px 9px;position:sticky;top:0;z-index:1}
 .srctbl td{padding:6px 9px;border-bottom:1px solid var(--line2);vertical-align:top}
 .srctbl td.up{color:var(--light);white-space:nowrap}
 .srctbl tr.grp td{background:#faf6ee;font-weight:600;color:var(--ocean);font-size:11.5px;padding-top:9px}
 .rmsum{background:var(--line2);border-radius:11px;padding:11px 13px;font-size:13.5px;margin-bottom:14px}
 .rmsum b{color:var(--ocean);font-size:16px}
 .rmleg{display:flex;gap:11px;padding:9px 0;border-bottom:1px solid var(--line2)}
 .rmleg:last-child{border-bottom:0}
 .rmic{width:32px;height:32px;border-radius:8px;display:flex;align-items:center;justify-content:center;font-size:18px;flex-shrink:0;background:var(--line2)}
 .rmleg .rmt{font-size:13px;font-weight:600;color:var(--ink)}
 .rmst{font-size:11.5px;color:var(--mid);margin-top:2px}.rmst span{color:var(--light)}
 .rmfoot{font-size:10.5px;color:var(--light);margin-top:12px;text-align:center}
 .card h3{font-weight:600;margin:0 0 16px;font-size:16px;color:var(--ink)}
 .barrow{display:flex;align-items:center;gap:10px;font-size:12.5px;margin:6px 0}
 .barrow .nm{width:120px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;color:var(--mid)}
 .barrow .bar{flex:1;height:8px;background:var(--line2);border-radius:6px;overflow:hidden}
 .barrow .bar>span{display:block;height:100%;border-radius:6px}.barrow .v{width:38px;text-align:right;font-weight:600}
 .place{display:flex;justify-content:space-between;align-items:center;padding:9px 11px;border-radius:11px;cursor:pointer;transition:background-color .15s,border-color .15s,color .15s}
 .place:hover{background:var(--line2)}
 table{width:100%;border-collapse:collapse;font-size:13px}
 th,td{padding:10px 11px;border-bottom:1px solid var(--line2);text-align:left}
 th{color:var(--mid);font-size:12px;font-weight:500;position:sticky;top:0;background:#fff}
 td.n{text-align:right;font-variant-numeric:tabular-nums}
 tbody tr{cursor:pointer}tbody tr:hover td{background:var(--line2)}
 table.heat td,table.heat th{padding:5px 7px;border:2px solid #fff;font-size:11px;text-align:center}table.heat{border-collapse:separate}
 .g{display:inline-flex;align-items:center;justify-content:center;min-width:24px;height:24px;border-radius:7px;color:#fff;font-weight:600;font-size:12px;padding:0 5px}
 select,input[type=text],input[type=number]{padding:9px 12px;border:1px solid var(--line);border-radius:11px;font-size:13px;background:#fff;font-family:var(--sans);color:var(--ink);transition:background-color .15s,border-color .15s,color .15s}
 select:focus,input:focus{outline:none;border-color:var(--sky)}
 button.btn{padding:8px 16px;border:1px solid var(--line);background:#fff;border-radius:8px;cursor:pointer;font-size:13px;font-family:var(--sans);color:var(--ink);font-weight:500;transition:background-color .15s,border-color .15s,color .15s}
 button.btn:hover{border-color:var(--sage);background:#faf9f6}
 button.btn.on{background:var(--ocean);color:#fff;border-color:var(--ocean);font-weight:600}
 aside{width:var(--aside-w);background:#faf9f6;border-right:1px solid var(--line);overflow-y:auto;padding:16px;flex-shrink:0}
 aside::-webkit-scrollbar{width:5px}
 aside .sec{margin-bottom:16px;padding-bottom:16px;border-bottom:1px solid var(--line)}
 aside .sec:last-child{border-bottom:0;margin-bottom:0;padding-bottom:0}
 aside h3{margin:0 0 8px;font-size:12px;color:var(--mid);font-weight:500}
 aside select{width:100%;padding:6px 9px}
 .fld{font-size:11px;color:var(--mid);font-weight:600;margin-bottom:4px}
 .wpanel{background:#fff;border:1px solid var(--line);border-radius:10px;padding:8px}
 .msliders{margin:6px 0 5px}
 .msliders .rng{margin:0;gap:7px}.msliders .rng label{width:50px;font-size:11px;color:var(--ink)}.msliders .rng input{flex:1;height:3px}.msliders .rng b{width:20px;font-size:10.5px}
 button.btn.ghost{width:100%;font-size:11.5px;padding:4px;color:var(--mid);border-radius:8px}
 .seg{display:flex;background:var(--line2);border-radius:10px;padding:3px;gap:2px}
 .seg button{flex:1;padding:6px 3px;border:0;background:transparent;border-radius:8px;font-size:12px;cursor:pointer;font-family:var(--sans);color:var(--mid);font-weight:500;transition:background-color .15s,border-color .15s,color .15s}
 .seg button.on{background:#fff;color:var(--ocean);font-weight:600;box-shadow:inset 0 0 0 1px var(--line)}
 #map{flex:1}
 .legend{display:grid;grid-template-columns:1fr 1fr;gap:1px 8px}
 .maptitle{position:absolute;top:12px;left:50%;transform:translateX(-50%);z-index:500;background:#fff;border:1px solid var(--line);border-radius:8px;padding:6px 16px;font-size:13px;font-weight:500;color:var(--ink);pointer-events:none;white-space:nowrap}
 .legend i{width:10px;height:10px;display:inline-block;margin-right:6px;vertical-align:-1px;border-radius:3px}.legend div{font-size:10.5px;color:var(--mid);white-space:nowrap}
 .detail{position:absolute;top:18px;right:18px;z-index:900;width:320px;max-height:calc(100% - 36px);overflow:auto;background:#fff;border-radius:var(--r-lg);box-shadow:var(--sh2);padding:20px;font-size:13px;border:1px solid var(--line)}
 .detail h4{margin:0 0 4px;font-size:20px;color:var(--ink);font-weight:600;line-height:1.25}
 .muted{color:var(--mid);font-size:12px}
 .bar{height:8px;background:var(--line2);border-radius:5px;overflow:hidden;margin:4px 0}.bar>span{display:block;height:100%;border-radius:5px}
 .dom{margin-top:10px;padding-top:10px;border-top:1px solid var(--line2)}.dom .hd{display:flex;justify-content:space-between;font-weight:600;font-size:13px}
 .ev{font-size:12px;color:var(--mid);margin-top:2px}.warn{color:var(--terra);font-weight:600}
 .swrap{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin:12px 0 4px;padding:11px;background:var(--line2);border-radius:12px}
 .slbl{font-size:11px;font-weight:500;color:var(--mid);margin-bottom:8px}
 .dchip{display:inline-flex;align-items:center;gap:3px;font-size:11px;background:#fff;border:1px solid var(--line);border-radius:8px;padding:3px 7px;margin:0 4px 4px 0;cursor:pointer;transition:background-color .15s,border-color .15s,color .15s;color:var(--ink)}
 .dchip:hover{border-color:var(--sage)}.dchip b{font-size:12px}.dchip i{font-style:normal;font-weight:600;margin-left:1px}
 .dsecs{margin-top:6px}
 .close{float:right;cursor:pointer;color:var(--light);font-size:18px;line-height:1}
 .rng{display:flex;align-items:center;gap:10px;margin:7px 0}.rng label{width:84px;font-size:12px;color:var(--mid)}.rng input{flex:1}.rng b{width:26px;text-align:right;font-size:12px;color:var(--ocean);font-weight:600}
 .heart{cursor:pointer;font-size:16px;color:var(--mid)}
 .ptchip{display:inline-flex;align-items:center;gap:6px;padding:4px 8px;margin:2px 4px 2px 0;border:1px solid var(--line);border-radius:8px;font-size:11.5px;cursor:pointer;color:var(--mid);background:#fff;transition:background-color .15s,border-color .15s,color .15s;user-select:none}
 .ptchip:hover{border-color:var(--sage);color:var(--ink)}
 .ptchip.on{background:var(--ocean);color:#fff;border-color:var(--ocean)}
 .ptchip .dot{width:10px;height:10px;border-radius:50%;display:inline-block;flex-shrink:0}
 .foot{color:var(--light);font-size:10.5px;padding:9px 26px;text-align:center;border-top:1px solid var(--line);line-height:1.45;flex-shrink:0}
 .flex{display:flex;gap:10px;align-items:center;flex-wrap:wrap}
 input[type=range]{accent-color:var(--ocean);height:4px}
 ::-webkit-scrollbar{width:10px;height:10px}::-webkit-scrollbar-thumb{background:#d9d1c3;border-radius:10px;border:2px solid var(--bg)}
 /* 커스텀 셀렉트 (네이티브 select 대체) */
 .csel{position:relative;display:inline-block;min-width:132px;vertical-align:middle}
 aside .csel,.wpanel .csel{display:block;width:100%;min-width:0}
 .csel-trig{width:100%;padding:8px 30px 8px 11px;border:1px solid var(--line);border-radius:9px;background:#fff;font-size:13px;cursor:pointer;color:var(--ink);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;transition:border-color .15s,box-shadow .15s;font-family:var(--sans)}
 .csel-trig::after{content:'';position:absolute;right:13px;top:47%;width:7px;height:7px;border-right:1.6px solid var(--light);border-bottom:1.6px solid var(--light);transform:translateY(-50%) rotate(45deg);transition:transform .22s}
 .csel:hover .csel-trig{border-color:var(--sage)}
 .csel.open .csel-trig{border-color:var(--ocean)}
 .csel.open .csel-trig::after{transform:translateY(-20%) rotate(-135deg)}
 .csel-pan{position:absolute;top:calc(100% + 5px);left:0;right:0;min-width:100%;background:#fff;border:1px solid var(--line);border-radius:11px;box-shadow:var(--sh2);z-index:1500;max-height:300px;overflow:auto;padding:5px;opacity:0;transform:translateY(-4px);pointer-events:none;transition:opacity .15s ease,transform .15s ease}
 .csel.open .csel-pan{opacity:1;transform:none;pointer-events:auto}
 .csel-it{padding:8px 11px;border-radius:7px;font-size:13px;cursor:pointer;color:var(--ink);white-space:nowrap;transition:background .12s}
 .csel-it:hover{background:var(--line2)}.csel-it.on{background:#e8ecee;color:var(--ocean);font-weight:600}
 .ac-none{padding:11px 13px;font-size:13px;color:var(--mid);text-align:center}
 /* 반응형 애니메이션 */
 @keyframes vin{from{opacity:0;transform:translateY(4px)}to{opacity:1;transform:none}}
 .detail{animation:vin .18s ease}
 .card>.flex{align-items:center}
 /* 분석(stats) 대시보드 — 2열 그리드로 스크롤 최소화 */
 .statwrap{max-width:1340px}
 .statdash{display:grid;grid-template-columns:1fr 1fr;gap:16px;align-items:start;margin-top:4px}
 .statdash .card{margin:0}
 .statdash .card h3{margin:0 0 6px}
 .statdash .mini{font-size:11.5px;color:var(--mid);margin-bottom:9px;line-height:1.5}
 .statdash table.heat td,.statdash table.heat th{padding:4px 5px;font-size:10.5px}
 @media(max-width:1080px){.statdash{grid-template-columns:1fr}}
 .inswrap{max-width:1560px;padding-left:26px;padding-right:26px}
 .statwrap.inswrap{max-width:1560px}
 /* 진단 무스크롤 대시보드: 좌 리포트 · 우 순위표(각자 내부 스크롤) */
 .diagdash{display:grid;grid-template-columns:1fr minmax(0,440px);gap:16px;align-items:stretch}
 .diagdash>.card{height:calc(100vh - 250px);min-height:380px;overflow:auto}
 @media(max-width:900px){.diagdash{grid-template-columns:1fr}.diagdash>.card{height:auto}.diagdash>.card:first-child{max-height:56vh}}
 @media(max-width:560px){#diagTable .mhide{display:none}#diagTable td,#diagTable th{padding:7px 5px;font-size:12px}}
 /* 통계 모달 대시보드 그리드 — 카드 세로 고정높이 + 내부 스크롤(내용 부족해도 배경 카드는 채움, 넘치면 카드 안에서 스크롤) */
 .statgrid{display:flex;flex-wrap:wrap;gap:14px;margin-top:16px;align-items:stretch}
 .statgrid .sc{flex:1 1 320px;display:flex;flex-direction:column;background:#faf8f4;border:1px solid var(--line);border-radius:14px;padding:15px 16px;min-width:0}
 .statgrid .sc.wide{flex:2 1 520px}
 .statgrid .sc.full,.statgrid .sc.span2{flex-basis:100%}
 .scb{flex:1 1 auto;min-width:0}
 .statgrid td[title]{cursor:pointer}
 #dsScatterBox{position:relative}#dsScatterBox circle{cursor:pointer}
 .dstip{position:absolute;pointer-events:none;background:var(--ocean);color:#fff;font-size:12px;line-height:1.55;padding:8px 12px;border-radius:8px;z-index:5;white-space:nowrap}
 .leaflet-tooltip.dtip{background:#fff;border:1px solid var(--line);border-radius:10px;box-shadow:var(--sh2);padding:8px 12px;font-size:12px;color:var(--ink);min-width:150px}
 .leaflet-tooltip.dtip::before{border-top-color:#fff}
 .leaflet-tile-pane{filter:grayscale(1) brightness(1.06) contrast(.94)}
 .dtip .dtiphd{font-weight:600;font-size:13px;margin-bottom:4px;display:flex;align-items:center;gap:6px}
 .dtip .dtiprow{font-size:11.5px;color:var(--mid);line-height:1.5}
 .dtip .dtipft{font-size:10.5px;color:var(--light);margin-top:4px}
 .mapsum{position:absolute;left:calc(var(--aside-w) + 16px);bottom:16px;z-index:600;background:#fff;border:1px solid var(--line);border-radius:12px;padding:12px;font-size:12px;max-width:230px}
 .mapsum .mstop{font-weight:600;color:var(--ink);margin-bottom:4px;font-size:12.5px}
 .mapsum .msrow{font-size:11.5px;line-height:1.6}
 .maphint{position:absolute;top:52px;left:50%;transform:translateX(-50%);z-index:550;background:var(--ocean);color:#fff;border-radius:8px;padding:8px 16px;font-size:13px;transition:opacity .5s,transform .5s;pointer-events:none;white-space:nowrap}
 .maphint b{color:#fff}
 .maphint.hide{opacity:0;transform:translateX(-50%) translateY(-6px)}
 @media(max-width:760px){.maphint{font-size:11px;padding:6px 12px;top:56px;bottom:auto;max-width:86%;white-space:normal;text-align:center;line-height:1.4}}
 @media(max-width:820px){.mapsum{left:12px}}
 @media(max-width:760px){.mapsum{left:12px;bottom:10px;font-size:11px;padding:8px 10px;max-width:190px}}
 .statgrid .sc h4{margin:0 0 10px;font-size:13.5px;color:var(--ink);font-weight:600;display:flex;align-items:baseline;gap:6px;flex-wrap:wrap;flex-shrink:0}
 .statgrid .sc h4 span{font-weight:400;font-size:11.5px;color:var(--mid)}
 /* 관할 동 표: 카드 내부 .scb가 스크롤 · thead sticky */
 .scrollv{max-height:440px;overflow-y:auto;border:1px solid var(--line2);border-radius:10px}
 .scrollv table{width:100%;border-collapse:collapse}
 .scrollv th,.scrollv td{padding:6px 10px;border-bottom:1px solid var(--line2)}
 .scrollv thead th{position:sticky;top:0;background:#f1ede6;z-index:1;font-size:11.5px}
 .statgrid table.heat{width:100%;table-layout:fixed}
 @media(max-width:760px){.statgrid .sc{flex-basis:100%}}
 .statdash,.statdash>.card{min-width:0}
 /* 데스크톱 전용 도구(복사·CSV·인쇄·공유) — 모바일 숨김(간단 조회/열람만) */
 .mobile-only{display:none}
 @media(max-width:640px){
   .dltools{display:none!important}
   .statdash .sd-heavy{display:none}   /* 무거운 히트맵은 모바일 숨김 → 서사 카드 위주 */
   .mobile-only{display:block}
 }
 /* 내 동네 추천 폼 — 통일 그리드 */
 .recgridfld{display:grid;grid-template-columns:1fr 1fr;gap:16px}
 .recgridfld input[type=number],.recgridfld input[type=text]{width:100%}
 @media(max-width:640px){.recgridfld{grid-template-columns:1fr}}
 /* 다이나믹 find: 둘러보기 리스트 + 검색/추천 */
 .findlist{display:flex;flex-direction:column;gap:6px;max-height:255px;overflow:auto}
 .findlist .valcell{cursor:pointer}
 /* 지역 비교 슬라이드 패널(레이더 스탯 비교) */
 #cmpBackdrop{position:fixed;inset:0;z-index:2900;background:rgba(20,26,20,.28);opacity:0;pointer-events:none;transition:opacity .2s}
 #cmpBackdrop.on{opacity:1;pointer-events:auto}
 #cmpPanel{position:fixed;top:0;right:0;bottom:0;width:430px;max-width:92vw;background:#fff;z-index:2950;border-left:1px solid var(--line);transform:translateX(103%);transition:transform .28s cubic-bezier(.22,1,.36,1);display:flex;flex-direction:column;overflow:auto}
 #cmpPanel.on{transform:none}
 .cmphd{display:flex;align-items:center;gap:8px;padding:15px 16px;border-bottom:1px solid var(--line);position:sticky;top:0;background:#fff;z-index:2}
 .cmphd b{font-size:16px}
 .cmpclose{cursor:pointer;color:var(--light);font-size:20px;line-height:1;padding:0 4px}
 #cmpRadar{padding:12px 12px 4px;text-align:center}
 #cmpBody{padding:4px 16px 24px}
 #cmpBody table{width:100%}#cmpBody td,#cmpBody th{padding:6px 8px}
 @media(max-width:640px){.findlist{max-height:260px}}
 .bhd{display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap}
 .bhd h3{margin:0}
 .findlist .valcell{gap:8px}
 .findlist .valnm{flex:1;min-width:0}
 .findlist .valv{flex-shrink:0}
 @media(max-width:640px){.inswrap{padding-left:13px;padding-right:13px}.findlist .valnm{font-size:12.5px}}
 @media(max-width:640px){.bhd{gap:6px}.bhd .csel,.bhd select{min-width:0}.bhd>*:not(h3){margin-left:auto}}
 /* 반응형 */
 @media(max-width:960px){
   .grid2{grid-template-columns:1fr}
   .wrap{padding:22px 18px 46px}
   .hero-t{font-size:30px}h2{font-size:21px}
 }
 .asideToggle{display:none}
 @media(max-width:820px){
   .view.map{position:relative}
   aside{position:absolute;top:0;bottom:0;left:0;z-index:1200;width:84%;max-width:300px;transform:translateX(-102%);transition:transform .26s cubic-bezier(.22,1,.36,1);box-shadow:var(--sh2)}
   aside.open{transform:none}
   .asideToggle{display:inline-flex;align-items:center;gap:6px;position:absolute;top:12px;right:12px;z-index:1150;padding:8px 12px;border:1px solid var(--line);background:#fff;border-radius:8px;font-size:13px;font-weight:500;color:var(--ink);cursor:pointer;font-family:var(--sans)}
   #asideBackdrop{position:absolute;inset:0;z-index:1180;background:rgba(30,26,20,.32);opacity:0;pointer-events:none;transition:opacity .26s}
   #asideBackdrop.on{opacity:1;pointer-events:auto}
 }
 @media(max-width:640px){
   .kpis{grid-template-columns:repeat(2,1fr);gap:10px;margin-bottom:20px}
   .kpi{padding:15px}.kpi b{font-size:26px}
   .card{padding:16px}
   .wrap{padding:18px 13px 40px}.hero-t{font-size:26px}
   /* 모바일 네비: 2줄 — 1줄(로고·검색·공유) 항상 보임 / 2줄 탭 가로스크롤 */
   nav{height:auto;min-height:0;padding:8px 10px 6px;gap:8px;flex-wrap:wrap;row-gap:7px}
   nav .logo{width:27px;height:27px;font-size:14px;order:0}
   nav .brand{font-size:15px;margin:0 0 0 8px;order:0}nav .brand small{display:none}
   .gsearch{order:1;margin-left:auto;flex:1 1 120px;min-width:110px}
   .gsearch input{width:100%}.gsearch input:focus{width:100%}
   .gsearch .ac{top:40px;left:0;right:0;width:auto}
   #shareBtn{order:1;flex-shrink:0;padding:7px 11px;font-size:12px}
   .tabs{order:2;flex:0 0 100%;min-width:0;overflow-x:auto;gap:2px;scrollbar-width:none}
   .tabs::-webkit-scrollbar{display:none}
   nav .tab{padding:7px 13px;font-size:13px;flex-shrink:0}
   .detail{width:auto;left:10px;right:10px;top:auto;bottom:10px;max-height:68%}
   .swrap{grid-template-columns:1fr}
   .hero-t{font-size:24px}.sub{font-size:13px}
   #rankTable td,#rankTable th{white-space:nowrap;padding:9px 10px}   /* 지역명 세로쫙 방지→가로스크롤 */
   .domgrid,.valgrid{grid-template-columns:1fr}
   h2{font-size:20px}
 }
</style></head><body>
<div id="app">
 <nav>
   <div class="logo"><svg viewBox="0 0 20 20" width="20" height="20" aria-hidden="true"><rect x="1" y="1" width="8" height="8" rx="2" fill="#2f6b4e"/><rect x="11" y="1" width="8" height="8" rx="2" fill="#6f9e86"/><rect x="1" y="11" width="8" height="8" rx="2" fill="#d4a056"/><rect x="11" y="11" width="8" height="8" rx="2" fill="#b0603f"/></svg></div><div class="brand">동네살기지수<small>NLI</small></div>
   <div class="tabs">
     <div class="tab on" data-v="map">지도</div>
     <div class="tab" data-v="find">내 동네 찾기</div>
     <div class="tab" data-v="insight">인사이트</div>
   </div>
 </nav>
 <div id="routeModal" class="rmodal" style="display:none" onclick="if(event.target===this)closeRoute()"><div class="rmbox">
   <div class="rmhd"><b id="rmTitle"></b><span class="rmclose" onclick="closeRoute()"><svg class="i" viewBox="0 0 24 24" width="1em" height="1em" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M18 6 6 18M6 6l12 12"/></svg></span></div>
   <div id="rmSummary" class="rmsum"></div>
   <div id="rmLegs" class="rmlegs"></div>
   <div class="rmfoot">대중교통 door-to-door · 오전 9시 출발 기준 · 지도에 경로 표시됨</div>
 </div></div>

 <div id="cmpBackdrop" onclick="closeCmpPanel()"></div>
 <div id="cmpPanel">
   <div class="cmphd"><b>지역 비교 <span id="cmpCount" class="muted" style="font-weight:400"></span></b>
     <span style="margin-left:auto;display:flex;gap:6px;align-items:center"><button class="btn" id="cmpClear">비우기</button><span class="cmpclose" onclick="closeCmpPanel()"><svg class="i" viewBox="0 0 24 24" width="1em" height="1em" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M18 6 6 18M6 6l12 12"/></svg></span></span></div>
   <div style="position:relative;padding:12px 16px 4px"><input type="text" id="cmpSearch" placeholder="지역 추가 (예: 노형동)" style="width:100%" autocomplete="off"><div class="ac" id="cmpac" style="left:16px;right:16px;top:52px;width:auto"></div></div>
   <div id="cmpRadar"></div>
   <div id="cmpBody"></div>
 </div>

 <div id="diagStatModal" class="rmodal" style="display:none" onclick="if(event.target===this)closeDiagStat()"><div class="rmbox" style="width:97vw;max-width:1600px;max-height:94vh">
   <div class="rmhd"><b>통계 분석</b><span class="rmclose" onclick="closeDiagStat()"><svg class="i" viewBox="0 0 24 24" width="1em" height="1em" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M18 6 6 18M6 6l12 12"/></svg></span></div>
   <div id="diagStatBody"></div>
 </div></div>

 <div id="dongModal" class="rmodal" style="display:none" onclick="if(event.target===this)closeDongModal()"><div class="rmbox" style="width:540px;max-width:100%;max-height:90vh">
   <div class="rmhd"><b>동네 상세 정보</b><span class="rmclose" onclick="closeDongModal()"><svg class="i" viewBox="0 0 24 24" width="1em" height="1em" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M18 6 6 18M6 6l12 12"/></svg></span></div>
   <div id="dongModalBody"></div>
 </div></div>
 <div id="methodModal" class="rmodal" style="display:none" onclick="if(event.target===this)closeMethod()"><div class="rmbox" style="width:600px;max-width:100%;max-height:88vh">
   <div class="rmhd"><b>방법론과 한계</b><span class="rmclose" onclick="closeMethod()"><svg class="i" viewBox="0 0 24 24" width="1em" height="1em" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M18 6 6 18M6 6l12 12"/></svg></span></div>
   <div class="mbody">
     <h4>이 지수가 재는 것</h4>
     <p>전국 3,559개 읍면동의 <b>생활 인프라 공급(밀도·근접성)</b>을 9개 도메인·32개 지표로 측정합니다. 각 지표를 전국 백분위로 환산 → 도메인 가중평균 → 종합지수(NLI) → S~D 등급.</p>
     <h4>어떻게 계산하나</h4>
     <p>지표별 <b>[인구 1만명당·면적 ㎢당 밀도 + 최근접 거리]</b>의 전국 백분위를 결합. 인구가중 중심점·도농 코호트로 보정. 기본 가중은 균등(투명성), 앱에서 가구유형별로 재가중 가능.</p>
     <h4>한계</h4>
     <ul>
       <li><b>상대평가(참고용)</b> — "충분한가"가 아니라 "전국에서 상위 몇 %"입니다.</li>
       <li><b>도시성 반영</b> — 밀도·근접 기반이라 인구밀도(도시성)와 상관이 높습니다. 절대순위보다 <b>동일 도농유형 내 비교</b>와 <b>지역 내부 사각지대 진단</b>을 권합니다.</li>
       <li><b>가중은 선택(정량화)</b> — 균등가중은 관행적 선택이나, 대안 가중 13종·무작위 500회 검증에서 순위상관 0.98~1.00·등급변동 중앙 9%로 등급은 <b>가중에 강건</b>합니다. 다만 밀도 상관은 <b>모든 가중에서 0.86~0.90</b>으로 재가중해도 벗어나지 못해, 위의 동일유형 비교로 대응합니다.</li>
       <li><b>개수 ≠ 용량</b> — 대형·소형 시설을 개수로 셉니다(병상·정원 미반영).</li>
       <li><b>공급측 관점</b> — 시설 존재·근접을 보며, 품질·이용·수요는 별도입니다.</li>
       <li><b>복지·돌봄</b>은 지오코딩 약 96% 커버(일부 결측 하향 편향 가능).</li>
     </ul>
     <h4>이렇게 쓰면 좋아요</h4>
     <p><b>동일 유형 비교</b>(같은 도시/도농/농촌끼리)와 <b>지자체 내부 사각지대 진단</b>(인구 1만+ 인데 특정 도메인 전국 하위 20%)에 가장 신뢰도 높게 활용됩니다.</p>
     <h4>데이터 · 재현</h4>
     <p>100% 공공데이터로 만들었고 파이프라인이 공개되어 <b>재현 가능</b>합니다. 실제 사용한 자료(32개 지표 + 경계·인구·실거래가)는 <a onclick="closeMethod();openSrc()" style="cursor:pointer;color:var(--ocean);font-weight:600">데이터 출처</a>에서 표로 확인하세요.</p>
   </div>
 </div></div>

 <div id="srcModal" class="rmodal" style="display:none" onclick="if(event.target===this)closeSrc()"><div class="rmbox" style="width:640px;max-width:100%;max-height:88vh">
   <div class="rmhd"><b>데이터 출처</b><span class="rmclose" onclick="closeSrc()"><svg class="i" viewBox="0 0 24 24" width="1em" height="1em" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M18 6 6 18M6 6l12 12"/></svg></span></div>
   <p class="srcnote">전국 3,559개 읍면동을 아래 <b>공공데이터</b>로 융합했습니다 · 100% 공개 데이터 · 재현 가능.</p>
   __SOURCES__
 </div></div>

 <div class="view map" id="v-map" style="display:flex">
   <button class="asideToggle" id="asideToggle" aria-label="필터 열기"><svg class="i" viewBox="0 0 24 24" width="1em" height="1em" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 4h-7M10 4H3M21 12h-9M8 12H3M21 20h-5M12 20H3M14 2v4M8 10v4M16 18v4"/></svg> 지표·필터</button>
   <aside>
     <div class="sec"><h3>지역 검색</h3>
       <div style="position:relative"><input type="text" id="gsearch" placeholder="예: 강남구 역삼" autocomplete="off" style="width:100%"><div class="ac" id="gac" style="left:0;right:0;top:40px;width:auto"></div></div></div>
     <div class="sec"><h3>지표</h3>
       <select id="metric"></select>
       <div class="seg" id="modes" style="margin-top:8px">
         <button data-m="basic" class="on">기본</button><button data-m="blind">사각지대</button><button data-m="pop">인구대비</button><button data-m="coh">동일유형</button></div>
       <div class="muted" id="modeDesc" style="margin-top:7px"></div></div>

     <div class="sec"><h3>가중치 · 페르소나</h3>
       <div class="wpanel">
         <select id="mpersona"></select>
         <div id="mSliders" class="msliders"></div>
         <button class="btn ghost" id="mReset">균등으로 초기화</button></div></div>

     <div class="sec"><h3>필터 · 레이어</h3>
       <div class="fld">인구 (최소)</div>
       <div class="flex"><input type="range" id="popmin" min="0" max="50000" step="1000" value="0" style="flex:1"><span id="popval" style="font-size:12px;width:52px;text-align:right;color:var(--mid)">전체</span></div>
       <div class="fld" style="margin-top:12px">시설 표시 <span class="muted" style="font-weight:400">— 확대 시</span></div>
       <div id="ptToggles"></div><div class="muted" id="ptHint" style="margin-top:5px"></div></div>

     <div class="sec"><h3>범례</h3><div class="legend" id="legend"></div></div>
   </aside>
   <div id="asideBackdrop"></div>
   <div id="map"></div>
   <div id="mapTitle" class="maptitle"></div>
   <div id="mapSummary" class="mapsum" style="display:none"></div>
   <div id="mapHint" class="maphint">동네에 <b>마우스</b>를 올리면 요약 · <b>클릭</b>하면 상세</div>
   <div class="detail" id="detail" style="display:none"></div>
 </div>

 <div class="view" id="v-rec" style="display:none"><div class="wrap inswrap">
   <div id="findLanding">
     <h2>내 동네 찾기</h2>
     <div class="sub">순위를 둘러보고, <b>동네를 검색</b>하거나 <b>조건으로 맞춤 추천</b>을 받아보세요.</div>
     <div class="grid2" style="gap:14px;margin-bottom:12px">
       <div class="card"><div class="bhd"><h3 style="margin:0">가성비 동네</h3>
           <div class="flex" style="gap:6px;flex-shrink:0"><select id="valSido"></select><button class="btn dltools" onclick="shareValue(this)">공유</button></div></div>
         <div class="muted" style="margin:3px 0 6px">살기지수 높고 아파트값 낮은 · 클릭 → 상세</div>
         <div id="valueRank" class="findlist"></div></div>
       <div class="card"><div class="bhd"><h3 style="margin:0">지역 순위</h3>
           <button class="btn" onclick="findShowRank()">전체 순위 →</button></div>
         <div class="muted" style="margin:3px 0 6px">종합 살기지수 상위 · 클릭 → 상세</div>
         <div id="findRankTop" class="findlist"></div></div>
     </div>
     <div class="card findsearch">
       <h3 style="margin:0 0 4px">동네 검색 · 맞춤 추천</h3>
       <div class="muted" style="margin-bottom:6px">동네 이름으로 찾거나, 조건을 넣어 나에게 맞는 동네를 추천받으세요.</div>
       <div style="position:relative"><input type="text" id="findSearch" placeholder="동네 이름 검색 (예: 역삼동, 노형동)" autocomplete="off" style="width:100%"><div class="ac" id="findsac" style="left:0;right:0;top:42px;width:auto"></div></div>
       <div class="fld" style="margin-top:11px">조건으로 맞춤 추천 <span class="muted" style="font-weight:400">— 가구유형 가중치</span></div>
       <div class="seg" id="recHouseSeg" style="margin:5px 0 9px"><button data-h="일반" class="on">일반</button><button data-h="육아">육아</button><button data-h="1인">1인가구</button><button data-h="고령">고령</button><button data-h="반려">반려동물</button></div>
       <div class="recgridfld">
         <div><div class="fld">예산 — 평당가 상한 <span class="muted" style="font-weight:400">(만원, 비우면 전체)</span></div>
           <input type="number" id="recBudget" placeholder="예: 3000" style="width:100%;margin-top:6px" oninput="recBudget=+this.value||null"></div>
         <div><div class="fld">통근 기준지 <span class="muted" style="font-weight:400">(선택)</span></div>
           <span style="position:relative;display:block;margin-top:6px"><input type="text" id="recBase" placeholder="예: 역삼동" autocomplete="off" style="width:100%"><div class="ac" id="recbac" style="left:0;top:42px;right:auto;width:260px"></div></span>
           <span id="recBaseLabel" class="muted" style="font-size:12px"></span>
           <div id="recKmWrap" style="display:none;align-items:center;gap:7px;margin-top:8px;font-size:12px;color:var(--mid)">반경 <input type="range" id="recKm" min="2" max="40" step="1" value="10" style="width:130px" oninput="recKm=+this.value;document.getElementById('recKmV').textContent=recKm+'km'"><b id="recKmV" style="color:var(--ocean);font-weight:600">10km</b></div></div>
       </div>
       <button class="btn on" style="margin-top:11px;padding:9px 24px;width:100%;font-size:14.5px" onclick="recRun()">맞춤 동네 추천받기</button>
     </div>
   </div>
   <div id="findResult" style="display:none">
     <button class="btn" onclick="findBack()" style="margin-bottom:16px">← 돌아가기</button>
     <div id="findDongCard" style="display:none"></div>
     <div id="recResults" style="display:none"></div>
     <div id="rankPanel" style="display:none">
       <h2 style="margin-bottom:4px">지역 순위</h2><div class="sub">테마·시도·유형으로 정렬 · 행 클릭 → 상세 · <svg class="i" viewBox="0 0 24 24" width="1em" height="1em" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14M12 5v14"/></svg> 비교 담기 · <svg class="i" viewBox="0 0 24 24" width="1em" height="1em" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M19 14c1.49-1.46 3-3.21 3-5.5A5.5 5.5 0 0 0 16.5 3c-1.76 0-3 .5-4.5 2-1.5-1.5-2.74-2-4.5-2A5.5 5.5 0 0 0 2 8.5c0 2.3 1.5 4.05 3 5.5l7 7Z"/></svg> 관심</div>
       <div class="flex" style="margin-bottom:10px"><select id="rankMetric"></select><select id="rankSido"></select>
         <select id="rankCohort"><option value="">전체 유형</option><option>도시</option><option>도농복합</option><option>농촌</option></select>
         <span class="muted" id="rankCount"></span></div>
       <div class="flex" style="margin-bottom:16px;position:relative;background:#faf8f4;border:1px solid var(--line);border-radius:12px;padding:9px 12px">
         <span style="font-size:12px;color:var(--mid);font-weight:500">통근 보정</span>
         <span style="position:relative;display:inline-block"><input type="text" id="rankBase" placeholder="기준지(출발지) 입력 (예: 역삼동)" style="width:230px" autocomplete="off"><div class="ac" id="rankbac" style="left:0;top:42px;right:auto;width:280px"></div></span>
         <span id="commuteInfo" class="muted"></span>
         <span id="commuteKmWrap" style="display:none;align-items:center;gap:7px;font-size:12px;color:var(--mid)">이내 <input type="range" id="commuteKm" min="2" max="40" step="1" value="10" style="width:120px"><b id="commuteKmV" style="color:var(--ocean);font-weight:600">10km</b>
         <button class="btn" id="commuteClear" style="padding:4px 12px">해제</button></span></div>
       <div class="card" style="padding:0;max-height:64vh;overflow:auto"><table id="rankTable"></table></div>
     </div>
   </div>
 </div></div>

 <div class="view" id="v-diag" style="display:none"><div class="wrap inswrap">
   <h2>지역 생활여건 진단 <span class="muted" id="diagUnitLabel" style="font-size:14px;font-weight:400">— 전국 읍면동</span></h2>
   <div class="sub" id="diagSub" style="margin-bottom:12px">읍면동별 <b>취약·강점 도메인</b>과 <b>사각지대</b>(인구 1만+ 인데 전국 하위 20%) 진단 · <b>좌측 표에서 동을 클릭하면 우측 리포트가 갱신</b>됩니다. 상단에서 <b>시군구</b> 단위(지자체 229곳 집계)로 전환할 수 있습니다.</div>
   <div class="flex" style="margin-bottom:12px">
     <span id="diagUnitSeg" style="display:inline-flex;gap:4px;margin-right:2px"><button class="btn on" data-u="dong" onclick="setDiagUnit('dong')">동</button><button class="btn" data-u="sgg" onclick="setDiagUnit('sgg')">시군구</button></span>
     <input type="text" id="diagSearch" placeholder="동·지자체 검색 (예: 동춘3동, 강남구)" style="width:220px" autocomplete="off">
     <select id="diagSido"></select>
     <select id="diagSort"></select><button class="btn on" id="diagStatBtn" onclick="openDiagStat()" style="display:none">통계 분석</button><span id="diagSelInfo" class="muted"></span>
     <span class="muted" id="diagCount"></span></div>
   <div class="diagdash">
     <div class="card" style="padding:0;overflow:auto"><table id="diagTable"></table></div>
     <div id="diagCard" class="card"></div>
   </div>
 </div></div>

 <div class="foot" id="foot1" style="order:9"></div>
</div>
<script>
let _boot=(location.hash||'');   // 최초 딥링크 해시 캡처(showTab('map')의 writeHash가 지우기 전에)
const DATA=__GEOJSON__;
let POINTS=null;   // 시설포인트(약 25MB)는 첫 토글 시 nli_points.json 지연로딩(초기 로딩 경량화)
const F=DATA.features;
const IS_TOUCH=(window.matchMedia&&window.matchMedia('(hover:none),(pointer:coarse)').matches)||('ontouchstart' in window);
const DOMS=['D1','D2','D3','D4','D5','D6','D7','D8','D9'];
const METRICS={NLI:'종합 지수',D1:'의료·건강',D2:'교육·보육',D3:'생활편의·상업',D4:'문화·여가·체육',D5:'교통·이동',D6:'안전',D7:'환경·기후',D8:'복지·돌봄',D9:'반려·동물',grade:'등급'};
const DOMFAC={D1:[['ph','약국',1],['cl','의료기관',1],['em','응급의료기관',1]],D2:[['sc','학교',1],['cd','어린이집',1],['lb','도서관',1]],D3:[['st','상가',0],['bg','대규모점포',1],['gs','주유소',1],['wi','무료와이파이',1]],D4:[['pk','공원',1],['sp','체육시설',1],['mu','박물관·미술관',1],['th','공연장',1],['cn','영화상영관',1]],D5:[['bs','버스정류장',1],['pg','주차장',1],['bk','자전거보관소',1],['sw','지하철역',1],['br','자전거대여소',1]],D6:[['cc','CCTV',1],['cz','어린이보호구역',1],['sb','안전비상벨',1],['cs','민방위대피',1]],D7:[['ev','전기차충전소',1],['ht','무더위쉼터',1],['tr','보호수',1]],D8:[['wf','사회복지시설',1],['sr','경로당·마을회관',1]],D9:[['vh','동물병원',1]]};
const GC={S:'#2f6b4e',A:'#6f9e86',B:'#d4a056',C:'#cf8a5c',D:'#b0603f'};
// 홈 도메인 쇼케이스 (아이콘·지표 목록, DATASETS 기준 실제 32지표)
const DOMINFO={
 D1:['<svg class="i" viewBox="0 0 24 24" width="1em" height="1em" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M19 14c1.49-1.46 3-3.21 3-5.5A5.5 5.5 0 0 0 16.5 3c-1.76 0-3 .5-4.5 2-1.5-1.5-2.74-2-4.5-2A5.5 5.5 0 0 0 2 8.5c0 2.3 1.5 4.05 3 5.5l7 7Z"/><path d="M3.22 12H9.5l.5-1 2 4.5 2-7 1.5 3.5h5.27"/></svg>','의료·건강',['약국','의료기관','응급의료'],'#c0392b'],
 D2:['<svg class="i" viewBox="0 0 24 24" width="1em" height="1em" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M22 10v6M2 10l10-5 10 5-10 5z"/><path d="M6 12v5c3 3 9 3 12 0v-5"/></svg>','교육·보육',['초중등학교','학원','어린이집','도서관'],'#5b6bd0'],
 D3:['<svg class="i" viewBox="0 0 24 24" width="1em" height="1em" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="8" cy="21" r="1"/><circle cx="19" cy="21" r="1"/><path d="M2.05 2.05h2l2.66 12.42a2 2 0 0 0 2 1.58h9.78a2 2 0 0 0 1.95-1.57l1.65-7.43H5.12"/></svg>','생활편의·상업',['생활편의상가','대규모점포','주유소','무료와이파이'],'#d4a056'],
 D4:['<svg class="i" viewBox="0 0 24 24" width="1em" height="1em" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M2 9a3 3 0 0 1 0 6v2a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2v-2a3 3 0 0 1 0-6V7a2 2 0 0 0-2-2H4a2 2 0 0 0-2 2Z"/><path d="M13 5v2M13 17v2M13 11v2"/></svg>','문화·여가·체육',['여가상가','도시공원','체육시설','박물관·미술관','공연장','영화상영관'],'#8e5db0'],
 D5:['<svg class="i" viewBox="0 0 24 24" width="1em" height="1em" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M8 6v6M15 6v6M2 12h19.6M18 18h3s.5-1.7.8-2.8c.1-.4.2-.8.2-1.2 0-.4-.1-.8-.2-1.2l-1.4-5C20.1 6.8 19.1 6 18 6H4a2 2 0 0 0-2 2v10h3"/><circle cx="7" cy="18" r="2"/><path d="M9 18h5"/><circle cx="16" cy="18" r="2"/></svg>','교통·이동',['버스정류소','지하철역','주차장','자전거보관소','자전거대여소'],'#3f8fa8'],
 D6:['<svg class="i" viewBox="0 0 24 24" width="1em" height="1em" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z"/></svg>','안전',['CCTV','어린이보호구역','안전비상벨','민방위대피'],'#6f9e86'],
 D7:['<svg class="i" viewBox="0 0 24 24" width="1em" height="1em" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M11 20A7 7 0 0 1 9.8 6.1C15.5 5 17 4.48 19 2c1 2 2 4.18 2 8 0 5.5-4.78 10-10 10Z"/><path d="M2 21c0-3 1.85-5.36 5.08-6C9.5 14.52 12 13 13 12"/></svg>','환경·기후',['전기차충전소','무더위쉼터','보호수'],'#2f6b4e'],
 D8:['<svg class="i" viewBox="0 0 24 24" width="1em" height="1em" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87M16 3.13a4 4 0 0 1 0 7.75"/></svg>','복지·돌봄',['사회복지시설','경로당·마을회관'],'#c47c52'],
 D9:['<svg class="i" viewBox="0 0 24 24" width="1em" height="1em" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="11" cy="4" r="2"/><circle cx="18" cy="8" r="2"/><circle cx="20" cy="16" r="2"/><path d="M9 10a5 5 0 0 1 5 5v3.5a3.5 3.5 0 0 1-6.84 1.045Q6.52 17.48 4.46 16.84A3.5 3.5 0 0 1 5.5 10Z"/></svg>','반려·동물',['동물병원'],'#cf8a5c']};
// 페르소나 프리셋 (D1의료 D2교육 D3생활편의 D4문화여가 D5교통 D6안전 D7환경 D8복지)
// 객관 가중(정보량/CRITIC)은 weight_analysis.py 산출값(균등=1.0 기준). 데이터 분산 기반이라 '참고용' 프리셋.
const PRESETS={
 '균등':[1,1,1,1,1,1,1,1,1],
 '정보량(엔트로피)':[1.31,1.05,0.75,0.72,0.70,0.95,0.51,1.01,2.00],
 'CRITIC(중복보정)':[0.91,0.91,0.80,0.70,0.76,0.85,1.08,1.47,1.52],
 '중요도(AHP)':[2.02,0.88,0.33,0.33,0.88,2.02,0.33,0.88,0.33],
 '영유아 양육':[1.4,2,1,1.3,1,1.6,1,1.2,1],
 '고령':[2,1,1.2,1.2,1.4,1.2,1.3,2,1.2],
 '1인 청년':[1,1,2,1.5,1.5,1,1,1,1.5],
 '반려동물':[1,1,1,1.3,1,1.2,1.3,1,2.5],
 '신혼·예비부모':[1.3,1.5,1.2,1,1.2,1.6,1.1,1,1],
 '학군·자녀교육':[1,2,1,1.3,1.1,1.5,1,1,1],
 '직장인 통근':[1,1,1.4,1.1,2,1,1,1,1],
 '건강·웰니스':[2,1,1,1.3,1,1,1.6,1.3,1],
 '문화·여가족':[1,1,1.4,2,1.3,1,1,1,1]};
// 연령구조 기반 동네 추천 페르소나 (전국평균: 영유아2.5%·유소년10.5%·고령19.5%)
function recPersona(p){if((p.r_inf!=null&&p.r_inf>=0.045)||(p.r_yth!=null&&p.r_yth>=0.16))return '영유아 양육';if(p.r_eld!=null&&p.r_eld>=0.40)return '고령';return null}
let W=[1,1,1,1,1,1,1,1,1];
let fav=JSON.parse(localStorage.getItem('nli_fav')||'[]');
let cmp=[];
let curDetail=null, applyingHash=false;   // 공유 딥링크: 현재 선택 동 / 복원 중 재기록 방지

F.forEach(f=>{f.properties.sido=(f.properties.full_nm||'').split(' ')[0];});
const pops=F.map(f=>f.properties.pop_total||0).sort((a,b)=>a-b);
function popPct(v){let lo=0,hi=pops.length;while(lo<hi){let m=(lo+hi)>>1;if(pops[m]<v)lo=m+1;else hi=m}return lo/pops.length}
function color(v){if(v==null||isNaN(v))return '#dcd2bf';return v>=80?'#2f6b4e':v>=65?'#6f9e86':v>=50?'#a9c3ad':v>=35?'#e6d3a0':v>=20?'#d59f72':'#b0603f';}
function hideMapHint(){const h=document.getElementById('mapHint');if(h)h.classList.add('hide');}
function updateViewSummary(){const el=document.getElementById('mapSummary');if(!el||!map)return;
  const b=map.getBounds();let n=0,sum=0,best=null,worst=null;
  for(const f of F){const p=f.properties;if(p.clat==null||(p.pop_total||0)<=0)continue;
    if(p.clat<b.getSouth()||p.clat>b.getNorth()||p.clon<b.getWest()||p.clon>b.getEast())continue;
    const v=nliW(p);if(v==null)continue;n++;sum+=v;
    if(!best||v>best.v)best={nm:p.adm_nm,v:v};if(!worst||v<worst.v)worst={nm:p.adm_nm,v:v};}
  if(n<2){el.style.display='none';return;}
  el.style.display='block';
  el.innerHTML='<div class="mstop">현재 화면 <b>'+n.toLocaleString()+'</b>개 동 · 평균 종합 <b style="color:'+color(sum/n)+'">'+(sum/n).toFixed(1)+'</b></div>'
    +'<div class="msrow" style="color:#2f6b4e">▲ '+best.nm+' <b>'+best.v+'</b></div>'
    +'<div class="msrow" style="color:#b0603f">▼ '+worst.nm+' <b>'+worst.v+'</b></div>';}
function dongTip(p){const g=gradeOf(p),nv=nliW(p);
  const ds=DKEYS.map(d=>[d,p['score_'+d]]).filter(x=>x[1]!=null).sort((a,b)=>a[1]-b[1]);
  const weak=ds.length?DOMINFO[ds[0][0]][0]+SHORT[ds[0][0]]:'',strong=ds.length?DOMINFO[ds[ds.length-1][0]][0]+SHORT[ds[ds.length-1][0]]:'';
  const coh=p.nli_coh!=null?' · 유형내 상위 '+Math.max(1,Math.round(100-p.nli_coh))+'%':'';
  const metric=(mMetric&&mMetric!=='NLI'&&p['score_'+mMetric]!=null)?'<div class="dtiprow">'+METRICS[mMetric]+' <b style="color:'+color(p['score_'+mMetric])+'">'+Math.round(p['score_'+mMetric])+'</b></div>':'';
  return '<div class="dtiphd"><b>'+(p.adm_nm||'')+'</b> <span class="g" style="background:'+GC[g]+'">'+g+'</span></div>'
    +'<div class="dtiprow">종합 <b style="color:'+color(nv)+'">'+nv+'</b>'+coh+'</div>'+metric
    +(strong?'<div class="dtiprow" style="color:#2f6b4e">강점 '+strong+'</div>':'')
    +(weak?'<div class="dtiprow" style="color:#b0603f">취약 '+weak+'</div>':'')
    +'<div class="dtipft">클릭 → 상세</div>';}
function nliW(p){let s=0,w=0;DOMS.forEach((d,i)=>{let v=p['score_'+d];if(v!=null&&!isNaN(v)){s+=W[i]*v;w+=W[i]}});return w?+(s/w).toFixed(1):null}
function metricVal(p,m){return (m==='NLI'||m==='grade')?nliW(p):p['score_'+m]}
let nliRank=new Map();
function recompRank(){const arr=F.map(f=>[f.properties.adm_nm,nliW(f.properties)]).sort((a,b)=>a[1]-b[1]);arr.forEach((x,i)=>nliRank.set(x[0],i/arr.length));}
function gradeOf(p){const r=nliRank.get(p.adm_nm);return r==null?p.grade:(r>=.9?'S':r>=.65?'A':r>=.35?'B':r>=.1?'C':'D')}
function fullN(p){return p.full_nm||p.adm_nm}
function dist(m){return m==null?'':m<1000?m+'m':(m/1000).toFixed(1)+'km'}
function walk(m){return m==null?'':' (도보 '+Math.max(1,Math.round(m/80))+'분)'}
const BS_POP=10000,BS_SCORE=20;
function isBlind(p,m){return (p.pop_total||0)>=BS_POP && (metricVal(p,m||'NLI'))<=BS_SCORE}

/* 자동완성 */
function attachAC(input,box,onPick){
  input.addEventListener('input',()=>{const q=input.value.trim();if(!q){box.style.display='none';return}
    const ms=[];for(const f of F){if((f.properties.full_nm||'').includes(q)){ms.push(f.properties);if(ms.length>=8)break}}
    if(!ms.length){box.innerHTML='<div class="ac-none">검색 결과가 없습니다</div>';box.style.display='block';return}
    box.innerHTML=ms.map(p=>`<div class="ac-item" data-adm="${p.adm_nm}"><span>${p.full_nm}</span><span class="g" style="background:${GC[gradeOf(p)]}">${gradeOf(p)}</span></div>`).join('');
    box.style.display='block';
    box.querySelectorAll('.ac-item').forEach(it=>it.onclick=()=>{box.style.display='none';input.value='';onPick(it.dataset.adm)});});
  input.addEventListener('keydown',e=>{if(e.key==='Enter'){const first=box.querySelector('.ac-item[data-adm]');const q=input.value.trim();if(!q)return;const f=first?F.find(x=>x.properties.adm_nm===first.dataset.adm):F.find(x=>(x.properties.full_nm||'').includes(q));
    if(f){box.style.display='none';input.value='';onPick(f.properties.adm_nm)}
    else{box.innerHTML='<div class="ac-none">‘'+q+'’ 검색 결과가 없습니다</div>';box.style.display='block';}}
    if(e.key==='Escape')box.style.display='none';});
  document.addEventListener('click',e=>{if(!input.parentElement.contains(e.target))box.style.display='none'});
}

// 3탭 IA: map / find(추천+순위) / insight(비교·진단·분석 한 페이지)
function renderInsight(){var so=document.getElementById('diagSort');if(so&&!so.options.length){setDiagUnit(diagUnit);}else{renderDiag();}}
function showTab(v){
  if(!['map','find','insight'].includes(v))v='map';
  document.querySelectorAll('nav .tab').forEach(x=>{const _on=x.dataset.v===v;x.classList.toggle('on',_on);x.setAttribute('aria-selected',_on?'true':'false');});
  const show = v==='map'?['map'] : v==='find'?['rec'] : ['diag'];
  document.getElementById('app').style.overflowY=(v==='map'?'hidden':'auto');
  ['map','rec','diag'].forEach(x=>{const el=document.getElementById('v-'+x);if(!el)return;
    const on=show.includes(x);
    el.style.display=on?(x==='map'?'flex':'block'):'none';
    if(on&&x!=='map'){el.style.flex='1 0 auto';el.style.overflow='visible';el.style.animation='none';void el.offsetWidth;el.style.animation='vin .3s cubic-bezier(.22,1,.36,1)';}});
  document.getElementById('foot1').style.display=(v==='map'?'none':'block');
  if(v==='map'&&map){setTimeout(()=>map.invalidateSize(),60);renderMapSliders();}
  else if(v==='find'){renderFind();}
  else if(v==='insight')renderInsight();
  writeHash();
}
document.querySelectorAll('nav .tab').forEach(t=>{t.onclick=()=>showTab(t.dataset.v);t.setAttribute('role','tab');t.tabIndex=0;t.setAttribute('aria-selected',t.classList.contains('on')?'true':'false');t.addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();showTab(t.dataset.v);}});});var _tl=document.querySelector('nav .tabs');if(_tl)_tl.setAttribute('role','tablist');


let map,layer,mMetric='NLI',mMode='basic',popmin=0;
function initMap(){
  map=L.map('map',{preferCanvas:true,zoomSnap:0.25}).setView([36.55,127.75],7.6);
  L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png',{attribution:'&copy; OpenStreetMap contributors',maxZoom:19}).addTo(map);
  layer=L.geoJSON(DATA,{style:mStyle,onEachFeature:(f,l)=>{f.properties._l=l;if(!IS_TOUCH){l.bindTooltip(()=>dongTip(f.properties),{sticky:true,direction:'top',className:'dtip',opacity:1});l.on('mouseover',()=>{l.setStyle({weight:1.6,color:'#16232e'});hideMapHint();});l.on('mouseout',()=>{if(l!==selL)layer.resetStyle(l)});}l.on('click',()=>showDetail(f.properties))}}).addTo(map);
  const sel=document.getElementById('metric');for(const k in METRICS){if(k==='grade')continue;let o=document.createElement('option');o.value=k;o.text=METRICS[k];sel.add(o)}
  sel.onchange=e=>{mMetric=e.target.value;mRedraw()};
  const mp=document.getElementById('mpersona');
  {let o=document.createElement('option');o.value='';o.text='직접 조정';mp.add(o);}
  for(const k in PRESETS){let o=document.createElement('option');o.value=k;o.text=k;mp.add(o)}
  mp.onchange=e=>{if(e.target.value){setPreset(e.target.value);mMetric='NLI';sel.value='NLI';mRedraw();}};
  document.getElementById('mReset').onclick=()=>{W=[1,1,1,1,1,1,1,1,1];mp.value='균등';renderMapSliders();mMetric='NLI';sel.value='NLI';recompRank();mRedraw();};
  renderMapSliders();
  document.querySelectorAll('#modes button').forEach(b=>b.onclick=()=>{document.querySelectorAll('#modes button').forEach(x=>x.classList.remove('on'));b.classList.add('on');mMode=b.dataset.m;mRedraw()});
  document.getElementById('popmin').oninput=e=>{popmin=+e.target.value;document.getElementById('popval').textContent=popmin?popmin.toLocaleString()+'+':'전체';layer.setStyle(mStyle)};
  mRedraw();initPoints();
}
const PT_TYPES={em:['응급의료','#c0392b'],ph:['약국','#2f6b4e'],cd:['어린이집','#e07a9c'],sc:['학교','#5b6bd0'],lb:['도서관','#4a7bd0'],pk:['공원','#6f9e86'],sp:['체육시설','#3aa88a'],pg:['주차장','#7a8290'],ev:['전기차','#d4a056'],wf:['사회복지','#8e5db0'],sr:['경로당','#c47c52']};
let ptOn={},ptLayer;const MINZ=12;
function initPoints(){
  ptLayer=L.layerGroup().addTo(map);
  document.getElementById('ptToggles').innerHTML=Object.entries(PT_TYPES).map(([t,v])=>`<span class="ptchip" data-t="${t}"><span class="dot" style="background:${v[1]}"></span>${v[0]}</span>`).join('');
  document.querySelectorAll('.ptchip').forEach(c=>c.onclick=async()=>{const t=c.dataset.t;ptOn[t]=!ptOn[t];c.classList.toggle('on',ptOn[t]);if(ptOn[t])await ensurePoints();drawPoints()});
  let _mvT;map.on('moveend zoomend',()=>{clearTimeout(_mvT);_mvT=setTimeout(()=>{drawPoints();updateViewSummary();},120);});drawPoints();updateViewSummary();
  if(IS_TOUCH){var _mh=document.getElementById('mapHint');if(_mh)_mh.innerHTML='동네를 <b>탭</b>하면 상세 · 지도를 움직이면 요약 갱신';}
  setTimeout(hideMapHint,8000);
}
function ensurePoints(){   // 시설포인트 지연로딩(첫 토글 시 1회). 실패 시(로컬 file://) 안내.
  if(POINTS)return Promise.resolve(true);
  const hint=document.getElementById('ptHint');if(hint)hint.textContent='시설 데이터 불러오는 중…';
  return fetch('nli_points.json').then(r=>{if(!r.ok)throw 0;return r.json()}).then(j=>{POINTS=j;return true})
    .catch(()=>{POINTS={};if(hint)hint.textContent='시설 데이터를 불러오지 못했습니다(로컬 미리보기는 http 서버 필요).';return false});
}
function drawPoints(){
  if(!ptLayer)return;ptLayer.clearLayers();
  const hint=document.getElementById('ptHint');
  if(!Object.values(ptOn).some(Boolean)){hint.textContent='시설을 선택하면 지도에 표시됩니다.';return}
  if(map.getZoom()<MINZ){hint.textContent=`더 확대하세요 (레벨 ${MINZ}+ · 현재 ${map.getZoom()})`;return}
  const b=map.getBounds(),CAP=6000;let drawn=0,trunc=false;
  for(const t in PT_TYPES){if(!ptOn[t])continue;const o=(POINTS&&POINTS[t])||{p:[],n:[]},col=PT_TYPES[t][1],tn=PT_TYPES[t][0];
    for(let i=0;i<o.p.length;i++){const p=o.p[i];
      if(p[1]<b.getSouth()||p[1]>b.getNorth()||p[0]<b.getWest()||p[0]>b.getEast())continue;
      if(drawn>=CAP){trunc=true;break}
      const nm=o.n[i]||'',ad=(o.a&&o.a[i])||'',tel=(o.t&&o.t[i])||'',cat=(o.c&&o.c[i])||'';
      L.circleMarker([p[1],p[0]],{radius:5,weight:1.2,color:'#fff',fillColor:col,fillOpacity:.95})
        .bindTooltip('<b>'+tn+'</b> · '+nm,{direction:'top',offset:[0,-4]})
        .bindPopup(`<div style="font-size:13px;min-width:150px"><b style="font-size:14px">${nm}</b><br>
          <span style="color:${col};font-weight:600">${tn}${cat?' · '+cat:''}</span>
          ${ad?'<br><svg class="i" viewBox="0 0 24 24" width="1em" height="1em" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 10c0 4.993-5.539 10.193-7.399 11.799a1 1 0 0 1-1.202 0C9.539 20.193 4 14.993 4 10a8 8 0 0 1 16 0"/><circle cx="12" cy="10" r="3"/></svg> '+ad:''}${tel?'<br><svg class="i" viewBox="0 0 24 24" width="1em" height="1em" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7A2 2 0 0 1 22 16.92z"/></svg> <a href="tel:'+tel+'">'+tel+'</a>':''}</div>`)
        .addTo(ptLayer);drawn++;}
    if(trunc)break;}
  hint.textContent=`화면 내 ${drawn.toLocaleString()}개 표시`+(trunc?' · 더 확대하면 전부 보여요':'');
}
function mStyle(f){const p=f.properties,sc=metricVal(p,mMetric);
  if(popmin>0&&(p.pop_total||0)<popmin)return{fillColor:'#e3dccb',weight:.15,color:'#ccc',fillOpacity:.06};
  if(mMode==='blind'){const b=isBlind(p,mMetric);return{fillColor:b?'#bb3a24':'#e8e0d0',weight:b?.6:.12,color:b?'#8a2a18':'#d8cdb8',fillOpacity:b?.72:.14}}
  if(mMode==='pop')return{fillColor:color(sc),weight:.2,color:'#c9bda3',fillOpacity:.06+.42*popPct(p.pop_total||0)};
  if(mMode==='coh')return{fillColor:color(p.nli_coh),weight:.3,color:'#c3b79d',fillOpacity:p.nli_coh!=null?.34:.07};
  return{fillColor:color(sc),weight:.3,color:'#c3b79d',fillOpacity:.32};}
const SHORT={D1:'의료',D2:'교육',D3:'생활편의',D4:'문화여가',D5:'교통',D6:'안전',D7:'환경',D8:'복지',D9:'반려'};
function renderMapSliders(){const el=document.getElementById('mSliders');if(!el)return;
  el.innerHTML=DOMS.map((d,i)=>`<div class="rng"><label>${SHORT[d]}</label><input type="range" min="0" max="3" step="0.1" value="${W[i]}" oninput="W[${i}]=+this.value;this.nextElementSibling.textContent=(+this.value).toFixed(1);onWeightChange()"><b>${W[i].toFixed(1)}</b></div>`).join('');
}
function onWeightChange(){   // 슬라이더 드래그 → 지도 실시간 재색칠
  const mp=document.getElementById('mpersona'); if(mp)mp.value='';   // 직접 조정 상태로
  mMetric='NLI'; const s=document.getElementById('metric'); if(s)s.value='NLI';
  recompRank(); if(layer)layer.setStyle(mStyle); mLegend(); writeHash();
}
function mRedraw(){if(!layer)return;layer.setStyle(mStyle);mLegend();updateViewSummary();
  const t={basic:'선택 지표를 백분위 색으로 표시',blind:'인구 '+BS_POP.toLocaleString()+'명↑ 인데 「'+METRICS[mMetric]+'」 하위 '+BS_SCORE+'% → 빨강',pop:'인구 많을수록 진하게, 빈 지역은 흐리게',coh:'같은 도농유형(도시·도농·농촌) 내 상대점수 — 밀도 영향을 걷어낸 공정 비교'};
  document.getElementById('modeDesc').textContent=t[mMode];
  const mt=document.getElementById('mapTitle');if(mt){const md={basic:'',blind:' · 사각지대',pop:' · 인구대비',coh:' · 동일유형 내'};mt.textContent=(mMode==='coh'?'종합 살기지수':METRICS[mMetric])+(md[mMode]||'');}
  writeHash();}
function mLegend(){const el=document.getElementById('legend');
  if(mMode==='blind'){el.innerHTML='<div><i style="background:#bb3a24"></i>사각지대</div><div><i style="background:#e8e0d0"></i>해당 없음</div>';return}
  if(mMode==='coh'){el.innerHTML='<div class="muted" style="margin-bottom:4px;font-size:11px">같은 도농유형(도시·도농·농촌) 내 백분위</div>'+[[80,'상위 80–100'],[65,'65–80'],[50,'50–65'],[35,'35–50'],[20,'20–35'],[0,'하위 0–20']].map(b=>`<div><i style="background:${color(b[0])}"></i>${b[1]}</div>`).join('');return}
  el.innerHTML=[[80,'상위 80–100'],[65,'65–80'],[50,'50–65'],[35,'35–50'],[20,'20–35'],[0,'하위 0–20']].map(b=>`<div><i style="background:${color(b[0])}"></i>${b[1]}</div>`).join('');}
function detailHTML(p){
  const isf=fav.includes(p.adm_nm);
  let h=`<span class="close" role="button" tabindex="0" aria-label="닫기" onclick="document.getElementById('detail').style.display='none';curDetail=null;writeHash()"><svg class="i" viewBox="0 0 24 24" width="1em" height="1em" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M18 6 6 18M6 6l12 12"/></svg></span>
   <h4>${fullN(p)} <span class="g" style="background:${GC[gradeOf(p)]}">${gradeOf(p)}</span> <span class="heart" role="button" tabindex="0" aria-label="관심 동네" onclick="toggleFav('${p.adm_nm}')">${isf?'<svg class="i" viewBox="0 0 24 24" width="1em" height="1em" fill="currentColor" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M19 14c1.49-1.46 3-3.21 3-5.5A5.5 5.5 0 0 0 16.5 3c-1.76 0-3 .5-4.5 2-1.5-1.5-2.74-2-4.5-2A5.5 5.5 0 0 0 2 8.5c0 2.3 1.5 4.05 3 5.5l7 7Z"/></svg>':'<svg class="i" viewBox="0 0 24 24" width="1em" height="1em" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M19 14c1.49-1.46 3-3.21 3-5.5A5.5 5.5 0 0 0 16.5 3c-1.76 0-3 .5-4.5 2-1.5-1.5-2.74-2-4.5-2A5.5 5.5 0 0 0 2 8.5c0 2.3 1.5 4.05 3 5.5l7 7Z"/></svg>'}</span></h4>
   <div class="muted">${p.cohort} · 인구 ${(p.pop_total||0).toLocaleString()}명${p.nli_coh!=null?` · 동일 유형 내 상위 ${Math.max(1,Math.round(100-p.nli_coh))}%`:''} ${isBlind(p,'NLI')?'· <span class="warn">사각지대</span>':''}</div>
   ${p.price!=null?`<div class="muted" style="margin-top:3px">아파트 실거래 <b>평당 ${Math.round(p.price*3.3058).toLocaleString()}만원</b> <span style="font-size:10.5px">(㎡당 ${p.price.toLocaleString()}만)</span></div>`:''}
   ${commuteBase?`<div id="transitInfo" class="muted" style="margin-top:4px"><svg class="i" viewBox="0 0 24 24" width="1em" height="1em" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M8 3.1V7a4 4 0 0 0 8 0V3.1M9 15l-1-1M15 15l1-1"/><path d="M9 19c-2.8 0-5-2.2-5-5v-4a8 8 0 0 1 16 0v4c0 2.8-2.2 5-5 5Z"/><path d="m8 19-2 3M16 19l2 3"/></svg> 대중교통 계산 중…</div>`:''}
   ${(()=>{const rp=recPersona(p);return rp?`<div style="margin-top:5px;font-size:12px">이 동네 추천: <b>${rp}</b> <span style="cursor:pointer;color:var(--sky);text-decoration:underline" onclick="setPreset('${rp}');document.querySelector('nav .tab[data-v=map]').click()">가중치 적용</span></div>`:''})()}
   <div style="margin:10px 0"><b>종합 지수 ${nliW(p)}</b><div class="bar"><span data-w="${nliW(p)}" style="width:0;background:${color(nliW(p))}"></span></div></div>`;
  // 강점/약점 요약 (도메인 점수 정렬)
  const ds=DOMS.map(d=>[d,p['score_'+d]]).filter(x=>x[1]!=null).sort((a,b)=>b[1]-a[1]);
  const chip=([d,v])=>`<span class="dchip" style="border-color:${color(v)}55" onclick="showDom('${d}')"><b>${DOMINFO[d][0]}</b>${SHORT[d]} <i style="color:${color(v)}">${Math.round(v)}</i></span>`;
  if(ds.length>=4)h+=`<div class="swrap"><div><div class="slbl">강점</div>${ds.slice(0,3).map(chip).join('')}</div><div><div class="slbl">약점</div>${ds.slice(-3).reverse().map(chip).join('')}</div></div>`;
  h+=`<div class="dsecs">`;
  for(const d in DOMFAC){let v=p['score_'+d];if(v==null)continue;const ic=DOMINFO[d]?DOMINFO[d][0]:'';
    h+=`<div class="dom"><div class="hd"><span>${ic} ${METRICS[d]}</span><span style="color:${color(v)};font-weight:600">${v}</span></div><div class="bar"><span data-w="${v}" style="width:0;background:${color(v)}"></span></div>`;
    for(const fac of DOMFAC[d]){let c=fac[0],label=fac[1],hn=fac[2],n=p[c+'_c'],near=p[c+'_n'];let cnt=(n===0)?'<span class="warn">0개</span>':((n||0).toLocaleString()+'개');h+=`<div class="ev">· ${label} ${cnt}${hn?(' · 최근접 '+(n===0?'—':dist(near)+walk(near))):''}</div>`}
    h+=`</div>`}
  h+=`</div><div class="flex" style="margin-top:14px;gap:6px"><button class="btn" onclick="addCmp('${p.adm_nm}')"><svg class="i" viewBox="0 0 24 24" width="1em" height="1em" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14M12 5v14"/></svg> 비교담기</button><button class="btn" onclick="shareDong('${p.adm_nm}',this)">이 동네 공유</button></div>`;
  return h;}
// daero 대중교통 door-to-door 소요시간(통근 기준지 설정 시 상세패널에 표시)
function fillTransit(p){
  if(!commuteBase)return;const bf=F.find(f=>f.properties.adm_nm===commuteBase);
  const el=document.getElementById('transitInfo');if(!el||!bf)return;
  const b=bf.properties;if(b.clat==null||p.clat==null){el.textContent='';return;}
  if(p.adm_nm===commuteBase){el.innerHTML='<svg class="i" viewBox="0 0 24 24" width="1em" height="1em" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M8 3.1V7a4 4 0 0 0 8 0V3.1M9 15l-1-1M15 15l1-1"/><path d="M9 19c-2.8 0-5-2.2-5-5v-4a8 8 0 0 1 16 0v4c0 2.8-2.2 5-5 5Z"/><path d="m8 19-2 3M16 19l2 3"/></svg> 기준지 본인';return;}
  const u=`https://daero.duckdns.org/api/plan/coords?fromLat=${b.clat}&fromLon=${b.clon}&toLat=${p.clat}&toLon=${p.clon}&time=09:00`;
  fetch(u).then(r=>r.json()).then(j=>{const e=document.getElementById('transitInfo');if(!e)return;
    if(j&&j.found&&j.durationMin!=null){window._route={j,from:commuteBase,to:p.adm_nm};
      e.innerHTML=`<svg class="i" viewBox="0 0 24 24" width="1em" height="1em" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M8 3.1V7a4 4 0 0 0 8 0V3.1M9 15l-1-1M15 15l1-1"/><path d="M9 19c-2.8 0-5-2.2-5-5v-4a8 8 0 0 1 16 0v4c0 2.8-2.2 5-5 5Z"/><path d="m8 19-2 3M16 19l2 3"/></svg> <b>${commuteBase}</b>→여기 <b style="color:var(--ocean)">약 ${j.durationMin}분</b>`+(j.transfers?` · 환승 ${j.transfers}`:'')+` <a onclick="openRoute()" style="color:var(--sky);cursor:pointer;text-decoration:underline;font-weight:600">경로 보기 →</a>`;}
    else e.innerHTML='<svg class="i" viewBox="0 0 24 24" width="1em" height="1em" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M8 3.1V7a4 4 0 0 0 8 0V3.1M9 15l-1-1M15 15l1-1"/><path d="M9 19c-2.8 0-5-2.2-5-5v-4a8 8 0 0 1 16 0v4c0 2.8-2.2 5-5 5Z"/><path d="m8 19-2 3M16 19l2 3"/></svg> <span style="font-size:11px">대중교통 경로 없음(원거리·비운영)</span>';
  }).catch(()=>{const e=document.getElementById('transitInfo');if(e)e.innerHTML='<svg class="i" viewBox="0 0 24 24" width="1em" height="1em" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M8 3.1V7a4 4 0 0 0 8 0V3.1M9 15l-1-1M15 15l1-1"/><path d="M9 19c-2.8 0-5-2.2-5-5v-4a8 8 0 0 1 16 0v4c0 2.8-2.2 5-5 5Z"/><path d="m8 19-2 3M16 19l2 3"/></svg> <span style="font-size:11px">조회 실패</span>';});
}
let routeLayer=null;
function openRoute(){const R=window._route;if(!R)return;const j=R.j;
  document.getElementById('rmTitle').textContent=`${R.from} → ${R.to}`;
  document.getElementById('rmSummary').innerHTML=`총 <b>${j.durationMin}분</b> · 환승 ${j.transfers||0}회 · ₩${(j.estimatedFareKrw||0).toLocaleString()} <span style="color:var(--mid)">(${j.departure||''}~${j.arrival||''})</span>`;
  const ic={WALK:['<svg class="i" viewBox="0 0 24 24" width="1em" height="1em" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 16v-2.38C4 11.5 2.97 10.5 3 8c.03-2.72 1.49-6 4.5-6C9.37 2 10 3.8 10 5.5c0 3.11-2 5.66-2 8.68V16a2 2 0 1 1-4 0Z"/><path d="M20 20v-2.38c0-2.12 1.03-3.12 1-5.62-.03-2.72-1.49-6-4.5-6C14.63 6 14 7.8 14 9.5c0 3.11 2 5.66 2 8.68V20a2 2 0 1 0 4 0Z"/><path d="M16 17h4M4 13h4"/></svg>','#6a7580'],BUS:['<svg class="i" viewBox="0 0 24 24" width="1em" height="1em" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M8 6v6M15 6v6M2 12h19.6M18 18h3s.5-1.7.8-2.8c.1-.4.2-.8.2-1.2 0-.4-.1-.8-.2-1.2l-1.4-5C20.1 6.8 19.1 6 18 6H4a2 2 0 0 0-2 2v10h3"/><circle cx="7" cy="18" r="2"/><path d="M9 18h5"/><circle cx="16" cy="18" r="2"/></svg>','#3d7a5a'],SUBWAY:['<svg class="i" viewBox="0 0 24 24" width="1em" height="1em" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M8 3.1V7a4 4 0 0 0 8 0V3.1M9 15l-1-1M15 15l1-1"/><path d="M9 19c-2.8 0-5-2.2-5-5v-4a8 8 0 0 1 16 0v4c0 2.8-2.2 5-5 5Z"/><path d="m8 19-2 3M16 19l2 3"/></svg>','#a4583a'],METRO:['<svg class="i" viewBox="0 0 24 24" width="1em" height="1em" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M8 3.1V7a4 4 0 0 0 8 0V3.1M9 15l-1-1M15 15l1-1"/><path d="M9 19c-2.8 0-5-2.2-5-5v-4a8 8 0 0 1 16 0v4c0 2.8-2.2 5-5 5Z"/><path d="m8 19-2 3M16 19l2 3"/></svg>','#a4583a'],RAIL:['<svg class="i" viewBox="0 0 24 24" width="1em" height="1em" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M8 3.1V7a4 4 0 0 0 8 0V3.1M9 15l-1-1M15 15l1-1"/><path d="M9 19c-2.8 0-5-2.2-5-5v-4a8 8 0 0 1 16 0v4c0 2.8-2.2 5-5 5Z"/><path d="m8 19-2 3M16 19l2 3"/></svg>','#4a5aa8'],TRAIN:['<svg class="i" viewBox="0 0 24 24" width="1em" height="1em" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M8 3.1V7a4 4 0 0 0 8 0V3.1M9 15l-1-1M15 15l1-1"/><path d="M9 19c-2.8 0-5-2.2-5-5v-4a8 8 0 0 1 16 0v4c0 2.8-2.2 5-5 5Z"/><path d="m8 19-2 3M16 19l2 3"/></svg>','#4a5aa8']};
  document.getElementById('rmLegs').innerHTML=(j.legs||[]).map(l=>{const [ico,col]=ic[l.mode]||['<svg class="i" viewBox="0 0 24 24" width="1em" height="1em" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 10c0 4.993-5.539 10.193-7.399 11.799a1 1 0 0 1-1.202 0C9.539 20.193 4 14.993 4 10a8 8 0 0 1 16 0"/><circle cx="12" cy="10" r="3"/></svg>','#4e5c66'];
    const label=l.mode==='WALK'?'도보':((l.route?l.route+' ':'')+(l.mode==='BUS'?'버스':(l.mode==='SUBWAY'||l.mode==='METRO')?'지하철':l.mode));
    return `<div class="rmleg"><span class="rmic" style="color:${col}">${ico}</span><div><div class="rmt">${label} · ${l.min}분</div><div class="rmst">${l.from||''} → ${l.to||''} <span>${l.depart||''}~${l.arrive||''}</span></div></div></div>`}).join('');
  document.getElementById('routeModal').style.display='flex';
  if(map){if(routeLayer)routeLayer.remove();routeLayer=L.layerGroup();
    (j.legs||[]).forEach(l=>{if(l.path&&l.path.length>1){const w=l.mode==='WALK';L.polyline(l.path,{color:w?'#8a94a0':'#2f6b8f',weight:w?3:5,opacity:.9,dashArray:w?'3 6':null}).addTo(routeLayer);}});
    routeLayer.addTo(map);try{map.fitBounds(routeLayer.getBounds(),{padding:[50,50]});}catch(e){}}
}
function closeRoute(){document.getElementById('routeModal').style.display='none';if(routeLayer){try{routeLayer.remove();}catch(e){}routeLayer=null;}}
let selL=null;
function selDong(p){if(selL&&selL!==p._l){try{layer.resetStyle(selL);}catch(e){}}selL=p._l;if(selL&&layer){selL.setStyle({weight:3,color:'#16232e',fillOpacity:Math.min(.85,(selL.options.fillOpacity||.32)+.2)});if(selL.bringToFront)selL.bringToFront();}}
function showDetail(p,focus){curDetail=p.adm_nm;writeHash();selDong(p);
  if(IS_TOUCH){openDongModal(p.adm_nm);}   // 모바일: 호버 없이 클릭→상세 모달(한 화면)
  else{const d=document.getElementById('detail');d.innerHTML=detailHTML(p);d.style.display='block';growBars();fillTransit(p);}
  // focus=true(검색·순위·딥링크)일 때만 지도 리프레이밍. 직접클릭은 현재 위치 유지
  if(focus&&p._l&&map){map.invalidateSize();const b=p._l.getBounds();if(b&&b.isValid())map.fitBounds(b,{maxZoom:13,padding:[24,24]});}}
function goDetail(adm){const f=F.find(x=>x.properties.adm_nm===adm);if(!f)return;try{closeDongModal();}catch(e){}document.querySelector('nav .tab[data-v=map]').click();if(IS_TOUCH){var p=f.properties;selDong(p);if(p._l&&map){map.invalidateSize();var b=p._l.getBounds();if(b&&b.isValid())map.fitBounds(b,{maxZoom:13,padding:[24,24]});}}else showDetail(f.properties,true);}
// 스토리 연결(기능 구성): 내 동네 상세 → 그 동네가 속한 지역(시군구) 진단으로 자연스럽게 이어짐
function dongToDiag(adm){const f=F.find(x=>x.properties.adm_nm===adm);if(!f)return;
  const ps=(f.properties.full_nm||'').split(' ');if(ps.length<2)return;const key=ps[0]+' '+ps[1];
  try{closeDongModal();}catch(e){}
  showTab('insight');
  setTimeout(function(){try{setDiagUnit('sgg');}catch(e){}const sb=document.getElementById('diagSearch');if(sb){sb.value=ps[1];}try{pickDiag(key);}catch(e){}
    const el=document.getElementById('v-diag');if(el)el.scrollTop=0;},40);}
// B2C 공유: 카톡 등에 바로 붙일 자동 문구 + 동네 딥링크 (모바일=네이티브 공유시트, 데스크톱=클립보드)
function shareDong(adm,btn){
  const f=F.find(x=>x.properties.adm_nm===adm);if(!f)return;const p=f.properties;
  const r=nliRank.get(adm),pct=r==null?null:Math.max(1,Math.round((1-r)*100));
  const ds=DOMS.map(d=>[d,p['score_'+d]]).filter(x=>x[1]!=null).sort((a,b)=>b[1]-a[1]);
  const top=ds.slice(0,2).map(x=>SHORT[x[0]]).join('·');
  const url=location.origin+location.pathname+'#d='+encodeURIComponent(adm);
  const msg=fullN(p)+' · 동네살기지수 '+nliW(p)+(pct?' (전국 상위 '+pct+'%)':'')+' · 종합 '+gradeOf(p)+'등급\n강점 '+top+(p.price!=null?' · 아파트 평당 '+Math.round(p.price*3.3058).toLocaleString()+'만':'')+'\n'+url;
  if(navigator.share){navigator.share({title:fullN(p)+' 동네살기지수',text:msg}).catch(()=>{});return;}
  const ok=()=>{if(!btn)return;const o=btn.textContent;btn.textContent='복사됨';setTimeout(()=>btn.textContent=o,1400);};
  if(navigator.clipboard&&navigator.clipboard.writeText)navigator.clipboard.writeText(msg).then(ok,()=>prompt('공유 문구 복사',msg));
  else prompt('공유 문구 복사',msg);
}
// B2C 내 동네 추천 마법사 — 가구유형(페르소나 가중치)·예산·통근으로 맞춤 Top10 (기존 PRESETS·hav·nliWith 재사용)
const REC_MAP={'일반':'균등','육아':'영유아 양육','1인':'1인 청년','고령':'고령','반려':'반려동물'};
let recHouse='일반',recBudget=null,recBase=null,recKm=10;
function nliWith(p,ww){let s=0,w=0;DOMS.forEach((d,i)=>{const v=p['score_'+d];if(v!=null&&!isNaN(v)){s+=ww[i]*v;w+=ww[i]}});return w?s/w:null}
function recSetHouse(h,btn){recHouse=h;document.querySelectorAll('#recHouseSeg button').forEach(x=>x.classList.toggle('on',x===btn));}
function recPickBase(adm){recBase=adm;const f=F.find(x=>x.properties.adm_nm===adm),el=document.getElementById('recBaseLabel');if(el)el.innerHTML=f?'<b>'+f.properties.full_nm+'</b> <span role="button" tabindex="0" aria-label="기준지 해제" onclick="recClearBase()" style="cursor:pointer;color:var(--mid)"><svg class="i" viewBox="0 0 24 24" width="1em" height="1em" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M18 6 6 18M6 6l12 12"/></svg></span>':'';document.getElementById('recKmWrap').style.display='flex';}
function recClearBase(){recBase=null;const el=document.getElementById('recBaseLabel');if(el)el.textContent='';document.getElementById('recKmWrap').style.display='none';}
function recCard(p,rank,score){
  const ds=DOMS.map(d=>[d,p['score_'+d]]).filter(x=>x[1]!=null).sort((a,b)=>b[1]-a[1]);
  const chips=ds.slice(0,2).map(x=>'<span class="dchip" style="border-color:'+color(x[1])+'55" onclick="showDom(\''+x[0]+'\')"><b>'+DOMINFO[x[0]][0]+'</b>'+SHORT[x[0]]+' <i style="color:'+color(x[1])+'">'+Math.round(x[1])+'</i></span>').join('');
  return '<div class="card" style="padding:15px">'
    +'<div class="flex" style="justify-content:space-between;align-items:baseline;gap:8px"><b style="font-size:13.5px">'+rank+'. '+fullN(p)+'</b><span style="color:'+color(score)+';font-weight:600;font-size:18px">'+score.toFixed(1)+'</span></div>'
    +'<div class="muted" style="margin:5px 0 9px;font-size:11.5px">'+(p.price!=null?'평당 '+Math.round(p.price*3.3058).toLocaleString()+'만':'가격정보 없음')+(p._km!=null?' · <svg class="i" viewBox="0 0 24 24" width="1em" height="1em" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M8 3.1V7a4 4 0 0 0 8 0V3.1M9 15l-1-1M15 15l1-1"/><path d="M9 19c-2.8 0-5-2.2-5-5v-4a8 8 0 0 1 16 0v4c0 2.8-2.2 5-5 5Z"/><path d="m8 19-2 3M16 19l2 3"/></svg> '+p._km.toFixed(1)+'km(직선)':'')+'</div>'
    +'<div style="margin-bottom:10px">'+chips+'</div>'
    +'<div class="flex" style="gap:6px"><button class="btn on" onclick="openDongModal(\''+p.adm_nm+'\')">상세</button><button class="btn" onclick="shareDong(\''+p.adm_nm+'\',this)">공유</button></div></div>';
}
// 가성비 동네(종합지수 백분위 − 가격 백분위) — 통계 탭에서 추천 탭으로 이동
function renderValueRank(){
  const el=document.getElementById('valueRank');if(!el)return;
  const sf=document.getElementById('valSido');
  if(sf&&!sf.options.length){sf.innerHTML='<option value="">전국</option>'+[...new Set(SP.map(p=>p.sido).filter(Boolean))].sort().map(s=>'<option>'+s+'</option>').join('');sf.onchange=renderValueRank;customSelect(sf);}
  const fs=sf?sf.value:'';
  const pr=SP.filter(p=>p.price!=null&&(p.pop_total||0)>=3000);   // 백분위는 전국 기준(진짜 가성비)
  const nS=pr.map(p=>nliW(p)).sort((a,b)=>a-b),pS=pr.map(p=>p.price).sort((a,b)=>a-b);
  const pctl=(arr,v)=>{let lo=0,hi=arr.length;while(lo<hi){let m=(lo+hi)>>1;if(arr[m]<v)lo=m+1;else hi=m}return lo/arr.length};
  let val=pr.map(p=>({p:p,g:pctl(nS,nliW(p))-pctl(pS,p.price)})).sort((a,b)=>b.g-a.g);
  if(fs)val=val.filter(x=>x.p.sido===fs);
  window._valTop=val.slice(0,12);
  el.innerHTML=val.length?val.slice(0,12).map((x,i)=>{const p=x.p;return '<div class="valcell" onclick="findShowDong(\''+p.adm_nm+'\')"><div class="valnm"><b>'+(i+1)+'.</b> '+p.adm_nm+'<span>'+p.sido+'</span></div><div class="valv"><span class="g" style="background:'+GC[gradeOf(p)]+'">'+gradeOf(p)+'</span> <b>'+nliW(p)+'</b><i>'+Math.round(p.price*3.3058).toLocaleString()+'만/평</i></div></div>'}).join(''):'<div class="muted">해당 지역에 실거래 데이터가 있는 동이 없습니다.</div>';
}
function shareValue(btn){
  const top=(window._valTop||[]).slice(0,5);if(!top.length)return;
  const sf=document.getElementById('valSido'),region=(sf&&sf.value)?sf.value:'전국';
  const lines=top.map((x,i)=>(i+1)+'. '+x.p.adm_nm+' ('+nliW(x.p)+'점·평당 '+Math.round(x.p.price*3.3058).toLocaleString()+'만)');
  const url=location.origin+location.pathname+'#v=rec';
  const msg=region+' 가성비 동네 5곳 — 살기지수가 높고 아파트값이 낮은 순\n'+lines.join('\n')+'\n'+url;
  if(navigator.share){navigator.share({title:region+' 가성비 동네',text:msg}).catch(()=>{});return;}
  const ok=()=>{const o=btn.textContent;btn.textContent='복사됨';setTimeout(()=>btn.textContent=o,1400);};
  if(navigator.clipboard&&navigator.clipboard.writeText)navigator.clipboard.writeText(msg).then(ok,()=>prompt('공유 문구',msg));
  else prompt('공유 문구',msg);
}
function renderFind(){renderValueRank();renderFindRankTop();document.getElementById('findLanding').style.display='block';document.getElementById('findResult').style.display='none';}
function renderFindRankTop(){const el=document.getElementById('findRankTop');if(!el)return;
  const arr=F.map(f=>f.properties).filter(p=>(p.pop_total||0)>0).sort((a,b)=>nliW(b)-nliW(a)).slice(0,8);
  el.innerHTML=arr.map((p,i)=>'<div class="valcell" onclick="findShowDong(\''+p.adm_nm+'\')"><div class="valnm"><b>'+(i+1)+'.</b> '+p.adm_nm+'<span>'+(p.sido||'')+'</span></div><div class="valv"><span class="g" style="background:'+GC[gradeOf(p)]+'">'+gradeOf(p)+'</span> <b>'+nliW(p)+'</b></div></div>').join('');}
function findOpen(mode){document.getElementById('findLanding').style.display='none';const r=document.getElementById('findResult');r.style.display='block';
  ['findDongCard','recResults','rankPanel'].forEach(id=>{const e=document.getElementById(id);if(e)e.style.display=(id===mode?'block':'none')});
  r.style.animation='none';void r.offsetWidth;r.style.animation='vin .3s cubic-bezier(.22,1,.36,1)';const app=document.getElementById('app');if(app)app.scrollTop=0;}
function findBack(){document.getElementById('findResult').style.display='none';document.getElementById('findLanding').style.display='block';const app=document.getElementById('app');if(app)app.scrollTop=0;}
function findShowDong(adm){const f=F.find(x=>x.properties.adm_nm===adm);if(!f)return;document.getElementById('findDongCard').innerHTML=findDongHTML(f.properties);findOpen('findDongCard');}
function findShowRank(){findOpen('rankPanel');renderRank();}
function findDongHTML(p){const doms=DOMS.map(d=>[d,p['score_'+d]]).filter(x=>x[1]!=null).sort((a,b)=>b[1]-a[1]);
  const strong=doms.slice(0,3),weak=doms.slice(-3).reverse();
  const chip=(x,col)=>'<span class="dchip" style="border-color:'+col+'55;cursor:default"><b>'+DOMINFO[x[0]][0]+'</b>'+SHORT[x[0]]+' <i style="color:'+col+'">'+Math.round(x[1])+'</i></span>';
  const pr=p.price!=null?Math.round(p.price*3.3058).toLocaleString()+'만/평':'실거래 없음';
  const _r=nliRank.get(p.adm_nm),pct=_r==null?null:Math.max(1,Math.round((1-_r)*100));
  const _sgg=(p.full_nm||'').split(' ')[1]||'';
  return '<div class="card"><div class="flex" style="justify-content:space-between;align-items:flex-start;gap:12px">'
    +'<div style="min-width:0"><h2 style="margin:0">'+fullN(p)+'</h2><div class="muted" style="margin-top:4px">'+(p.cohort||'')+' · 인구 '+(p.pop_total||0).toLocaleString()+'명 · 평당 '+pr+'</div>'
    +(pct?'<div style="margin-top:8px;display:inline-block;background:var(--line2);color:var(--ink);font-weight:500;font-size:13px;border-radius:6px;padding:4px 12px">전국 상위 '+pct+'%</div>':'')+(p.nli_coh!=null?'<div style="margin-top:8px;margin-left:6px;display:inline-block;background:var(--line2);color:var(--ink);font-weight:500;font-size:13px;border-radius:6px;padding:4px 12px" title="같은 도농 유형끼리 공정 비교">동일 유형 내 상위 '+Math.max(1,Math.round(100-p.nli_coh))+'%</div>':'')+'</div>'
    +'<div style="text-align:right;flex-shrink:0"><span class="g" style="background:'+GC[gradeOf(p)]+';font-size:15px;padding:3px 10px">'+gradeOf(p)+'</span><div style="font-size:30px;font-weight:600;color:var(--ocean);line-height:1.15">'+nliW(p)+'</div><div class="muted" style="font-size:11px">종합 살기지수</div></div></div>'
    +'<div style="margin-top:16px"><div class="fld">강점 도메인</div><div style="margin-top:6px">'+strong.map(x=>chip(x,'#2f6b4e')).join('')+'</div></div>'
    +'<div style="margin-top:12px"><div class="fld">약한 도메인</div><div style="margin-top:6px">'+weak.map(x=>chip(x,'#b0603f')).join('')+'</div></div>'
    +(_sgg?'<div style="margin-top:14px;padding-top:13px;border-top:1px solid var(--line)"><a onclick="dongToDiag(\''+p.adm_nm+'\')" style="color:var(--ocean);cursor:pointer;font-weight:600;font-size:13px">이 동네가 속한 <b>'+_sgg+'</b> 생활여건 진단 보기 →</a></div>':'')+'<div class="flex" style="margin-top:14px;gap:8px"><button class="btn on" onclick="goDetail(\''+p.adm_nm+'\')">지도에서 자세히</button><button class="btn" onclick="addCmp(\''+p.adm_nm+'\')"><svg class="i" viewBox="0 0 24 24" width="1em" height="1em" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14M12 5v14"/></svg> 비교에 담기</button></div></div>';}
function recRun(){
  const ww=PRESETS[REC_MAP[recHouse]]||PRESETS['균등'];
  let arr=SP.filter(p=>(p.pop_total||0)>0);
  if(recBudget)arr=arr.filter(p=>p.price!=null&&p.price*3.3058<=recBudget);
  if(recBase){const bf=F.find(f=>f.properties.adm_nm===recBase),bp=bf&&bf.properties;
    if(bp&&bp.clat!=null)arr=arr.filter(p=>{if(p.clat==null)return false;p._km=hav(bp.clat,bp.clon,p.clat,p.clon);return p._km<=recKm;});}
  const top=arr.map(p=>({p:p,s:nliWith(p,ww)})).filter(x=>x.s!=null).sort((a,b)=>b.s-a.s).slice(0,10);
  const el=document.getElementById('recResults');findOpen('recResults');
  if(!top.length){el.innerHTML='<div class="card muted">조건에 맞는 동네가 없습니다. 예산을 높이거나 통근 반경을 넓혀보세요.</div>';return;}
  const cond=[REC_MAP[recHouse]!=='균등'?recHouse+' 가중치':'균등 가중치'];
  if(recBudget)cond.push('평당 ≤'+recBudget.toLocaleString()+'만');
  if(recBase){const bf=F.find(f=>f.properties.adm_nm===recBase);cond.push((bf?bf.properties.adm_nm:recBase)+' '+recKm+'km 이내');}
  el.innerHTML='<h2 style="margin:0 0 4px">맞춤 동네 Top '+top.length+'</h2><div class="muted" style="margin-bottom:14px">조건: '+cond.join(' · ')+' · 클릭 → 지도 상세</div><div class="recgrid">'+top.map((x,i)=>recCard(x.p,i+1,x.s)).join('')+'</div>';
}
function showDom(d){mMode='basic';document.querySelectorAll('#modes button').forEach(x=>x.classList.toggle('on',x.dataset.m==='basic'));document.querySelector('nav .tab[data-v=map]').click();const s=document.getElementById('metric');if(s){s.value=d;s.dispatchEvent(new Event('change'));}}

// 통근 보정 — 기준지 중심점(clat/clon)에서 직선거리(도로 라우팅은 향후) 이내로 좁혀 NLI 순 제시
let commuteBase=null, commuteKm=10, cohortKey='cohort';
function hav(a,b,c,d){const R=6371,r=Math.PI/180,dLa=(c-a)*r,dLo=(d-b)*r;const s=Math.sin(dLa/2)**2+Math.cos(a*r)*Math.cos(c*r)*Math.sin(dLo/2)**2;return 2*R*Math.asin(Math.sqrt(s));}
function renderRank(){
  const rm=document.getElementById('rankMetric');if(!rm.options.length){for(const k in METRICS){if(k==='grade')continue;let o=document.createElement('option');o.value=k;o.text=METRICS[k];rm.add(o)}rm.onchange=renderRank;}
  const rs=document.getElementById('rankSido');if(!rs.options.length){rs.innerHTML='<option value="">전국</option>'+[...new Set(F.map(f=>f.properties.sido))].sort().map(s=>`<option>${s}</option>`).join('');rs.onchange=renderRank;}
  document.getElementById('rankCohort').onchange=renderRank;
  const m=rm.value||'NLI',sido=rs.value,coh=document.getElementById('rankCohort').value;
  let arr=F.filter(f=>(!sido||f.properties.sido===sido)&&(!coh||f.properties.cohort===coh));
  // 통근 보정: 기준지 반경 내로 필터 + 거리 부여
  const bf=commuteBase?F.find(f=>f.properties.adm_nm===commuteBase):null, cOn=!!(bf&&bf.properties.clat!=null);
  if(cOn){const bp=bf.properties;
    arr=arr.filter(f=>{const p=f.properties;if(p.clat==null)return false;p._km=hav(bp.clat,bp.clon,p.clat,p.clon);return p._km<=commuteKm;});}
  arr.sort((a,b)=>(metricVal(b.properties,m)-metricVal(a.properties,m)));
  document.getElementById('rankCount').textContent=arr.length.toLocaleString()+'개'+(cOn?` · ${commuteBase} 반경 ${commuteKm}km`:'');
  let rows=arr.slice(0,300).map((f,i)=>{const p=f.properties;
    return `<tr data-adm="${p.adm_nm}"><td class="n">${i+1}</td><td>${fullN(p)}</td>${cOn?`<td class="n" style="color:var(--terra);font-weight:600">${p._km.toFixed(1)}km</td>`:''}<td><span class="g" style="background:${GC[gradeOf(p)]}">${gradeOf(p)}</span></td>
      <td class="n"><b>${metricVal(p,m)}</b></td>${DOMS.map(d=>`<td class="n" style="color:${color(p['score_'+d])}">${p['score_'+d]==null?'–':p['score_'+d]}</td>`).join('')}
      <td><span style="cursor:pointer" role="button" tabindex="0" aria-label="비교에 담기" onclick="event.stopPropagation();addCmp('${p.adm_nm}')"><svg class="i" viewBox="0 0 24 24" width="1em" height="1em" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14M12 5v14"/></svg></span> <span class="heart" role="button" tabindex="0" aria-label="관심 동네" onclick="event.stopPropagation();toggleFav('${p.adm_nm}',1)">${fav.includes(p.adm_nm)?'<svg class="i" viewBox="0 0 24 24" width="1em" height="1em" fill="currentColor" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M19 14c1.49-1.46 3-3.21 3-5.5A5.5 5.5 0 0 0 16.5 3c-1.76 0-3 .5-4.5 2-1.5-1.5-2.74-2-4.5-2A5.5 5.5 0 0 0 2 8.5c0 2.3 1.5 4.05 3 5.5l7 7Z"/></svg>':'<svg class="i" viewBox="0 0 24 24" width="1em" height="1em" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M19 14c1.49-1.46 3-3.21 3-5.5A5.5 5.5 0 0 0 16.5 3c-1.76 0-3 .5-4.5 2-1.5-1.5-2.74-2-4.5-2A5.5 5.5 0 0 0 2 8.5c0 2.3 1.5 4.05 3 5.5l7 7Z"/></svg>'}</span></td></tr>`}).join('');
  document.getElementById('rankTable').innerHTML=`<thead><tr><th>#</th><th>지역</th>${cOn?'<th>거리</th>':''}<th>등급</th><th>${METRICS[m]}</th>${DOMS.map(d=>`<th>${METRICS[d].slice(0,2)}</th>`).join('')}<th></th></tr></thead><tbody>${rows}</tbody>`;
  document.querySelectorAll('#rankTable tbody tr').forEach(tr=>tr.onclick=()=>goDetail(tr.dataset.adm));
}
function setCommuteBase(adm){commuteBase=adm;
  document.getElementById('commuteInfo').innerHTML=`<b style="color:var(--ocean)">${adm}</b> 기준 · <span style="font-size:11px">동 클릭 시 <svg class="i" viewBox="0 0 24 24" width="1em" height="1em" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M8 3.1V7a4 4 0 0 0 8 0V3.1M9 15l-1-1M15 15l1-1"/><path d="M9 19c-2.8 0-5-2.2-5-5v-4a8 8 0 0 1 16 0v4c0 2.8-2.2 5-5 5Z"/><path d="m8 19-2 3M16 19l2 3"/></svg>대중교통 시간</span> ·`;
  document.getElementById('commuteKmWrap').style.display='inline-flex';renderRank();writeHash();}

function addCmp(adm){if(cmp.includes(adm)){openCmpPanel();return;}if(cmp.length>=4){alert('최대 4곳까지 비교할 수 있어요');return;}cmp.push(adm);openCmpPanel();renderCmpPanel();}
function openCmpPanel(){document.getElementById('cmpPanel').classList.add('on');document.getElementById('cmpBackdrop').classList.add('on');}
function closeCmpPanel(){document.getElementById('cmpPanel').classList.remove('on');document.getElementById('cmpBackdrop').classList.remove('on');}
const CMPCOL=['#2f6b4e','#c47c52','#3f8fa8','#d4a056'];
function radarSVG(ps){
  const N=DOMS.length,cx=155,cy=150,R=106,ang=i=>(-90+i*360/N)*Math.PI/180,pt=(i,r)=>[cx+r*Math.cos(ang(i)),cy+r*Math.sin(ang(i))];
  let g='';
  [0.25,0.5,0.75,1].forEach(t=>{g+='<polygon points="'+DOMS.map((_,i)=>pt(i,R*t).map(v=>v.toFixed(1)).join(',')).join(' ')+'" fill="none" stroke="#e7e1d5" stroke-width="1"/>';});
  DOMS.forEach((d,i)=>{const a=pt(i,R);g+='<line x1="'+cx+'" y1="'+cy+'" x2="'+a[0].toFixed(1)+'" y2="'+a[1].toFixed(1)+'" stroke="#eee"/>';const l=pt(i,R+15);g+='<text x="'+l[0].toFixed(1)+'" y="'+l[1].toFixed(1)+'" font-size="12" text-anchor="middle" dominant-baseline="middle" fill="#4e5c66">'+SHORT[d]+'</text>';});
  ps.forEach((p,k)=>{const col=CMPCOL[k%4],pts=DOMS.map((d,i)=>pt(i,R*((p['score_'+d]||0)/100)).map(x=>x.toFixed(1)).join(',')).join(' ');
    g+='<polygon points="'+pts+'" fill="'+col+'26" stroke="'+col+'" stroke-width="2"/>';});
  return '<svg viewBox="0 0 310 300" style="width:100%;max-width:340px">'+g+'</svg>';
}
function renderCmpPanel(){
  const cnt=document.getElementById('cmpCount'),rad=document.getElementById('cmpRadar'),b=document.getElementById('cmpBody');
  if(cnt)cnt.textContent=cmp.length?'· '+cmp.length+'곳':'';
  if(!cmp.length){rad.innerHTML='';b.innerHTML='<div class="muted" style="padding:26px 6px;text-align:center;line-height:1.7">비교할 지역이 없습니다.<br>검색하거나, 순위·지도·추천에서 <b><svg class="i" viewBox="0 0 24 24" width="1em" height="1em" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14M12 5v14"/></svg></b>로 담으세요.</div>';writeHash();return;}
  const ps=cmp.map(a=>{const ff=F.find(x=>x.properties.adm_nm===a);return ff&&ff.properties;}).filter(Boolean);
  rad.innerHTML=radarSVG(ps)+'<div style="display:flex;flex-direction:column;gap:5px;margin-top:8px;align-items:flex-start;padding:0 6px">'+ps.map((p,k)=>'<span style="font-size:12.5px;display:inline-flex;align-items:center;gap:6px"><i style="width:11px;height:11px;border-radius:3px;background:'+CMPCOL[k%4]+';display:inline-block;flex-shrink:0"></i><b>'+p.adm_nm+'</b> <span class="muted">'+(p.sido||'')+'</span> <span style="color:var(--ocean);font-weight:600">'+nliW(p)+'</span> <span style="cursor:pointer;color:var(--light)" role="button" tabindex="0" aria-label="비교에서 빼기" onclick="cmp=cmp.filter(x=>x!==\''+p.adm_nm+'\');renderCmpPanel()"><svg class="i" viewBox="0 0 24 24" width="1em" height="1em" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M18 6 6 18M6 6l12 12"/></svg></span></span>').join('')+'</div>';
  const best=d=>Math.max.apply(null,ps.map(p=>p['score_'+d]==null?-1:p['score_'+d]));
  let rows='<tr><td><b>종합 지수</b></td>'+ps.map(p=>'<td class="n"><b style="color:var(--ocean)">'+nliW(p)+'</b></td>').join('')+'</tr>';
  DOMS.forEach(d=>{rows+='<tr><td>'+DOMINFO[d][0]+' '+SHORT[d]+'</td>'+ps.map(p=>{const v=p['score_'+d];return '<td class="n" style="'+(v!=null&&v===best(d)?'background:#e4f0e8;font-weight:600':'')+'">'+(v==null?'–':v)+'</td>';}).join('')+'</tr>';});
  b.innerHTML='<div style="overflow:auto"><table style="font-size:12.5px"><tr><th></th>'+ps.map((p,k)=>'<th style="font-size:11px;color:'+CMPCOL[k%4]+'">'+p.adm_nm+'</th>').join('')+'</tr>'+rows+'</table></div><div class="muted" style="font-size:11px;margin-top:8px">각 행 최고값 초록 강조 · 점수는 전국 백분위</div>';
  writeHash();
}


// 페르소나 프리셋 적용(가중치 W 설정 → 지도 사이드바 슬라이더·지도·순위 즉시 반영). 맞춤설정 탭은 지도 사이드바로 통합됨.
function setPreset(k){W=PRESETS[k].slice();const mp=document.getElementById('mpersona');if(mp&&PRESETS[k])mp.value=k;renderMapSliders();recompRank();if(layer)layer.setStyle(mStyle);writeHash()}

/* ---------- 지역 통계 탭 (지역 특성 × 도메인 중심) ---------- */
const DKEYS=['D1','D2','D3','D4','D5','D6','D7','D8','D9'];
const REG=[['dens','인구밀도'],['pop','인구'],['eld','고령비중'],['yth','유소년비중'],['apt','아파트비율'],['old','노후주택비율'],['price','아파트값']];
const VARS={dens:'인구밀도(로그)',pop:'인구(로그)',eld:'고령비중%',yth:'유소년%',inf:'영유아%',apt:'아파트비율%',old:'노후주택비율%',price:'아파트 평당가(만원)',NLI:'종합지수',D1:'의료',D2:'교육',D3:'생활편의',D4:'문화여가',D5:'교통',D6:'안전',D7:'환경',D8:'복지',D9:'반려'};
const SP=F.map(f=>f.properties);
function sval(p,k){
  if(k==='NLI')return nliW(p);
  if(k==='dens')return p.dens!=null?Math.log10(1+p.dens):null;
  if(k==='pop')return p.pop_total!=null?Math.log10(1+p.pop_total):null;
  if(k==='eld')return p.r_eld!=null?p.r_eld*100:null;
  if(k==='yth')return p.r_yth!=null?p.r_yth*100:null;
  if(k==='inf')return p.r_inf!=null?p.r_inf*100:null;
  if(k==='apt')return p.r_apt!=null?p.r_apt*100:null;
  if(k==='old')return p.r_old!=null?p.r_old*100:null;
  if(k==='price')return p.price!=null?p.price*3.3058:null;   // ㎡당 만원 → 평당 만원
  return p['score_'+k];
}
function pearson(xs,ys){let n=0,sx=0,sy=0,sxx=0,syy=0,sxy=0;for(let i=0;i<xs.length;i++){const a=xs[i],b=ys[i];if(a==null||b==null||isNaN(a)||isNaN(b))continue;n++;sx+=a;sy+=b;sxx+=a*a;syy+=b*b;sxy+=a*b;}if(n<2)return NaN;const c=sxy-sx*sy/n;return c/Math.sqrt((sxx-sx*sx/n)*(syy-sy*sy/n));}
function ols(xs,ys){const px=[],py=[];for(let i=0;i<xs.length;i++){const a=xs[i],b=ys[i];if(a!=null&&b!=null&&!isNaN(a)&&!isNaN(b)){px.push(a);py.push(b);}}const n=px.length,sx=px.reduce((s,v)=>s+v,0),sy=py.reduce((s,v)=>s+v,0),sxx=px.reduce((s,v)=>s+v*v,0),sxy=px.reduce((s,v,i)=>s+v*py[i],0);const sl=(n*sxy-sx*sy)/(n*sxx-sx*sx),ic=(sy-sl*sx)/n,r=pearson(px,py);return{slope:sl,intercept:ic,r2:r*r,r,n};}
function toggleFav(adm,re){const i=fav.indexOf(adm);if(i<0)fav.push(adm);else fav.splice(i,1);localStorage.setItem('nli_fav',JSON.stringify(fav));
  if(document.getElementById('detail').style.display==='block'){const f=F.find(x=>x.properties.adm_nm===adm);if(f)document.getElementById('detail').innerHTML=detailHTML(f.properties)}if(re)renderRank();}
/* 커스텀 셀렉트: 네이티브 select를 감싸 숨기고 스타일 드롭다운으로 대체(옵션은 실시간 반영) */
function customSelect(sel){
  if(sel._cs)return; sel._cs=1;
  const wrap=document.createElement('div');wrap.className='csel';
  sel.parentNode.insertBefore(wrap,sel);wrap.appendChild(sel);sel.style.display='none';
  const trig=document.createElement('div');trig.className='csel-trig';wrap.appendChild(trig);
  const pan=document.createElement('div');pan.className='csel-pan';wrap.appendChild(pan);
  const sync=()=>{trig.textContent=(sel.options[sel.selectedIndex]||{}).text||'';};
  const build=()=>{pan.innerHTML='';[...sel.options].forEach(o=>{const it=document.createElement('div');it.className='csel-it'+(o.value===sel.value?' on':'');it.textContent=o.text;it.onclick=e=>{e.stopPropagation();sel.value=o.value;sync();wrap.classList.remove('open');sel.dispatchEvent(new Event('change'));};pan.appendChild(it);});};
  trig.onclick=e=>{e.stopPropagation();const op=wrap.classList.contains('open');document.querySelectorAll('.csel.open').forEach(x=>x.classList.remove('open'));if(!op){build();wrap.classList.add('open');}};
  new MutationObserver(sync).observe(sel,{childList:true});
  sel.addEventListener('change',sync);sync();
}
document.addEventListener('click',()=>document.querySelectorAll('.csel.open').forEach(x=>x.classList.remove('open')));
/* 막대 성장 애니메이션: data-w(%너비)/data-h(%높이) → 다음 프레임에 목표값 적용 */
function growBars(){requestAnimationFrame(()=>{document.querySelectorAll('[data-w]').forEach(e=>{e.style.width=e.dataset.w+'%';e.removeAttribute('data-w');});document.querySelectorAll('[data-h]').forEach(e=>{e.style.height=e.dataset.h+'%';e.removeAttribute('data-h');});});}
document.getElementById('foot1').innerHTML='전국 3,559개 읍면동을 9개 도메인·32개 공공데이터 지표로 본 생활여건 · 전국 상대평가(백분위) <b>참고용</b> · <a onclick="openSrc()" style="cursor:pointer;color:var(--ocean);font-weight:600">출처 →</a> · <a onclick="openMethod()" style="cursor:pointer;color:var(--ocean);font-weight:600">방법론·한계 →</a><br><a href="mailto:lucestdail@kakao.com?subject=%5B%EB%8F%99%EB%84%A4%EC%82%B4%EA%B8%B0%EC%A7%80%EC%88%98%5D%20%EB%AC%B8%EC%9D%98" style="display:inline-block;margin-top:8px;color:var(--ocean);font-weight:600;text-decoration:none">문의</a>';
/* ---------- 공유 딥링크: 현재 상태 ↔ location.hash ---------- */
function curTab(){const t=document.querySelector('nav .tab.on');return t?t.dataset.v:'map';}
function writeHash(){if(applyingHash)return;
  const q=[],v=curTab();if(v!=='map')q.push('v='+v);
  if(curDetail)q.push('d='+encodeURIComponent(curDetail));
  if(W.some(x=>Math.abs(x-1)>1e-6))q.push('w='+W.map(x=>+(+x).toFixed(2)).join(','));
  if(mMetric&&mMetric!=='NLI')q.push('m='+mMetric);
  if(mMode&&mMode!=='basic')q.push('md='+mMode);
  if(commuteBase){q.push('cb='+encodeURIComponent(commuteBase));q.push('ck='+commuteKm);}
  if(cmp.length)q.push('c='+cmp.map(encodeURIComponent).join('~'));
  const h=q.join('&');
  try{history.replaceState(null,'',h?('#'+h):(location.pathname+location.search));}catch(e){}
}
function applyHash(){
  const raw=((location.hash&&location.hash.length>1)?location.hash:(_boot||'')).replace(/^#/,'');_boot='';if(!raw)return;
  const P={};raw.split('&').forEach(kv=>{const i=kv.indexOf('=');if(i>0){try{P[kv.slice(0,i)]=decodeURIComponent(kv.slice(i+1));}catch(e){}}});
  applyingHash=true;
  try{
    if(P.w){const a=P.w.split(',').map(Number);if(a.length===W.length&&a.every(x=>!isNaN(x))){for(let i=0;i<W.length;i++)W[i]=a[i];recompRank();}}
    if(P.m)mMetric=P.m;
    if(P.md)mMode=P.md;
    if(P.cb){commuteBase=P.cb;commuteKm=+P.ck||10;}
    if(P.c)cmp=P.c.split('~').filter(Boolean).slice(0,4);
    let v=P.d?'map':(P.v||'map');
    const alias={home:'map',rec:'find',rank:'find',compare:'insight',stats:'insight',diag:'insight'};
    if(alias[v])v=alias[v];
    showTab(v);
    if(P.md)document.querySelectorAll('#modes button').forEach(x=>x.classList.toggle('on',x.dataset.m===P.md));
    const ms=document.getElementById('metric');if(ms){ms.value=mMetric;ms.dispatchEvent(new Event('change'));}
    if(P.cb){const ci=document.getElementById('commuteInfo');if(ci){ci.innerHTML='<b style="color:var(--ocean)">'+P.cb+'</b> 기준 ·';document.getElementById('commuteKmWrap').style.display='inline-flex';document.getElementById('commuteKm').value=commuteKm;document.getElementById('commuteKmV').textContent=commuteKm+'km';}if(v==='find')renderRank();}
    if(P.d){const f=F.find(x=>x.properties.adm_nm===P.d);if(f)showDetail(f.properties,true);}
    if(cmp.length){renderCmpPanel();openCmpPanel();}
  }catch(e){}
  applyingHash=false;
  if(typeof mRedraw==='function')mRedraw();
  writeHash();
}
/* ── 지역 생활여건 진단 (B2G) ── 지자체=full_nm.split[1] (자치구 분리·일반구는 시로 병합) */
let diagSel=null,diagSort='nli',diagCur=null,diagCmp=[],diagUnit='dong',_diagDong=null;
function diagData(){
  const G={};
  SP.forEach(p=>{if((p.pop_total||0)<=0)return;const ps=(p.full_nm||'').split(' ');if(ps.length<2)return;
    const key=ps[0]+' '+ps[1];(G[key]=G[key]||{key:key,sido:ps[0],sgg:ps[1],dongs:[]}).dongs.push(p);});
  const nat={};DKEYS.forEach(d=>{const vs=SP.filter(p=>(p.pop_total||0)>0&&p['score_'+d]!=null).map(p=>p['score_'+d]);nat[d]=vs.reduce((a,b)=>a+b,0)/(vs.length||1);});
  const rows=Object.values(G).map(g=>{
    const nv=g.dongs.map(nliW).filter(v=>v!=null);g.nli=nv.reduce((a,b)=>a+b,0)/(nv.length||1);
    g.dom={};DKEYS.forEach(d=>{const vs=g.dongs.map(p=>p['score_'+d]).filter(v=>v!=null);g.dom[d]=vs.reduce((a,b)=>a+b,0)/(vs.length||1);});
    g.rankDom=DKEYS.map(d=>[d,g.dom[d]-nat[d]]).sort((a,b)=>a[1]-b[1]);
    g.blind=[];g.dongs.forEach(p=>DKEYS.forEach(d=>{if(isBlind(p,d))g.blind.push({p:p,d:d,v:p['score_'+d]})}));
    g.blind.sort((a,b)=>(b.p.pop_total||0)-(a.p.pop_total||0));g.blindN=g.blind.length;
    g.pop=g.dongs.reduce((a,p)=>a+(p.pop_total||0),0);g.gtype=/구$/.test(g.sgg)?'자치구':/군$/.test(g.sgg)?'군':'시';return g;});
  const _byT={};rows.forEach(r=>{(_byT[r.gtype]=_byT[r.gtype]||[]).push(r)});Object.values(_byT).forEach(arr=>{arr.sort((a,b)=>a.nli-b.nli);arr.forEach((r,i)=>{r.typeRank=i+1;r.typeTotal=arr.length})});
  return {rows:rows,nat:nat};
}
function diagCardHTML(g,rankOf,total){
  const gc=g.dongs.reduce((m,p)=>{const gr=gradeOf(p);m[gr]=(m[gr]||0)+1;return m},{});
  const gdist=['S','A','B','C','D'].filter(x=>gc[x]).map(x=>`<span style="color:${GC[x]};font-weight:600">${x}</span> ${gc[x]}`).join(' · ');
  const weak=g.rankDom.slice(0,3),strong=g.rankDom.slice(-2).reverse();
  const chip=(d,dv,neg)=>`<span class="dchip" style="border-color:${neg?'#b0603f':'#2f6b4e'}55" onclick="showDom('${d}')"><b>${DOMINFO[d][0]}</b>${SHORT[d]} <i style="color:${dv>=0?'#2f6b4e':'#b0603f'}">${dv>=0?'+':''}${Math.round(dv)}</i></span>`;
  const bl=g.blind.slice(0,9).map(b=>`<div class="valcell" onclick="goDetail('${b.p.adm_nm}')"><div class="valnm">${b.p.adm_nm}<span>${(b.p.pop_total||0).toLocaleString()}명</span></div><div class="valv"><span class="dchip" style="border-color:#b0603f55;margin:0"><b>${DOMINFO[b.d][0]}</b>${SHORT[b.d]}</span> <b style="color:#b0603f">${Math.round(b.v)}</b></div></div>`).join('');
  return `<div class="flex" style="justify-content:space-between;align-items:flex-start;gap:12px">
    <div style="min-width:0"><h3 style="margin:0 0 4px">${g.sido} ${g.sgg}</h3>
      <div class="muted">전국 취약순위 <b style="color:var(--terra)">${rankOf.get(g.key)}</b>/${total}${g.typeRank?` · 동일 유형(${g.gtype}) 중 <b style="color:var(--ocean)">${g.typeRank}</b>/${g.typeTotal}`:''} · 인구 ${g.pop.toLocaleString()}명 · ${g.dongs.length}개 동 · 등급 ${gdist||'—'}</div></div>
    <div style="flex-shrink:0;display:flex;flex-wrap:wrap;gap:4px 16px;align-items:baseline;margin-top:4px">
      <a href="javascript:void 0" onclick="printDiagReport();return false" style="font-size:13px;color:var(--ocean);white-space:nowrap;font-weight:500">진단 리포트(PDF) →</a>
      <a href="javascript:void 0" onclick="diagToMap();return false" style="font-size:13px;color:var(--mid);white-space:nowrap">지도에서 보기 →</a></div></div>
   <div class="dkpi">
     <div class="kpi"><b style="color:${color(g.nli)}">${g.nli.toFixed(1)}</b><span>평균 종합지수 · 전국 백분위</span></div>
     <div class="kpi"><b style="color:var(--terra)">${g.blindN}</b><span>사각지대 · 동 × 도메인</span></div></div>
   <div class="grid2" style="margin-top:16px;gap:16px">
     <div><div class="fld" style="color:#b0603f;font-size:11.5px">취약 도메인 <span class="muted" style="font-weight:400">전국 평균 대비</span></div>
       <div style="margin-top:8px">${weak.map(w=>chip(w[0],w[1],true)).join('')}</div></div>
     <div><div class="fld" style="color:#2f6b4e;font-size:11.5px">상대 강점 <span class="muted" style="font-weight:400">전국 평균 대비</span></div>
       <div style="margin-top:8px">${strong.map(w=>chip(w[0],w[1],false)).join('')}</div></div></div>
   <div style="margin-top:18px"><div class="fld" style="font-size:11.5px">사각지대 동 <span class="muted" style="font-weight:400">인구 많은 순 · 클릭 → 지도 상세</span></div>
     ${g.blindN?`<div class="valgrid" style="margin-top:8px">${bl}</div>`+(g.blindN>9?`<div class="muted" style="margin-top:8px">외 ${g.blindN-9}건</div>`:''):'<div class="muted" style="margin-top:8px">사각지대 없음 — 인구 1만+ 동에서 하위 20% 도메인 없음</div>'}</div>`;
}
function renderDiag(){return diagUnit==='dong'?renderDiagDong():renderDiagSgg();}
function setDiagUnit(u){
  diagUnit=u;diagSel=null;diagCmp=[];
  var seg=document.getElementById('diagUnitSeg');if(seg)seg.querySelectorAll('[data-u]').forEach(function(b){b.classList.toggle('on',b.dataset.u===u);});
  var so=document.getElementById('diagSort');
  so.innerHTML=(u==='dong'
    ?'<option value="nli">취약(종합 낮은) 순</option><option value="nli_desc">우수(종합 높은) 순</option><option value="blind">사각지대 도메인 많은 순</option><option value="coh">동일유형 하위 순</option><option value="pop">인구 많은 순</option>'
    :'<option value="nli">취약(평균지수 낮은) 순</option><option value="nli_desc">우수(평균지수 높은) 순</option><option value="blind">사각지대 많은 순</option><option value="blind_asc">사각지대 적은 순</option><option value="pop">인구 많은 순</option><option value="dongs">관할 동 많은 순</option>');
  diagSort='nli';so.value='nli';
  if(!so._w){so._w=1;so.onchange=function(){diagSort=so.value;renderDiag();};customSelect(so);}
  var sb=document.getElementById('diagStatBtn');if(sb)sb.style.display=(u==='sgg'?'inline-block':'none');
  var lb=document.getElementById('diagUnitLabel');if(lb)lb.textContent=(u==='dong'?'— 전국 읍면동':'— 지자체 229곳');
  renderDiag();
}
function pickDiagDong(adm){diagSel=adm;renderDiag();if(IS_TOUCH)showDiagCardModal();}
function showDiagCardModal(){var c=document.getElementById('diagCard');if(!c||!c.innerHTML.trim())return;document.getElementById('dongModalBody').innerHTML=c.innerHTML;document.getElementById('dongModal').style.display='flex';growBars();}
function diagDongCardHTML(p,nat,rank,total){
  var nv=nliW(p)||0,gr=gradeOf(p);
  var rankDom=DKEYS.map(function(d){return [d,(p['score_'+d]||0)-nat[d]];}).sort(function(a,b){return a[1]-b[1];});
  var weak=rankDom.slice(0,3),strong=rankDom.slice(-2).reverse();
  var blind=DKEYS.filter(function(d){return isBlind(p,d);});
  var coh=p.nli_coh!=null?Math.max(1,Math.round(100-p.nli_coh)):null;
  var chip=function(d,dv,neg){return '<span class="dchip" style="border-color:'+(neg?'#b0603f':'#2f6b4e')+'55" onclick="showDom(\''+d+'\')"><b>'+DOMINFO[d][0]+'</b>'+SHORT[d]+' <i style="color:'+(dv>=0?'#2f6b4e':'#b0603f')+'">'+(dv>=0?'+':'')+Math.round(dv)+'</i></span>';};
  var bl=blind.length?blind.map(function(d){return '<span class="dchip" style="border-color:#b0603f55"><b>'+DOMINFO[d][0]+'</b>'+SHORT[d]+' <b style="color:#b0603f">'+Math.round(p['score_'+d]||0)+'</b></span>';}).join(''):'<span class="muted">없음 — 인구 1만+ 인데 전국 하위 20%인 도메인 없음</span>';
  var facCells=DKEYS.map(function(d){var tot=(DOMFAC[d]||[]).reduce(function(a,fc){var c=p[fc[0]+'_c'];return a+(c||0);},0);var m0=(DOMFAC[d]||[])[0],mn=m0?p[m0[0]+'_n']:null;return '<div class="valcell faccell" onclick="showDom(\''+d+'\')"><div class="valnm">'+DOMINFO[d][0]+' '+SHORT[d]+'</div><div class="valv"><b>'+tot+'</b>개'+(mn!=null&&m0&&m0[2]&&tot>0?' <span class="muted" style="font-weight:400">최근접 '+Math.round(mn)+'m</span>':'')+'</div></div>';}).join('');
  return '<div class="flex" style="justify-content:space-between;align-items:flex-start;gap:12px"><div style="min-width:0"><h3 style="margin:0 0 4px">'+(p.full_nm||p.adm_nm)+'</h3>'
    +'<div class="muted">전국 취약순위 <b style="color:var(--terra)">'+rank+'</b>/'+total.toLocaleString()+(coh!=null?' · 동일 유형('+(p.cohort||'')+') 중 <b style="color:var(--ocean)">상위 '+coh+'%</b>':'')+' · 인구 '+(p.pop_total||0).toLocaleString()+'명 · 등급 <span style="color:'+GC[gr]+';font-weight:600">'+gr+'</span></div></div>'
    +'<div style="flex-shrink:0;display:flex;flex-wrap:wrap;gap:4px 16px;align-items:baseline;margin-top:4px">'
    +'<a href="javascript:void 0" onclick="printDongReport();return false" style="font-size:13px;color:var(--ocean);white-space:nowrap;font-weight:500">진단 리포트(PDF) →</a>'
    +'<a href="javascript:void 0" onclick="goDetail(\''+p.adm_nm+'\');return false" style="font-size:13px;color:var(--mid);white-space:nowrap">지도에서 자세히 →</a></div></div>'
    +'<div class="dkpi"><div class="kpi"><b style="color:'+color(nv)+'">'+nv.toFixed(1)+'</b><span>종합 지수 · 전국 백분위</span></div>'
    +'<div class="kpi"><b style="color:var(--terra)">'+blind.length+'</b><span>사각지대 · 하위20% 도메인</span></div></div>'
    +'<div class="grid2" style="margin-top:16px;gap:16px"><div><div class="fld" style="color:#b0603f;font-size:11.5px">취약 도메인 <span class="muted" style="font-weight:400">전국 평균 대비</span></div><div style="margin-top:8px">'+weak.map(function(w){return chip(w[0],w[1],true);}).join('')+'</div></div>'
    +'<div><div class="fld" style="color:#2f6b4e;font-size:11.5px">상대 강점 <span class="muted" style="font-weight:400">전국 평균 대비</span></div><div style="margin-top:8px">'+strong.map(function(w){return chip(w[0],w[1],false);}).join('')+'</div></div></div>'
    +'<div style="margin-top:16px"><div class="fld" style="font-size:11.5px">사각지대 도메인 <span class="muted" style="font-weight:400">인구 1만+ 인데 전국 하위 20%</span></div><div style="margin-top:8px">'+bl+'</div></div>'
    +'<div style="margin-top:16px"><div class="fld" style="font-size:11.5px">시설 현황 <span class="muted" style="font-weight:400">도메인별 개수 · 최근접 · 클릭 → 지도</span></div><div class="valgrid" style="margin-top:8px">'+facCells+'</div></div>';
}
function printDongReport(){
  if(!_diagDong){alert('먼저 표에서 동을 선택하세요.');return;}
  var p=_diagDong.p,nat=_diagDong.nat,rank=_diagDong.rank,total=_diagDong.total;
  var nf=function(n){return (n||0).toLocaleString();};
  var date='';try{date=new Date().toLocaleDateString('ko-KR');}catch(e){}
  var esc=function(x){return String(x).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');};
  var nv=nliW(p)||0,gr=gradeOf(p),coh=p.nli_coh!=null?Math.max(1,Math.round(100-p.nli_coh)):null;
  var rankDom=DKEYS.map(function(d){return [d,(p['score_'+d]||0)-nat[d]];}).sort(function(a,b){return a[1]-b[1];});
  var dev={};rankDom.forEach(function(x){dev[x[0]]=x[1];});
  var maxAbs=Math.max.apply(null,[1].concat(rankDom.map(function(x){return Math.abs(x[1]);})));
  var prof=DKEYS.map(function(d){var v=dev[d]||0,w=(Math.abs(v)/maxAbs*50).toFixed(1);
    var seg=v<0?'<span class=pseg style="right:50%;width:'+w+'%;background:#b0603f"></span>':'<span class=pseg style="left:50%;width:'+w+'%;background:#2f6b4e"></span>';
    return '<div class=prow><span class=plabel>'+DOMINFO[d][0]+' '+SHORT[d]+'</span><span class=pbar>'+seg+'</span><span class=pval style="color:'+(v<0?'#b0603f':'#2f6b4e')+'">'+(v>=0?'+':'')+Math.round(v)+'</span></div>';}).join('');
  var weak=rankDom.slice(0,3),strong=rankDom.slice(-2).reverse();
  var wr='<tr><th>도메인</th><th>전국 읍면동 평균 대비</th></tr>'+weak.map(function(w){return '<tr><td>'+METRICS[w[0]]+'</td><td style="color:#b0603f;font-weight:600">'+(w[1]>=0?'+':'')+Math.round(w[1])+'</td></tr>';}).join('');
  var blind=DKEYS.filter(function(d){return isBlind(p,d);});
  var bl=blind.length?('<table><tr><th>도메인</th><th>점수(백분위)</th></tr>'+blind.map(function(d){return '<tr><td>'+METRICS[d]+'</td><td style="color:#b0603f;font-weight:600">'+Math.round(p['score_'+d]||0)+'</td></tr>';}).join('')+'</table><p class=hi>&rarr; 이 동은 인구 1만+ 인데 위 도메인이 전국 하위 20% — 우선 보강 대상입니다.</p>'):'<p>인구 1만+ 사각지대 도메인 없음(또는 인구 1만 미만).</p>';
  var facRows=DKEYS.map(function(d){var items=(DOMFAC[d]||[]).map(function(fc){var c=p[fc[0]+'_c'];if(c==null)return null;var n=p[fc[0]+'_n'];return fc[1]+' <b>'+c+'</b>개'+(fc[2]&&n!=null&&c>0?' ('+Math.round(n)+'m)':'');}).filter(Boolean).join(' · ');return '<tr><td style="white-space:nowrap">'+DOMINFO[d][0]+' '+METRICS[d]+'</td><td>'+(items||'—')+'</td></tr>';}).join('');
  var st=strong.map(function(w){return '<li>'+METRICS[w[0]]+' <b style="color:#2f6b4e">+'+Math.round(w[1])+'</b></li>';}).join('');
  var one=weak[0][1]<0?('<b>1순위 보강 대상: '+METRICS[weak[0][0]]+'</b> — 전국 읍면동 평균보다 <b>'+Math.abs(Math.round(weak[0][1]))+'p</b> 낮습니다.'):'모든 도메인이 전국 읍면동 평균 이상입니다.';
  var html='<!doctype html><html lang=ko><head><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>'+esc(p.full_nm||p.adm_nm)+' 생활여건 진단 리포트</title>'
   +RPT_CSS
   +'<button onclick="print()">인쇄 / PDF 저장</button>'
   +'<div class=hd><div class=brand>동네살기지수 <b>NLI</b></div><div class=date>생성일 '+date+'</div></div>'
   +'<h1>'+esc(p.full_nm||p.adm_nm)+' 생활여건 진단 리포트</h1>'
   +'<p class=mut>읍면동 단위 · 전국 3,559개 읍면동 9개 도메인 32개 지표 상대평가(백분위) 기준</p>'
   +'<div class=stats><div class=stat><b>'+nv.toFixed(1)+'</b><span>종합 지수(백분위)</span></div><div class=stat><b>'+rank+'/'+total.toLocaleString()+'</b><span>전국 취약순위'+(coh!=null?' · 동일유형 상위 '+coh+'%':'')+'</span></div><div class=stat><b>'+gr+'</b><span>등급</span></div><div class=stat><b>'+nf(p.pop_total)+'</b><span>인구(명)</span></div></div>'
   +'<h2>도메인 프로파일 <span class=mut style="font-weight:400">— 전국 읍면동 평균(중앙선) 대비 · 좌 취약 / 우 강점</span></h2><div class=prof>'+prof+'</div>'
   +'<h2>취약 도메인 (전국 읍면동 평균 대비)</h2><table>'+wr+'</table><p class=hi>'+one+'</p>'
   +'<h2>사각지대 도메인 <span class=mut style="font-weight:400">인구 1만+ 인데 전국 하위 20%</span></h2>'+bl
   +'<h2>시설 현황 <span class=mut style="font-weight:400">도메인별 개수 · (최근접 거리)</span></h2><table>'+facRows+'</table>'
   +'<h2>상대 강점 도메인</h2><ul class=sum>'+(st||'<li>—</li>')+'</ul>'
   +'<div class=foot>방법론 · 각 지표를 시설밀도(인구 1만명당·면적 ㎢당 혼합)와 근접성의 백분위로 결합 → 도메인 가중평균 → 종합지수. 사각지대 = 인구 1만+ 인데 해당 도메인 전국 하위 20%. <b>점수는 전국 읍면동 상대평가(백분위)로 참고용</b>이며 절대 적정성이 아닙니다. 종합지수는 인구밀도와 상관이 높아 도시성을 일부 반영하므로 순위 비교보다 <b>동일 도농유형 내 비교와 강·약 도메인 진단</b>에 활용을 권합니다. 복지·돌봄은 지오코딩 약 96% 커버. 데이터: 공공데이터포털·SGIS(2025 2Q)·심평원·소상공인·국토부 실거래가 · 데모 https://lucestdail.github.io/nli/</div>'
   +'</body></html>';
  var w=window.open('','_blank');if(w){w.document.write(html);w.document.close();}else alert('팝업이 차단되었습니다. 팝업 허용 후 다시 시도하세요.');
}
function renderDiagDong(){
  var sf=document.getElementById('diagSido');
  if(!sf.options.length){sf.innerHTML='<option value="">전국</option>'+[...new Set(SP.map(function(p){return p.sido;}))].filter(Boolean).sort().map(function(s){return '<option>'+s+'</option>';}).join('');sf.onchange=function(){diagSel=null;renderDiag();};customSelect(sf);}
  var dsr=document.getElementById('diagSearch');if(dsr&&!dsr._w){dsr._w=1;dsr.oninput=function(){diagSel=null;renderDiag();};}
  var nat={};DKEYS.forEach(function(d){var vs=SP.filter(function(p){return (p.pop_total||0)>0&&p['score_'+d]!=null;}).map(function(p){return p['score_'+d];});nat[d]=vs.reduce(function(a,b){return a+b;},0)/(vs.length||1);});
  var all=SP.filter(function(p){return (p.pop_total||0)>0;});
  var natRank=all.slice().sort(function(a,b){return (nliW(a)||0)-(nliW(b)||0);}),rankOf=new Map();natRank.forEach(function(p,i){rankOf.set(p.adm_nm,i+1);});
  var fsido=sf.value;var list=all.filter(function(p){return !fsido||p.sido===fsido;});
  var dq=((document.getElementById('diagSearch')||{}).value||'').trim();if(dq)list=list.filter(function(p){return (p.full_nm||'').includes(dq)||(p.adm_nm||'').includes(dq);});
  var bc=function(p){return DKEYS.reduce(function(n,d){return n+(isBlind(p,d)?1:0);},0);};
  var S={nli:function(a,b){return (nliW(a)||0)-(nliW(b)||0);},nli_desc:function(a,b){return (nliW(b)||0)-(nliW(a)||0);},blind:function(a,b){return bc(b)-bc(a)||(nliW(a)||0)-(nliW(b)||0);},coh:function(a,b){return (a.nli_coh==null?101:a.nli_coh)-(b.nli_coh==null?101:b.nli_coh);},pop:function(a,b){return (b.pop_total||0)-(a.pop_total||0);}};
  list.sort(S[diagSort]||S.nli);
  document.getElementById('diagCount').textContent=list.length.toLocaleString()+'개 동';
  var dsi2=document.getElementById('diagSelInfo');if(dsi2)dsi2.innerHTML='';
  if(!diagSel||!all.find(function(p){return p.adm_nm===diagSel;}))diagSel=list[0]?list[0].adm_nm:null;
  var sel=all.find(function(p){return p.adm_nm===diagSel;});
  _diagDong=sel?{p:sel,nat:nat,rank:rankOf.get(sel.adm_nm),total:all.length}:null;
  document.getElementById('diagCard').innerHTML=sel?diagDongCardHTML(sel,nat,rankOf.get(sel.adm_nm),all.length):'';
  var CAP=300,shown=list.slice(0,CAP);
  var h='<tr><th>취약<br>순위</th><th>동</th><th>등급</th><th>종합</th><th style="text-align:left">최약 도메인</th><th class="mhide">동일<br>유형%</th><th class="mhide">사각</th></tr>';
  shown.forEach(function(p){var nv=nliW(p)||0,gr=gradeOf(p),wd=DKEYS.map(function(d){return [d,(p['score_'+d]||0)-nat[d]];}).sort(function(a,b){return a[1]-b[1];})[0],nb=bc(p),coh=p.nli_coh!=null?Math.max(1,Math.round(100-p.nli_coh)):null,sd=(p.full_nm||'').split(' ')[1]||'';
    h+='<tr onclick="pickDiagDong(\''+p.adm_nm+'\')" style="cursor:pointer'+(p.adm_nm===diagSel?';background:#e4f0e8;box-shadow:inset 3px 0 0 var(--ocean)':'')+'">'
      +'<td style="text-align:center;color:var(--mid)">'+rankOf.get(p.adm_nm)+'</td>'
      +'<td style="text-align:left"><b>'+p.adm_nm+'</b> <span class="muted" style="font-size:11px">'+sd+'</span></td>'
      +'<td style="text-align:center"><span style="color:'+GC[gr]+';font-weight:600">'+gr+'</span></td>'
      +'<td style="text-align:center"><b style="color:'+color(nv)+'">'+Math.round(nv)+'</b></td>'
      +'<td style="text-align:left"><span style="color:#b0603f">'+DOMINFO[wd[0]][0]+' '+SHORT[wd[0]]+'</span> <span class="muted">'+(wd[1]>=0?'+':'')+Math.round(wd[1])+'</span></td>'
      +'<td class="mhide" style="text-align:center;color:var(--ocean)">'+(coh!=null?'상위 '+coh+'%':'—')+'</td>'
      +'<td class="mhide" style="text-align:center;color:var(--terra);font-weight:600">'+(nb||'')+'</td></tr>';});
  document.getElementById('diagTable').innerHTML=h+(list.length>CAP?'<tr><td colspan="7" class="muted" style="text-align:center;padding:8px">상위 '+CAP+'개 표시 · 검색으로 좁히세요 (전체 '+list.length.toLocaleString()+')</td></tr>':'');
}
function renderDiagSgg(){
  const dd=diagData(),rows=dd.rows;
  const sf=document.getElementById('diagSido');
  if(!sf.options.length){sf.innerHTML='<option value="">전국</option>'+[...new Set(rows.map(r=>r.sido))].sort().map(s=>`<option>${s}</option>`).join('');sf.onchange=()=>{diagSel=null;renderDiag();};customSelect(sf);}
  const dsr=document.getElementById('diagSearch');if(dsr&&!dsr._w){dsr._w=1;dsr.oninput=()=>{diagSel=null;renderDiag();};}
  const natRank=[...rows].sort((a,b)=>a.nli-b.nli),rankOf=new Map();natRank.forEach((r,i)=>rankOf.set(r.key,i+1));
  const fsido=sf.value;let list=rows.filter(r=>!fsido||r.sido===fsido);
  const dq=((document.getElementById('diagSearch')||{}).value||'').trim();if(dq)list=list.filter(r=>(r.sgg+' '+r.sido).includes(dq)||r.dongs.some(p=>(p.adm_nm||'').includes(dq)));
  const SORTERS={nli:(a,b)=>a.nli-b.nli,nli_desc:(a,b)=>b.nli-a.nli,blind:(a,b)=>b.blindN-a.blindN||a.nli-b.nli,blind_asc:(a,b)=>a.blindN-b.blindN||b.nli-a.nli,pop:(a,b)=>b.pop-a.pop,dongs:(a,b)=>b.dongs.length-a.dongs.length};
  list.sort(SORTERS[diagSort]||SORTERS.nli);
  document.getElementById('diagCount').textContent=list.length+'개 지자체';
  const dsi2=document.getElementById('diagSelInfo');if(dsi2)dsi2.innerHTML=diagCmp.length?(' · <b style="color:var(--ocean)">'+diagCmp.length+'곳 선택</b> <span style="cursor:pointer;color:var(--terra)" onclick="diagCmp=[];renderDiag()">비우기</span>'):'';
  if(!diagSel||!rows.find(r=>r.key===diagSel))diagSel=list[0]?list[0].key:null;
  const sel=rows.find(r=>r.key===diagSel);
  diagCur=sel?{g:sel,rank:rankOf.get(sel.key),total:rows.length}:null;
  document.getElementById('diagCard').innerHTML=sel?diagCardHTML(sel,rankOf,rows.length):'';
  let h='<tr><th>비교</th><th>취약<br>순위</th><th>지자체</th><th>평균<br>지수</th><th>최약 도메인</th><th class="mhide">사각<br>지대</th><th class="mhide">동</th></tr>';
  list.forEach(r=>{const w=r.rankDom[0],inc=diagCmp.includes(r.key);
    h+=`<tr onclick="pickDiag('${r.key}')" style="cursor:pointer${r.key===diagSel?';background:#e4f0e8;box-shadow:inset 3px 0 0 var(--ocean)':''}">
      <td style="text-align:center"><span onclick="event.stopPropagation();toggleDiagCmp('${r.key}')" title="비교 담기" role="button" tabindex="0" aria-label="비교 담기" style="cursor:pointer;font-weight:600;font-size:15px;color:${inc?'#2f6b4e':'#c9beac'}">${inc?'<svg class="i" viewBox="0 0 24 24" width="1em" height="1em" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 6 9 17l-5-5"/></svg>':'<svg class="i" viewBox="0 0 24 24" width="1em" height="1em" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14M12 5v14"/></svg>'}</span></td>
      <td style="text-align:center;color:var(--mid)">${rankOf.get(r.key)}</td>
      <td style="text-align:left"><b>${r.sgg}</b> <span class="muted">${r.sido.replace('특별자치도','').replace('특별자치시','').replace('광역시','').replace('특별시','').replace('자치도','')}</span></td>
      <td style="text-align:center"><b style="color:${color(r.nli)}">${r.nli.toFixed(1)}</b></td>
      <td style="text-align:left"><span style="color:#b0603f">${DOMINFO[w[0]][0]} ${SHORT[w[0]]}</span> <span class="muted">${w[1]>=0?'+':''}${Math.round(w[1])}</span></td>
      <td class="mhide" style="text-align:center;color:var(--terra);font-weight:600">${r.blindN||''}</td>
      <td class="mhide" style="text-align:center;color:var(--mid)">${r.dongs.length}</td></tr>`;});
  document.getElementById('diagTable').innerHTML=h;
}
function pickDiag(k){diagSel=k;if(!diagCmp.includes(k))diagCmp.push(k);renderDiag();if(IS_TOUCH)showDiagCardModal();}
function closeDiagStat(){document.getElementById('diagStatModal').style.display='none';}
function openDongModal(adm){const f=F.find(x=>x.properties.adm_nm===adm);if(!f)return;const p=f.properties;
  let body=detailHTML(p).replace(/<span class="close"[\s\S]*?<\/span>/,'');
  const _sgg=(p.full_nm||'').split(' ')[1]||'';
  body+=(_sgg?'<div style="margin-top:14px;padding-top:12px;border-top:1px solid var(--line)"><a onclick="dongToDiag(\''+adm+'\')" style="color:var(--ocean);cursor:pointer;font-weight:600;font-size:13px">이 동네가 속한 <b>'+_sgg+'</b> 생활여건 진단 보기 →</a></div>':'')+'<div class="flex" style="margin-top:12px"><button class="btn on" style="width:100%;padding:11px" onclick="closeDongModal();goDetail(\''+adm+'\')">지도에서 보기 →</button></div>';
  document.getElementById('dongModalBody').innerHTML=body;
  document.getElementById('dongModal').style.display='flex';
  growBars();fillTransit(p);}
function closeDongModal(){document.getElementById('dongModal').style.display='none';}
function openMethod(){document.getElementById('methodModal').style.display='flex';}
function closeMethod(){document.getElementById('methodModal').style.display='none';}
function openSrc(){document.getElementById('srcModal').style.display='flex';}
function closeSrc(){document.getElementById('srcModal').style.display='none';}
/* Esc로 열린 모달 닫기(a11y) */
document.addEventListener('keydown',function(e){if(e.key!=='Escape')return;var M=[['routeModal',closeRoute],['diagStatModal',closeDiagStat],['dongModal',closeDongModal],['methodModal',closeMethod],['srcModal',closeSrc]];for(var i=0;i<M.length;i++){var el=document.getElementById(M[i][0]);if(el&&getComputedStyle(el).display!=='none'){M[i][1]();break;}}});
let _dstat=null;
function corrCol(r){if(r==null||isNaN(r))return '#f0ede7';const a=Math.min(1,Math.abs(r)),c=r>=0?[47,107,78]:[176,96,63];return 'rgba('+c[0]+','+c[1]+','+c[2]+','+(0.1+0.78*a).toFixed(2)+')';}
function openDiagStat(){
  const dd=diagData(),rows=dd.rows,nf=n=>(n||0).toLocaleString(),SD=s=>s.replace('특별자치도','').replace('특별자치시','').replace('광역시','').replace('특별시','').replace('자치도','');
  const dcol=k=>k<4?CMPCOL[k]:'hsl('+((k*67)%360)+',55%,45%)';
  let keys=diagCmp.length?diagCmp.slice():(diagSel?[diagSel]:[]);
  const gs=keys.map(k=>rows.find(r=>r.key===k)).filter(Boolean);
  if(!gs.length){alert('표에서 지자체를 클릭해 담으세요.');return;}
  const dongs=[];gs.forEach((g,k)=>g.dongs.forEach(p=>dongs.push({p:p,k:k})));
  _dstat={gs:gs,dongs:dongs,dcol:dcol};
  const natRank=[...rows].sort((a,b)=>a.nli-b.nli),rankOf=new Map();natRank.forEach((r,i)=>rankOf.set(r.key,i+1));
  const single=gs.length===1;
  // 레이더(선only, 꼭짓점 툴팁)
  const N=DOMS.length,cx=150,cy=148,R=104,ang=i=>(-90+i*360/N)*Math.PI/180,pt=(i,r)=>[cx+r*Math.cos(ang(i)),cy+r*Math.sin(ang(i))];
  let rg='';[0.25,0.5,0.75,1].forEach(t=>{rg+='<polygon points="'+DOMS.map((_,i)=>pt(i,R*t).map(v=>v.toFixed(1)).join(',')).join(' ')+'" fill="none" stroke="#e7e1d5" stroke-width="1"/>';});
  DOMS.forEach((d,i)=>{const a=pt(i,R);rg+='<line x1="'+cx+'" y1="'+cy+'" x2="'+a[0].toFixed(1)+'" y2="'+a[1].toFixed(1)+'" stroke="#eee"/>';const l=pt(i,R+14);rg+='<text x="'+l[0].toFixed(1)+'" y="'+l[1].toFixed(1)+'" font-size="12" text-anchor="middle" dominant-baseline="middle" fill="#4e5c66">'+SHORT[d]+'</text>';});
  gs.forEach((g,k)=>{const col=dcol(k),ptsA=DOMS.map((d,i)=>pt(i,R*((g.dom[d]||0)/100)));rg+='<polygon points="'+ptsA.map(a=>a.map(x=>x.toFixed(1)).join(',')).join(' ')+'" fill="'+(single?col+'22':'none')+'" stroke="'+col+'" stroke-width="2.2" stroke-linejoin="round"/>';ptsA.forEach((a,i)=>{rg+='<circle cx="'+a[0].toFixed(1)+'" cy="'+a[1].toFixed(1)+'" r="3" fill="'+col+'"><title>'+g.sgg+' · '+SHORT[DOMS[i]]+' '+Math.round(g.dom[DOMS[i]])+'점</title></circle>';});});
  const radar='<svg viewBox="0 0 300 296" style="width:100%;max-width:320px">'+rg+'</svg>';
  const legend='<div style="display:flex;flex-direction:column;gap:5px;margin-top:8px;align-items:flex-start">'+gs.map((g,k)=>'<span style="font-size:12.5px;display:inline-flex;align-items:center;gap:6px"><i style="width:11px;height:11px;border-radius:3px;background:'+dcol(k)+';display:inline-block;flex-shrink:0"></i><b>'+g.sgg+'</b> <span class="muted">'+SD(g.sido)+'</span> <span style="color:'+color(g.nli)+';font-weight:600">'+g.nli.toFixed(1)+'</span></span>').join('')+'</div>';
  // 바
  const bar=(g,k,val,w,col,tip)=>'<div style="display:flex;align-items:center;gap:8px;margin:5px 0;font-size:12.5px" title="'+tip+'"><span style="width:66px;text-align:right;white-space:nowrap;overflow:hidden;text-overflow:ellipsis"><i style="width:8px;height:8px;border-radius:2px;background:'+dcol(k)+';display:inline-block;margin-right:3px"></i>'+g.sgg+'</span><div style="flex:1;background:var(--line2);border-radius:5px;height:15px"><div style="height:100%;border-radius:5px;background:'+col+';width:'+w+'%"></div></div><b style="width:34px;color:'+col+'">'+val+'</b></div>';
  const nliBars=gs.map((g,k)=>bar(g,k,g.nli.toFixed(1),g.nli,color(g.nli),g.sgg+' 평균 종합지수 '+g.nli.toFixed(1))).join('');
  const maxBl=Math.max(1,Math.max.apply(null,gs.map(g=>g.blindN)));
  const blBars=gs.map((g,k)=>bar(g,k,g.blindN,g.blindN/maxBl*100,'#b0603f',g.sgg+' 사각지대 '+g.blindN+'건')).join('');
  // 지자체 × 도메인 히트맵(셀 툴팁)
  let hm='<table class="heat" style="font-size:11px"><tr><th></th>'+DKEYS.map(d=>'<th title="'+VARS[d]+'">'+DOMINFO[d][0]+'</th>').join('')+'<th>종합</th></tr>';
  gs.forEach(g=>{hm+='<tr><td style="text-align:left;font-weight:600;white-space:nowrap;background:#f2efe9">'+g.sgg+'</td>'+DKEYS.map(d=>{const v=g.dom[d];return '<td style="background:'+color(v)+';color:'+(v>=50?'#fff':'#1a2530')+'" title="'+g.sgg+' · '+VARS[d]+' '+Math.round(v)+'점">'+Math.round(v)+'</td>';}).join('')+'<td style="background:'+color(g.nli)+';color:'+(g.nli>=50?'#fff':'#1a2530')+';font-weight:600">'+g.nli.toFixed(0)+'</td></tr>';});
  hm+='</table>';
  // 도메인 간 상관 히트맵(선택 동 기준)
  const dv9=DKEYS.map(d=>dongs.map(o=>o.p['score_'+d]));
  let dc='<table class="heat" style="font-size:10.5px"><tr><th></th>'+DKEYS.map(d=>'<th title="'+VARS[d]+'">'+DOMINFO[d][0]+'</th>').join('')+'</tr>';
  DKEYS.forEach((d,i)=>{dc+='<tr><td style="text-align:left;font-weight:600;white-space:nowrap;background:#f2efe9">'+DOMINFO[d][0]+' '+SHORT[d]+'</td>'+DKEYS.map((d2,j)=>{if(i===j)return '<td style="background:#f0ede7;color:#c9beac">·</td>';const r=pearson(dv9[i],dv9[j]);return '<td style="background:'+corrCol(r)+';color:'+(Math.abs(r)>=.5?'#fff':'#1a2530')+'" title="'+SHORT[d]+'↔'+SHORT[d2]+' r='+r.toFixed(2)+'">'+r.toFixed(2)+'</td>';}).join('')+'</tr>';});
  dc+='</table>';
  // 지역특성 × 도메인 상관
  const regV=REG.map(rr=>dongs.map(o=>sval(o.p,rr[0]))),dvA=[...DKEYS.map(d=>dongs.map(o=>o.p['score_'+d])),dongs.map(o=>nliW(o.p))],dkA=[...DKEYS,'NLI'];
  let rh='<table class="heat" style="font-size:10.5px"><tr><th></th>'+dkA.map(d=>'<th title="'+VARS[d]+'">'+(d==='NLI'?'종합':DOMINFO[d][0])+'</th>').join('')+'</tr>';
  REG.forEach((rr,ri)=>{rh+='<tr><td style="text-align:left;font-weight:600;white-space:nowrap;background:#f2efe9">'+rr[1]+'</td>'+dvA.map((dv,di)=>{const r=pearson(regV[ri],dv);return '<td style="background:'+corrCol(r)+';color:'+(Math.abs(r)>=.5?'#fff':'#1a2530')+'" title="'+rr[1]+'↔'+VARS[dkA[di]]+' r='+(isNaN(r)?'-':r.toFixed(2))+'">'+(isNaN(r)?'–':r.toFixed(2))+'</td>';}).join('')+'</tr>';});
  rh+='</table>';
  // 편차 표
  const bestHi=d=>Math.max.apply(null,gs.map(g=>(g.rankDom.find(x=>x[0]===d)||[0,-99])[1]));
  let t='<div style="overflow:auto"><table style="font-size:12.5px;width:100%"><tr><th style="text-align:left"></th>'+gs.map((g,k)=>'<th style="color:'+dcol(k)+'">'+g.sgg+'</th>').join('')+'</tr>';
  t+='<tr><td style="text-align:left"><b>평균 종합지수</b></td>'+gs.map(g=>'<td class="n"><b style="color:'+color(g.nli)+'">'+g.nli.toFixed(1)+'</b></td>').join('')+'</tr>';
  t+='<tr><td style="text-align:left">전국 취약순위</td>'+gs.map(g=>'<td class="n">'+rankOf.get(g.key)+'/'+rows.length+'</td>').join('')+'</tr>';
  t+='<tr><td style="text-align:left">사각지대 / 관할동 / 인구</td>'+gs.map(g=>'<td class="n">'+g.blindN+' / '+g.dongs.length+' / '+nf(g.pop)+'</td>').join('')+'</tr>';
  DKEYS.forEach(function(d){const hi=Math.round(bestHi(d));t+='<tr><td style="text-align:left">'+DOMINFO[d][0]+' '+SHORT[d]+'</td>'+gs.map(function(g){const dv=Math.round((g.rankDom.find(x=>x[0]===d)||[0,0])[1]);return '<td class="n" style="color:'+(dv<0?'#b0603f':'#2f6b4e')+';'+(dv===hi?'background:#e4f0e8;font-weight:600':'')+'">'+(dv>=0?'+':'')+dv+'</td>';}).join('')+'</tr>';});
  t+='</table></div>';
  // 관할 동 전체(늘어나는 대상 → 세로 스크롤 · 종합지수 낮은순 · 사각지대 강조)
  const blindSet=new Set();gs.forEach(g=>g.blind.forEach(b=>blindSet.add(b.p.adm_nm)));
  const allD=dongs.slice().sort((a,b)=>(nliW(a.p)||0)-(nliW(b.p)||0));
  const totalBl=gs.reduce((a,g)=>a+g.blindN,0);
  let dt='<div class="scrollv"><table style="font-size:12px"><thead><tr><th style="text-align:left">동</th>'+(single?'':'<th style="text-align:left">지자체</th>')+'<th>인구</th><th>종합</th><th>등급</th><th style="text-align:left">최약 도메인</th></tr></thead><tbody>';
  allD.forEach(function(o){var p=o.p,nv=nliW(p)||0,gr=gradeOf(p),bd=blindSet.has(p.adm_nm);var wd=DKEYS.map(function(d){return [d,p['score_'+d]];}).filter(function(x){return x[1]!=null;}).sort(function(a,b){return a[1]-b[1];})[0]||['D1',0];dt+='<tr onclick="goDetail(\''+p.adm_nm+'\')" style="cursor:pointer'+(bd?';background:#fbf1ec':'')+'"><td style="text-align:left"><i style="width:8px;height:8px;border-radius:2px;background:'+dcol(o.k)+';display:inline-block;margin-right:5px"></i>'+p.adm_nm+(bd?' <span style="color:#b0603f;font-size:10px;font-weight:600">●사각</span>':'')+'</td>'+(single?'':'<td style="text-align:left" class="muted">'+gs[o.k].sgg+'</td>')+'<td class="n">'+nf(p.pop_total)+'</td><td class="n"><b style="color:'+color(nv)+'">'+Math.round(nv)+'</b></td><td class="n"><span style="color:'+GC[gr]+';font-weight:600">'+gr+'</span></td><td style="text-align:left">'+DOMINFO[wd[0]][0]+SHORT[wd[0]]+' <b style="color:#b0603f">'+Math.round(wd[1])+'</b></td></tr>';});
  dt+='</tbody></table></div>';
  // 산점도 축 옵션
  const xo=['dens','price','eld','yth','apt','old','pop'],yo=['NLI'].concat(DKEYS);
  const sel=(id,opts,def)=>'<select id="'+id+'" onchange="renderDStatScatter()" style="font-size:12px;padding:4px 8px">'+opts.map(k=>'<option value="'+k+'"'+(k===def?' selected':'')+'>'+VARS[k]+'</option>').join('')+'</select>';
  document.getElementById('diagStatBody').innerHTML=
    '<div class="flex" style="justify-content:space-between;align-items:baseline;gap:10px;flex-wrap:wrap"><h2 style="margin:0">'+(single?gs[0].sido+' '+gs[0].sgg:gs.length+'개 지자체 비교 분석')+'</h2><div class="muted">관할 동 '+dongs.length+'개 · 표 편차=전국 지자체 평균 대비 · 셀·점에 커서=상세 · 하단 관할 동 표에서 동 클릭=지도</div></div>'
    +'<div class="statgrid">'
    +'<div class="sc"><h4>도메인 프로파일 <span>레이더 · 평균 점수(백분위)</span></h4><div class="scb"><div style="text-align:center">'+radar+'</div>'+legend+'</div></div>'
    +'<div class="sc"><h4>종합지수 · 사각지대</h4><div class="scb"><div class="fld" style="font-size:11px">평균 종합지수</div>'+nliBars+'<div class="fld" style="font-size:11px;margin-top:12px">사각지대(동×도메인)</div>'+blBars+'</div></div>'
    +'<div class="sc"><h4>함께 갖춰지는 도메인 <span>관할 동 기준 · 두 도메인이 같이 좋은 정도(초록=동반)</span></h4><div class="scb">'+dc+'</div></div>'
    +'<div class="sc"><h4>지역 특성 ↔ 생활여건 <span>인구밀도·고령 등이 도메인과 연관되는 정도(초록=정비례)</span></h4><div class="scb">'+rh+'</div></div>'
    +'<div class="sc"><h4>지자체 × 도메인 점수 <span>평균 점수 · 초록 높음</span></h4><div class="scb">'+hm+'</div></div>'
    +'<div class="sc wide"><h4>관할 동 산점도 <span>축 선택 · 점=동(커서 올리면 정보) · 색=지자체</span></h4><div class="flex" style="gap:8px;margin-bottom:8px;font-size:12px;flex-shrink:0">X '+sel('dsX',xo,'dens')+' Y '+sel('dsY',yo,'NLI')+' <span id="dsReg" class="muted"></span></div><div class="scb"><div id="dsScatterBox"></div></div></div>'
    +'</div>'
    +'<div class="statgrid">'
    +'<div class="sc"><h4>도메인 편차 표 <span>선택 지자체 · 전국 지자체 평균 대비 · 행별 최고 초록</span></h4><div class="scb">'+t+'</div></div>'
    +'<div class="sc wide"><h4>관할 동 전체 <span>'+dongs.length+'개 · 종합지수 낮은 순 · <b style="color:#b0603f">●사각</b> 사각지대('+totalBl+'건) · 스크롤 · 클릭→지도</span></h4><div class="scb">'+dt+'</div></div>'
    +'</div>';
  document.getElementById('diagStatModal').style.display='flex';
  renderDStatScatter();
}
function renderDStatScatter(){
  if(!_dstat)return;const box=document.getElementById('dsScatterBox');if(!box)return;
  const xk=document.getElementById('dsX').value,yk=document.getElementById('dsY').value;
  const pts=_dstat.dongs.map(o=>({x:sval(o.p,xk),y:sval(o.p,yk),k:o.k,adm:o.p.adm_nm,nm:o.p.full_nm||o.p.adm_nm})).filter(a=>a.x!=null&&a.y!=null&&!isNaN(a.x)&&!isNaN(a.y));
  if(pts.length<3){box.innerHTML='<div class="muted" style="font-size:12px">표시할 동 데이터가 부족합니다.</div>';document.getElementById('dsReg').textContent='';return;}
  const xs=pts.map(a=>a.x),ys=pts.map(a=>a.y),r=ols(xs,ys),xmin=Math.min.apply(null,xs),xmax=Math.max.apply(null,xs),ymin=Math.min.apply(null,ys),ymax=Math.max.apply(null,ys);
  const W=880,H=320,pd=44,sx=v=>pd+(v-xmin)/((xmax-xmin)||1)*(W-2*pd),sy=v=>H-pd-(v-ymin)/((ymax-ymin)||1)*(H-2*pd);
  let g='<svg viewBox="0 0 '+W+' '+H+'" preserveAspectRatio="xMidYMid meet" style="width:100%;height:auto;max-height:320px;display:block"><line x1="'+pd+'" y1="'+(H-pd)+'" x2="'+(W-pd)+'" y2="'+(H-pd)+'" stroke="#ddd"/><line x1="'+pd+'" y1="'+pd+'" x2="'+pd+'" y2="'+(H-pd)+'" stroke="#ddd"/>';
  window._dsScatter={pts:pts,xl:VARS[xk],yl:VARS[yk]};
  g+=pts.map(function(a,i){return '<circle cx="'+sx(a.x).toFixed(1)+'" cy="'+sy(a.y).toFixed(1)+'" r="3.8" fill="'+_dstat.dcol(a.k)+'" opacity=".72" onmouseenter="dsTip(event,'+i+')" onmousemove="dsTipAt(event)" onmouseleave="dsTipOff()" onclick="dsTip(event,'+i+')"></circle>';}).join('');
  if(!isNaN(r.slope))g+='<line x1="'+sx(xmin).toFixed(1)+'" y1="'+sy(r.intercept+r.slope*xmin).toFixed(1)+'" x2="'+sx(xmax).toFixed(1)+'" y2="'+sy(r.intercept+r.slope*xmax).toFixed(1)+'" stroke="#c0392b" stroke-width="2"/>';
  g+='<text x="'+(W/2)+'" y="'+(H-8)+'" font-size="12" text-anchor="middle" fill="#5b6b77">'+VARS[xk]+' →</text><text x="14" y="'+(H/2)+'" font-size="12" fill="#5b6b77" text-anchor="middle" transform="rotate(-90 14 '+(H/2)+')">↑ '+VARS[yk]+'</text></svg>';
  box.innerHTML=g+'<div id="dsTip" class="dstip" style="display:none"></div>';
  const R=r.r||0;document.getElementById('dsReg').innerHTML='· <b>R² '+r.r2.toFixed(2)+'</b> · r '+R.toFixed(2)+' · n='+r.n;
}
function dsTip(e,i){var t=document.getElementById('dsTip'),S=window._dsScatter;if(!t||!S)return;var a=S.pts[i];t.innerHTML='<b>'+a.nm+'</b><br>'+S.xl+' <b>'+(+a.x).toFixed(1)+'</b> · '+S.yl+' <b>'+(+a.y).toFixed(1)+'</b>';t.style.display='block';dsTipAt(e);}
function dsTipAt(e){var t=document.getElementById('dsTip');if(!t||t.style.display==='none')return;var box=document.getElementById('dsScatterBox');if(!box)return;var b=box.getBoundingClientRect();var x=e.clientX-b.left,y=e.clientY-b.top;if(x>b.width-150)x-=155;else x+=14;t.style.left=x+'px';t.style.top=(y+14)+'px';}
function dsTipOff(){var t=document.getElementById('dsTip');if(t)t.style.display='none';}
function toggleDiagCmp(k){const i=diagCmp.indexOf(k);if(i>=0)diagCmp.splice(i,1);else diagCmp.push(k);renderDiag();}
var RPT_CSS='<style>*{box-sizing:border-box}body{font:14px/1.7 -apple-system,\'Malgun Gothic\',sans-serif;color:#1a2530;max-width:820px;margin:0 auto;padding:28px 26px 60px;background:#fff}b,strong,h1,h2,h3,h4{font-weight:600}'
   +'.hd{display:flex;justify-content:space-between;align-items:center;border-bottom:3px solid #2f6b4e;padding-bottom:10px}'
   +'.brand{font-weight:600;color:#2f6b4e;font-size:15px;letter-spacing:-.02em}.brand b{color:#3f8fa8}.date{color:#7a7367;font-size:12px}'
   +'h1{font-size:24px;margin:16px 0 4px}h2{font-size:15px;margin:26px 0 8px;color:#2f6b4e}.mut{color:#7a7367;font-size:12.5px;margin:0}'
   +'.stats{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin:18px 0 6px}'
   +'.stat{border:1px solid #e2ddd0;border-radius:10px;padding:13px 14px;background:#faf8f4}.stat b{display:block;font-size:22px;font-weight:600;color:#132a36;line-height:1.1}.stat span{font-size:11.5px;color:#7a7367}'
   +'.prof{border:1px solid #e2ddd0;border-radius:10px;padding:14px 16px}'
   +'.prow{display:flex;align-items:center;gap:10px;margin:5px 0}.plabel{width:104px;font-size:12.5px;flex-shrink:0}'
   +'.pbar{position:relative;flex:1;height:15px;background:#f0ede7;border-radius:4px}.pbar::before{content:"";position:absolute;left:50%;top:-2px;bottom:-2px;width:1px;background:#c2b8a5}'
   +'.pseg{position:absolute;top:2px;bottom:2px;border-radius:3px}.pval{width:34px;text-align:right;font-weight:600;font-size:12.5px;flex-shrink:0}'
   +'.gchip{display:inline-block;padding:3px 10px;border-radius:5px;font-weight:600;font-size:12px;margin:0 6px 4px 0}'
   +'table{border-collapse:collapse;width:100%;margin:8px 0;font-size:13px}th,td{border:1px solid #d8d2c4;padding:7px 10px;text-align:left}th{background:#f7f5f1;font-size:12px}'
   +'tr{page-break-inside:avoid}.sum{margin:6px 0;padding-left:18px}.sum li{margin:3px 0}'
   +'.hi{background:#fbf3ee;border-left:3px solid #b0603f;padding:8px 12px;border-radius:4px;font-size:13px}'
   +'.foot{margin-top:30px;border-top:1px solid #d8d2c4;padding-top:12px;color:#7a7367;font-size:11px;line-height:1.6}'
   +'button{float:right;padding:8px 14px;cursor:pointer;border:1px solid #2f6b4e;background:#2f6b4e;color:#fff;border-radius:8px;font-size:13px}'
   +'@media print{button{display:none}body{padding:0}h2{page-break-after:avoid}}</style></head><body>';
function printDiagReport(){
  if(!diagCur){alert('먼저 표에서 지자체를 선택하세요.');return;}
  var g=diagCur.g,nf=function(n){return (n||0).toLocaleString();};
  var date='';try{date=new Date().toLocaleDateString('ko-KR');}catch(e){}
  var esc=function(x){return String(x).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');};
  var gc=g.dongs.reduce(function(m,p){var gr=gradeOf(p);m[gr]=(m[gr]||0)+1;return m;},{});
  var gbar=['S','A','B','C','D'].filter(function(x){return gc[x];}).map(function(x){return '<span class=gchip style="background:'+GC[x]+'22;color:'+GC[x]+'">'+x+'등급 '+gc[x]+'</span>';}).join('');
  var dev={};g.rankDom.forEach(function(x){dev[x[0]]=x[1];});
  var maxAbs=Math.max.apply(null,[1].concat(g.rankDom.map(function(x){return Math.abs(x[1]);})));
  var prof=DKEYS.map(function(d){var v=dev[d]||0,w=(Math.abs(v)/maxAbs*50).toFixed(1);
    var seg=v<0?'<span class=pseg style="right:50%;width:'+w+'%;background:#b0603f"></span>':'<span class=pseg style="left:50%;width:'+w+'%;background:#2f6b4e"></span>';
    return '<div class=prow><span class=plabel>'+DOMINFO[d][0]+' '+SHORT[d]+'</span><span class=pbar>'+seg+'</span><span class=pval style="color:'+(v<0?'#b0603f':'#2f6b4e')+'">'+(v>=0?'+':'')+Math.round(v)+'</span></div>';}).join('');
  var weak=g.rankDom.slice(0,3),strong=g.rankDom.slice(-2).reverse();
  var wr='<tr><th>도메인</th><th>전국 지자체 평균 대비</th></tr>'+weak.map(function(w){return '<tr><td>'+METRICS[w[0]]+'</td><td style="color:#b0603f;font-weight:600">'+(w[1]>=0?'+':'')+Math.round(w[1])+'</td></tr>';}).join('');
  var byd={};g.blind.forEach(function(b){(byd[b.d]=byd[b.d]||[]).push(b.p.adm_nm);});
  var prio=Object.keys(byd).map(function(d){return [d,byd[d]];}).sort(function(a,b){return b[1].length-a[1].length;}).map(function(e){return METRICS[e[0]]+' '+e[1].length+'곳';}).join(' · ');
  var bl=g.blindN?('<table><tr><th>동</th><th>인구</th><th>취약 도메인</th><th>점수(백분위)</th></tr>'+g.blind.map(function(b){return '<tr><td>'+esc(b.p.adm_nm)+'</td><td>'+nf(b.p.pop_total)+'명</td><td>'+METRICS[b.d]+'</td><td style="color:#b0603f;font-weight:600">'+Math.round(b.v)+'</td></tr>';}).join('')+'</table><p class=hi>&rarr; 우선 보강 대상: '+esc(prio)+'</p>'):'<p>인구 1만+ 동에서 하위 20% 도메인 없음 — 사각지대 없음.</p>';
  var st=strong.map(function(w){return '<li>'+METRICS[w[0]]+' <b style="color:#2f6b4e">+'+Math.round(w[1])+'</b></li>';}).join('');
  var one=weak[0][1]<0?('<b>1순위 보강 대상: '+METRICS[weak[0][0]]+'</b> — 전국 지자체 평균보다 <b>'+Math.abs(Math.round(weak[0][1]))+'p</b> 낮습니다. 사각지대 우선 배치·예산 편성의 근거로 활용하세요.'):'모든 도메인이 전국 지자체 평균 이상입니다.';
  var html='<!doctype html><html lang=ko><head><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>'+esc(g.sido+' '+g.sgg)+' 생활여건 진단 리포트</title>'
   +RPT_CSS
   +'<button onclick="print()">인쇄 / PDF 저장</button>'
   +'<div class=hd><div class=brand>동네살기지수 <b>NLI</b></div><div class=date>생성일 '+date+'</div></div>'
   +'<h1>'+esc(g.sido+' '+g.sgg)+' 생활여건 진단 리포트</h1>'
   +'<p class=mut>시군구 단위 취약 도메인·사각지대 진단 · 전국 읍면동 9개 도메인 32개 지표 상대평가(백분위) 기준</p>'
   +'<div class=stats><div class=stat><b>'+g.nli.toFixed(1)+'</b><span>평균 종합지수(백분위)</span></div><div class=stat><b>'+diagCur.rank+'/'+diagCur.total+'</b><span>전국 취약순위'+(g.typeRank?' · 동일유형('+g.gtype+') '+g.typeRank+'/'+g.typeTotal:'')+'</span></div><div class=stat><b>'+g.dongs.length+'개</b><span>관할 동</span></div><div class=stat><b>'+nf(g.pop)+'</b><span>인구(명)</span></div></div>'
   +'<h2>도메인 프로파일 <span class=mut style="font-weight:400">— 전국 지자체 평균(중앙선) 대비 · 좌 취약 / 우 강점</span></h2><div class=prof>'+prof+'</div>'
   +'<h2>동 등급 분포</h2><div>'+(gbar||'—')+' <span class=mut>· 총 '+g.dongs.length+'개 동</span></div>'
   +'<h2>취약 도메인 (전국 지자체 평균 대비)</h2><table>'+wr+'</table><p class=hi>'+one+'</p>'
   +'<h2>사각지대 동 <span class=mut style="font-weight:400">인구 1만+ 인데 특정 도메인 전국 하위 20% · 총 '+g.blindN+'건</span></h2>'+bl
   +'<h2>상대 강점 도메인</h2><ul class=sum>'+(st||'<li>—</li>')+'</ul>'
   +'<div class=foot>방법론 · 각 지표를 시설밀도(인구 1만명당·면적 ㎢당 혼합)와 근접성의 백분위로 결합 → 도메인 가중평균 → 종합지수. 사각지대 = 인구 1만+ 인데 해당 도메인 전국 하위 20%. <b>점수는 전국 읍면동 상대평가(백분위)로 참고용</b>이며 절대 적정성이 아닙니다. 종합지수는 인구밀도와 상관이 높아 도시성을 일부 반영하므로 순위 비교보다 <b>지역 내부의 상대 취약(사각지대) 진단</b>에 활용을 권합니다. 복지·돌봄은 지오코딩 약 96% 커버. 데이터: 공공데이터포털·SGIS(2025 2Q)·심평원·소상공인·국토부 실거래가 · 데모 https://lucestdail.github.io/nli/</div>'
   +'</body></html>';
  var w=window.open('','_blank');if(w){w.document.write(html);w.document.close();}else alert('팝업이 차단되었습니다. 팝업 허용 후 다시 시도하세요.');
}
function diagToMap(){
  if(!diagCur||!map)return;const g=diagCur.g,dom=g.rankDom[0][0];
  mMode=g.blindN?'blind':'basic';
  document.querySelectorAll('#modes button').forEach(x=>x.classList.toggle('on',x.dataset.m===mMode));
  document.querySelector('nav .tab[data-v=map]').click();
  const s=document.getElementById('metric');if(s){s.value=dom;s.dispatchEvent(new Event('change'));}
  map.invalidateSize();
  const b=L.latLngBounds([]);g.dongs.forEach(p=>{if(p._l){const lb=p._l.getBounds();if(lb&&lb.isValid())b.extend(lb);}});
  if(b.isValid())map.fitBounds(b,{padding:[30,30]});
}
recompRank();initMap();showTab('map');
attachAC(document.getElementById('gsearch'),document.getElementById('gac'),goDetail);
attachAC(document.getElementById('findSearch'),document.getElementById('findsac'),findShowDong);
attachAC(document.getElementById('cmpSearch'),document.getElementById('cmpac'),adm=>{addCmp(adm)});
document.getElementById('cmpClear').onclick=()=>{cmp=[];renderCmpPanel();};
attachAC(document.getElementById('rankBase'),document.getElementById('rankbac'),setCommuteBase);
document.querySelectorAll('#recHouseSeg button').forEach(b=>b.onclick=()=>recSetHouse(b.dataset.h,b));
attachAC(document.getElementById('recBase'),document.getElementById('recbac'),recPickBase);
document.getElementById('commuteKm').oninput=function(){commuteKm=+this.value;document.getElementById('commuteKmV').textContent=commuteKm+'km';renderRank();writeHash();};
document.getElementById('commuteClear').onclick=()=>{commuteBase=null;document.getElementById('commuteInfo').innerHTML='';document.getElementById('commuteKmWrap').style.display='none';document.getElementById('rankBase').value='';renderRank();writeHash();};
document.querySelectorAll('select').forEach(customSelect);
function initA11y(){document.querySelectorAll('.rmclose,.close,.cmpclose,a[onclick]:not([href])').forEach(function(el){el.setAttribute('role','button');if(!el.hasAttribute('tabindex'))el.tabIndex=0;var cl=el.classList;if(cl.contains('rmclose')||cl.contains('close')||cl.contains('cmpclose')){if(!el.getAttribute('aria-label'))el.setAttribute('aria-label','닫기');}});}
initA11y();
document.addEventListener('keydown',function(e){if(e.key!=='Enter'&&e.key!==' ')return;var el=document.activeElement;if(el&&el.getAttribute&&el.getAttribute('role')==='button'&&el.tagName!=='BUTTON'){e.preventDefault();el.click();}});
// 모바일 사이드바 접이식
(function(){const as=document.querySelector('#v-map aside'),bd=document.getElementById('asideBackdrop'),tg=document.getElementById('asideToggle');
  const close=()=>{as.classList.remove('open');bd.classList.remove('on')};
  tg.onclick=()=>{const o=as.classList.toggle('open');bd.classList.toggle('on',o)};bd.onclick=close;
  as.addEventListener('change',()=>{if(window.innerWidth<=820)close()});})();
applyHash();   // 딥링크로 진입 시 상태 복원(_boot 폴백으로 최초 해시 확보)
window.addEventListener('hashchange',applyHash);   // 해시 변경(딥링크 재진입) 대응
growBars();
setTimeout(()=>{if(map)map.invalidateSize();},120);
</script></body></html>'''

html = TEMPLATE.replace("__GEOJSON__", geojson).replace("__SOURCES__", sources_html)
open("nli_map.html", "w", encoding="utf-8").write(html)
# 시설포인트를 산출물 옆(리포 루트)에 복사 → index.html이 fetch('nli_points.json')로 지연로딩
shutil.copy("data/processed/nli_points.json", "nli_points.json")
print("생성 nli_map.html |", round(os.path.getsize("nli_map.html")/1e6, 1), "MB",
      "| nli_points.json", round(os.path.getsize("nli_points.json")/1e6, 1), "MB (지연로딩)")
