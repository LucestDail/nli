// 브라우저 기능 점검. 페이지를 연 뒤 개발자 도구 콘솔(또는 자동화 도구)에서 이 파일 내용을 실행하면
// 각 흐름의 결과를 { 이름: 'ok' | '오류 내용' } 으로 돌려줘요. 대중교통(daero) 호출은 실제 네트워크를 써요.
(async () => {
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  const errs = [];
  window.addEventListener('error', e => errs.push(String(e.message)));
  const R = {};
  const t = async (name, fn) => { try { const v = await fn(); R[name] = v === undefined ? 'ok' : v; } catch (e) { R[name] = 'FAIL ' + (e && e.message || e); } };
  const $ = s => document.querySelector(s);
  const must = (c, m) => { if (!c) throw new Error(m); };
  const dong = '역삼1동', dong2 = '노형동';
  const svgAsText = el => /&lt;svg|<svg/.test(el.textContent || '');

  await t('지도 그려짐', () => must(document.querySelectorAll('.leaflet-overlay-pane canvas, .leaflet-overlay-pane path').length > 0, '경계 레이어 없음'));
  await t('상세 패널', async () => { goDetail(dong); await sleep(300); const d = $('#detail'); must(d.style.display === 'block', '안 열림'); must(d.textContent.includes(dong), '동 이름 없음'); must(!svgAsText(d), 'svg가 글자로 보임'); return d.querySelectorAll('svg.i').length + '개 아이콘'; });
  await t('지표 바꾸기', async () => { const s = $('#metric'); s.value = 'D1'; s.dispatchEvent(new Event('change')); await sleep(200); must($('#mapTitle').textContent.includes('의료'), $('#mapTitle').textContent); s.value = 'NLI'; s.dispatchEvent(new Event('change')); });
  await t('모드 사각지대', async () => { document.querySelector('#modes button[data-m=blind]').click(); await sleep(200); must($('#modeDesc').textContent.length > 0, '설명 없음'); document.querySelector('#modes button[data-m=basic]').click(); });
  await t('가중치 프리셋', async () => { const k = Object.keys(PRESETS)[1]; setPreset(k); await sleep(200); return k; });
  await t('관심 토글', async () => { toggleFav(dong); await sleep(100); const on = JSON.parse(localStorage.getItem('nli_fav') || '[]'); toggleFav(dong); return '저장 ' + on.length; });
  await t('비교 담기', async () => { addCmp(dong); addCmp(dong2); await sleep(300); must($('#cmpPanel').classList.contains('on'), '패널 안 열림'); must($('#cmpRadar svg'), '레이더 없음'); must(!svgAsText($('#cmpBody')), 'svg 글자'); closeCmpPanel(); });
  await t('시설 포인트', async () => { const ok = await ensurePoints(); must(ok && POINTS, '포인트 로드 실패'); return Object.keys(POINTS).length + '종'; });
  await t('내 동네 찾기 탭', async () => { document.querySelector('.tab[data-v=find]').click(); await sleep(300); must(document.querySelectorAll('#valueRank .valcell').length > 0, '가성비 없음'); must(document.querySelectorAll('#findRankTop .valcell').length > 0, '순위 없음'); });
  await t('맞춤 추천', async () => { recRun(); await sleep(400); const n = document.querySelectorAll('#recResults .card, #recResults .valcell, #recResults > div').length; must(n > 0, '결과 없음'); must(!svgAsText($('#recResults')), 'svg 글자'); findBack(); });
  await t('전체 순위', async () => { findShowRank(); await sleep(400); must(document.querySelectorAll('#rankTable tbody tr').length > 50, '행 부족'); return document.querySelectorAll('#rankTable tbody tr').length + '행'; });
  await t('통근 보정(daero)', async () => { setCommuteBase(dong); await sleep(300); must($('#commuteInfo').textContent.length > 0, '기준지 표시 없음'); });
  await t('상세 대중교통 시간', async () => { document.querySelector('.tab[data-v=map]').click(); await sleep(200); goDetail(dong2.replace('노형동', '삼성1동')); for (let i = 0; i < 30; i++) { await sleep(300); const e = $('#transitInfo'); if (e && /분|없음|실패/.test(e.textContent)) return e.textContent.trim().slice(0, 40); } throw new Error('응답 없음'); });
  await t('인사이트 동', async () => { document.querySelector('.tab[data-v=insight]').click(); await sleep(500); must(document.querySelectorAll('#diagTable tbody tr').length > 100, '진단 표 부족'); must($('#diagCard').textContent.length > 50, '리포트 비어 있음'); must(!svgAsText($('#diagCard')), 'svg 글자'); });
  await t('인사이트 시군구', async () => { setDiagUnit('sgg'); await sleep(500); must(document.querySelectorAll('#diagTable tbody tr').length > 100, '시군구 표 부족'); });
  await t('통계 분석 모달', async () => { const b = $('#diagStatBtn'); if (b.style.display === 'none') return '버튼 숨김(선택 필요)'; openDiagStat(); await sleep(600); must($('#diagStatModal').style.display !== 'none', '안 열림'); must(!svgAsText($('#diagStatBody')), 'svg 글자'); closeDiagStat(); });
  await t('방법론·출처 모달', async () => { openMethod(); await sleep(100); must($('#methodModal').style.display !== 'none', '방법론'); closeMethod(); openSrc(); await sleep(100); must($('#srcModal').querySelectorAll('tr').length > 30, '출처 표'); closeSrc(); });
  await t('딥링크 해시', async () => { location.hash = 'd=' + encodeURIComponent(dong); await sleep(600); must(curDetail || $('#detail').style.display === 'block', '해시로 안 열림'); });
  await t('페이지 오류', () => errs.length ? 'FAIL ' + errs.join(' | ') : 'ok');
  return JSON.stringify(R, null, 1);
})();
