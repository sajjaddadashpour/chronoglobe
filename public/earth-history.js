// Independent ages, shared globe. No map snapshot is assigned a geological date.
(() => {
  const el = name => document.getElementById('earth-' + name);
  const panel = document.getElementById('earth');
  const range = el('range'), list = el('list');
  const params = new URLSearchParams(location.search);
  const topic = el('topic');
  const topics = {
    all: ['All stories', '#ffda94'],
    planet: ['Earth & climate', '#73d6eb'],
    life: ['Fossils & ancient life', '#a4e4a0'],
    people: ['Human origins & tracks', '#ffca7a'],
    culture: ['Tools, art & culture', '#ff9f96'],
  };
  let catalog, events, index = 0, timer, previous, loading;

  function selectTopic(key) {
    topic.value = key;
    events = key === 'all' ? catalog : catalog.filter(e => e.topic === key);
    list.replaceChildren();
    events.forEach(e => list.add(new Option(age(e) + ' · ' + e.title, e.id)));
    range.max = events.length - 1;
  }

  // Keep the region in the exposed part of the canvas, even as text wraps.
  function frame() {
    if (panel.hidden || !previous?.camera) return;
    const rect = panel.getBoundingClientRect();
    const bottomSheet = rect.width > window.innerWidth * 0.75;
    g.globeOffset(bottomSheet ? [0, (rect.top - window.innerHeight) / 2] : [rect.right / 2, 0]);
  }
  window.addEventListener('resize', frame);
  if (window.ResizeObserver) new ResizeObserver(frame).observe(panel);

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
    el('watch').hidden = !e.plate;
    if (e.plate) el('watch').href = 'stories/?s=' + e.plate;
    el('check').textContent = e.confidence === 'unchecked' ? 'Awaiting review' : e.confidence;
    el('prev').disabled = i === 0;
    el('next').disabled = i === events.length - 1;
    el('continue').hidden = e !== catalog[catalog.length - 1];
    if (el('next').disabled) pause();
    const color = topics[e.topic][1];
    const where = el('where');
    where.style.setProperty('--region', e.view ? color : 'transparent');
    where.textContent = topics[e.topic][0] + (e.view
      ? ' · Approximate region on today’s globe' : ' · Modern globe for orientation');
    const filter = topic.value === 'all' ? '' : '&topic=' + topic.value;
    history.replaceState(null, '', '?earth=' + encodeURIComponent(e.id) + filter);
    if (previous.camera) {
      frame();
      const [lat, lng] = e.view || [15, 0];
      // These targets are rounded camera views, never exact fossil locations.
      g.pointsTransitionDuration(0).pointAltitude(0.008).pointRadius(1.4)
        .pointColor(() => color).pointsData(e.view ? [{lat, lng}] : []);
      const duration = animate && !matchMedia('(prefers-reduced-motion: reduce)').matches ? 750 : 0;
      g.pointOfView({lat, lng, altitude: e.view ? 1.45 : 2.5}, duration);
    }
  }

  async function open(id) {
    if (!panel.hidden || loading) return;
    if (!catalog) {
      loading = true;
      try {
        const response = await fetch('data/earth-history.json');
        if (!response.ok) throw Error();
        const data = await response.json();
        if (!data.events?.length) throw Error();
        catalog = data.events;
        for (const [key, [label]] of Object.entries(topics)) {
          const count = catalog.filter(e => key === 'all' || e.topic === key).length;
          if (count) topic.add(new Option(label + ' (' + count + ')', key));
        }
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
      previous.offset = g.globeOffset();
      previous.year = idx.length ? siteYear : Number(params.get('year') ?? 1914);
      stopPlay();
      clearTimeout(urlT);
      closePicker();
      closeCard();
      intro(false);
      g.polygonsData([]).htmlElementsData([]);
    }
    const requested = new URLSearchParams(location.search).get('topic');
    selectTopic(catalog.some(e => e.id === id && e.topic === requested) ? requested : 'all');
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
    g.pointsData([]).globeOffset(previous.offset);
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
  el('ice').onclick = () => {
    pause();
    selectTopic('all');
    show(Math.max(0, events.findIndex(e => e.older <= 120000)), true);
  };
  topic.onchange = () => {
    pause();
    const current = events[index];
    selectTopic(topic.value);
    // Keep the same story when clearing a filter. Otherwise start the chosen tour.
    show(Math.max(0, events.indexOf(current)), true);
  };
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
