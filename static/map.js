let map, currentMarkers = [];
const tip = document.getElementById('global-tip');

function showTip(p, el) {
  tip.textContent = (p.salary ? p.salary + ' — ' : '') + p.title;
  tip.style.display = 'block';
  const rect = el.getBoundingClientRect();
  tip.style.left = (rect.left + rect.width + 8) + 'px';
  tip.style.top = (rect.top - 4) + 'px';
}

function renderList(points) {
  const list = document.getElementById('list');
  list.innerHTML = '';
  document.getElementById('count').textContent = '(' + points.length + ')';
  currentMarkers.forEach(m => map.removeChild(m));
  currentMarkers = [];

  points.forEach((p, i) => {
    const item = document.createElement('div');
    item.className = 'item';
    item.innerHTML = '<div class="t">' + (i + 1) + '. ' + p.title + '</div>'
      + '<div class="s">' + p.employer + '</div>'
      + (p.salary ? '<div class="s">' + p.salary + '</div>' : '')
      + (p.approx ? '<div class="s">📍 ' + (p.city || 'город не указан') + ' — адрес не указан</div>' : '');

    if (!p.approx) {
      const wrap = document.createElement('div');
      const dot = document.createElement('div');
      dot.className = 'pin';
      wrap.appendChild(dot);
      wrap.onclick = () => window.open(p.url, '_blank');
      wrap.addEventListener('mouseenter', () => showTip(p, wrap));
      wrap.addEventListener('mousemove', () => showTip(p, wrap));
      wrap.addEventListener('mouseleave', () => { tip.style.display = 'none'; });
      const marker = new ymaps3.YMapMarker({ coordinates: [p.lng, p.lat] }, wrap);
      map.addChild(marker);
      currentMarkers.push(marker);

      item.onclick = () => {
        map.update({ location: { center: [p.lng, p.lat], zoom: 14 }, duration: 400 });
        showTip(p, wrap);
      };
    } else {
      item.onclick = () => window.open(p.url, '_blank');
    }

    list.appendChild(item);
  });
}

async function loadPoints(q) {
  const res = await fetch('/api/map/points?q=' + encodeURIComponent(q || ''));
  const data = await res.json();
  // сервер отдаёт {"points": [...]} — достаём список из ключа
  renderList(data.points ?? data);
}

let searchTimer;
function searchDebounced() {
  clearTimeout(searchTimer);
  searchTimer = setTimeout(() => loadPoints(document.getElementById('q').value), 400);
}

async function initMap() {
  await ymaps3.ready;
  map = new ymaps3.YMap(document.getElementById('map'), {
    location: { center: [37.620070, 55.753630], zoom: 10 }
  });
  map.addChild(new ymaps3.YMapDefaultSchemeLayer());
  map.addChild(new ymaps3.YMapDefaultFeaturesLayer());
  await loadPoints('');
}
initMap();
