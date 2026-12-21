// Independent ages, shared globe. No map snapshot is assigned a geological date.
(() => {
  const el = name => document.getElementById('earth-' + name);
  const panel = document.getElementById('earth');
  const range = el('range'), list = el('list');
  const params = new URLSearchParams(location.search);
  let events, index = 0, timer, previous, loading;

  function age(event) {
    const { older, younger, age_type } = event;
    const scale = younger >= 1e9 ? 1e9 : younger >= 1e6 ? 1e6 : 1;
    const unit = scale === 1e9 ? ' billion' : scale === 1e6 ? ' million' : '';
    const number = n => (n / scale).toLocaleString('en-US', {maximumFractionDigits: 4});
    const span = number(older) + (older === younger ? '' : '–' + number(younger));
    return (age_type === 'minimum' ? 'At least ' : '≈ ') + span + unit + ' years ago';
  }

  function pause() {
    clearInterval(timer);
    timer = null;
    el('play').textContent = 'Play';
  }

  function show(i, animate = false) {
    index = i;
    const e = events[i];
    list.value = e.id;
    range.value = i;
    range.setAttribute('aria-valuetext', age(e) + ', ' + e.title);
    for (const key of ['title', 'place', 'story']) el(key).textContent = e[key];
    el('age').textContent = age(e);
    el('count').textContent = (i + 1) + ' / ' + events.length;
    el('source').textContent = e.source_name + ' ↗';
    el('source').href = e.source_url;
    el('source').title = 'Accessed ' + e.accessed;
    el('check').textContent = e.confidence === 'unchecked' ? 'Awaiting review' : e.confidence;
    el('prev').disabled = i === 0;
    el('next').disabled = i === events.length - 1;
    el('continue').hidden = !el('next').disabled;
    if (el('next').disabled) pause();
    history.replaceState(null, '', '?earth=' + encodeURIComponent(e.id));
    if (previous.camera) {
      const [lat, lng] = e.view || [15, 0];
      const duration = animate && !matchMedia('(prefers-reduced-motion: reduce)').matches ? 750 : 0;
      g.pointOfView({lat, lng, altitude: e.view ? 1.45 : 2.5}, duration);
    }
  }

  async function open(id) {
    if (!panel.hidden || loading) return;
    if (!events) {
      loading = true;
      try {
        const response = await fetch('data/earth-history.json');
        if (!response.ok) throw Error();
        const data = await response.json();
        if (!data.events?.length) throw Error();
        events = data.events;
        events.forEach(e => list.add(new Option(age(e) + ' · ' + e.title, e.id)));
        range.max = events.length - 1;
      } catch {
        alert('Earth history could not load. Please try again.');
        return;
      } finally {
        loading = false;
      }
    }
    previous = {url: new URLSearchParams(location.search).has('earth') ? location.pathname : location.href};
    document.body.classList.add('deep-time');
    if (window.earthGlobeReady) {
      previous.camera = g.pointOfView();
      previous.year = idx.length ? siteYear : Number(params.get('year') ?? 1914);
      stopPlay();
      clearTimeout(urlT);
      closePicker();
      closeCard();
      intro(false);
      g.polygonsData([]).htmlElementsData([]);
    }
    panel.hidden = false;
    show(Math.max(0, events.findIndex(e => e.id === id)));
    el('back').focus();
  }

  function back() {
    pause();
    panel.hidden = true;
    document.body.classList.remove('deep-time');
    history.replaceState(null, '', previous.url);
    if (!previous.camera) return location.reload();
    g.pointOfView(previous.camera, 0);
    jump(previous.year);
    el('open').focus();
  }

  el('start').onclick = el('open').onclick = () => open(window.earthGlobeReady && siteYear >= -123000 && siteYear <= -10000 ? 'a-lake-in-the-nefud' : null);
  el('back').onclick = back;
  el('continue').onclick = () => {
    previous.year = -10000;
    previous.url = '?year=-10000';
    back();
  };
  el('prev').onclick = () => { pause(); show(index - 1, true); };
  el('next').onclick = () => { pause(); show(index + 1, true); };
  el('ice').onclick = () => { pause(); show(events.findIndex(e => e.older <= 120000), true); };
  list.onchange = () => { pause(); show(list.selectedIndex, true); };
  range.oninput = () => { pause(); show(Number(range.value)); };
  el('play').onclick = () => {
    if (timer) return pause();
    if (index === events.length - 1) show(0);
    el('play').textContent = 'Pause';
    timer = setInterval(() => show(index + 1, true), 10000);
  };
  document.addEventListener('keydown', e => {
    if (!panel.hidden && e.key === 'Escape') back();
  });
  document.addEventListener('visibilitychange', () => { if (document.hidden) pause(); });
  if (params.has('earth')) open(params.get('earth'));
})();
