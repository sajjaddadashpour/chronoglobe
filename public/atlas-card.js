/* Renders one Chronoglobe Atlas polity chunk. Loaded only when a card needs it. */
(function () {
  // One label per record (docs/labels.md); the atlas confidence stays visible as its basis.
  const chip = (rec) => {
    const c = (rec && rec.confidence) || '';
    const basis = c ? ` <span class="fine">${esc(c.replace(/-/g, ' '))}</span>` : '';
    if (rec && rec.label && typeof lab === 'function') return lab(rec.label) + basis;
    const cls = c === 'contested' || c === 'legendary' ? ' contested' : (c === 'estimate' || c === 'reconstructed' ? ' estimate' : '');
    const mark = c === 'contested' ? '⚑ ' : '';
    return `<span class="conf${cls}">${mark}${esc(c.replace(/-/g, ' '))}</span>`;
  };
  const bounds = (r) => `${r.start_display || yr(r.earliest)}–${r.ongoing ? 'present' : (r.end_display || yr(r.latest))}`;
  const covers = (r, year) => typeof r.earliest === 'number' && year >= r.earliest && (r.ongoing || (typeof r.latest === 'number' && year <= r.latest));
  function srcs(a, ids) {
    return (ids || []).map((id) => {
      const s = (a.sources || {})[id];
      if (!s) return esc(id);
      const label = s.title || id;
      return s.url ? `<a href="${esc(s.url)}" target="_blank" rel="noopener">${esc(label)}</a>` : esc(label);
    }).join(' · ');
  }
  function readings(a, r) {
    const alts = r.alternatives || [];
    if (!alts.length) return '';
    return `<details class="alts"><summary>Other readings</summary><ul>${alts.map((x) => `<li>${esc(x.value != null ? x.value : ((x.low != null ? x.low : '') + '–' + (x.high != null ? x.high : '')))}${x.note ? ' <span class="fine">' + esc(x.note) + '</span>' : ''} <span class="factsrc">${srcs(a, x.sources)}</span></li>`).join('')}</ul></details>`;
  }
  function row(a, r, year, title) {
    const on = covers(r, year);
    const who = r.name || r.place || r.form || r.id;
    const link = r.file_url ? `<a href="${esc(r.file_url)}" target="_blank" rel="noopener">${esc(who)}</a>` : esc(who);
    const date = r.display || bounds(r);
    return `<li class="${on ? 'on' : ''}">${on ? '▶ ' : ''}${r.title ? `<span class="fine">${esc(r.title)}</span> ` : ''}${link}${r.role ? ` <span class="fine">(${esc(r.role)})</span>` : ''} <span class="fine">${esc(date)}</span> ${chip(r)}<div class="factsrc">${srcs(a, r.sources)}</div>${readings(a, r)}</li>`;
  }
  function list(a, rows, year, summary) {
    if (!rows || !rows.length) return '';
    const open = rows.length <= 24 ? ' open' : '';
    return `<details class="dyn"${open}><summary>${esc(summary)} · ${rows.length}</summary><ol class="rlist">${rows.map((r) => row(a, r, year)).join('')}</ol></details>`;
  }
  function borderNote(name) {
    const Fs = (g.polygonsData() || []).filter((f) => f.properties && f.properties.NAME === name);
    const C = Fs.find((f) => f.properties.CARRIED_FROM);
    if (C) return `<div class="fine">Shape carried forward from the ${esc(String(C.properties.CARRIED_FROM).replace('bc', '') + ' BC')} map. Borders are not from the atlas.</div>`;
    const S = Fs.find((f) => f.properties.SLIDE && f.properties.SOURCE);
    return S ? `<div class="fine">Borders in this snapshot are approximate (<a href="${esc(S.properties.SOURCE)}" target="_blank" rel="noopener">source</a>). Not from the atlas.</div>` : '';
  }
  window.renderAtlas = function (el, c, a, year, mapName) {
    const p = a.polity || {};
    const at = a.attribution || {};
    const hereR = (a.rulers || []).filter((r) => covers(r, year));
    const hereC = (a.capitals || []).filter((r) => covers(r, year));
    const hereG = (a.governance || []).filter((r) => covers(r, year));
    const title = `<h2>${esc(p.name || mapName)}</h2>`;
    const hero = c.image
      ? `<div class="hero"><img src="${esc(c.image)}" alt=""><span class="badge">AI ILLUSTRATION · not a real image</span>${title}</div>`
      : `<div class="hero sil">${silhouette(mapName) || '<div style="font:64px Georgia;color:#3a4558">◍</div>'}<span class="nb">Territory on this map · no illustration</span>${title}</div>`;
    const when = (typeof siteYear === 'number' && siteYear !== year) ? `${fmt(siteYear)} (map ${fmt(year)})` : fmt(year);
    const label = mapName && p.name && mapName !== p.name ? ` · map label “${esc(mapName)}”` : '';
    const block = (rows, empty) => rows.length
      ? `<ul class="rlist">${rows.map((r) => row(a, r, year)).join('')}</ul>`
      : `<div class="fine">${empty}</div>`;
    const credit = `<div class="atlas-credit"><b>${esc(at.name || 'Chronoglobe Atlas')}</b> · <a href="${esc(at.license_url || 'https://creativecommons.org/licenses/by/4.0/')}" target="_blank" rel="noopener">CC BY 4.0</a> · ${esc(at.version || '')}<div class="fine"><a href="${esc(at.repo)}" target="_blank" rel="noopener">Source data</a>${at.commit ? ' · ' + esc(String(at.commit).slice(0, 7)) : ''}${at.contested_url ? ` · <a href="${esc(at.contested_url)}" target="_blank" rel="noopener">Contested points</a>` : ''}${at.open_questions_url ? ` · <a href="${esc(at.open_questions_url)}" target="_blank" rel="noopener">Open questions</a>` : ''}</div></div>`;
    el.innerHTML = `<button class="x" aria-label="Close card" onclick="closeCard()">×</button>${hero}<div class="b">
      ${borderNote(mapName)}
      <div class="sub">in ${when}${label}</div>
      ${credit}
      <div class="facts"><b>Span</b><span>${esc(p.display || bounds(p))} ${chip(p)}${p.label && p.label.why && typeof labWhy === 'function' ? `<div class="fine lblwhy">${esc(p.label.why)}</div>` : ''}</span><b>Bounds</b><span>${esc(bounds(p))}</span>${p.kind_detail ? `<b>Rule</b><span>${esc(p.kind_detail)}</span>` : ''}</div>
      ${readings(a, p)}
      <h3>In ${fmt(year)}</h3>
      <div class="fine">Rulers</div>${block(hereR, 'No ruler in the atlas covers this year.')}
      <div class="fine">Capitals</div>${block(hereC, 'No capital in the atlas covers this year.')}
      <div class="fine">Governance</div>${block(hereG, 'No governance period in the atlas covers this year.')}
      ${list(a, a.rulers, year, 'All rulers')}
      ${list(a, a.capitals, year, 'All capitals')}
      ${list(a, a.governance, year, 'All governance')}
      <div class="factsrc">Polity sources: ${srcs(a, p.sources)}</div>
      <div class="fine">Dates are the atlas wording, including uncertain and AH dates. An ongoing record shows “present”; its stored end year is only the year of the data pass. Text of the dataset is CC BY 4.0. Borders on the globe are unchanged.</div>
    </div>`;
  };
})();
