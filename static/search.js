document.getElementById('search-form').addEventListener('submit', async (e) => {
  e.preventDefault();
  const status = document.getElementById('status');
  const box = document.getElementById('results');

  const params = new URLSearchParams({
    q: document.getElementById('q').value.trim(),
    city: document.getElementById('city').value.trim(),
    limit: 50
  });
  const sf = document.getElementById('salary_from').value;
  const st = document.getElementById('salary_to').value;
  if (sf) params.set('salary_from', sf);
  if (st) params.set('salary_to', st);

  status.textContent = 'Ищем…';
  box.innerHTML = '';

  try {
    const res = await fetch('/api/search?' + params.toString());
    if (!res.ok) throw new Error('HTTP ' + res.status);
    const data = await res.json();

    const parts = [];
    if (data.count) parts.push(data.count + ' вакансий');
    for (const [src, err] of Object.entries(data.errors || {}))
      parts.push(src + ': ошибка (' + err + ')');
    status.textContent = parts.join('; ') || 'Ничего не найдено';

    data.items.forEach((it, i) => {
      const el = document.createElement('div');
      el.className = 'result';
      el.innerHTML =
        '<div class="t">' + (i + 1) + '. ' + it.title +
        ' <span class="badge ' + it.source + '">' + it.source + '</span></div>' +
        '<div class="m">' + (it.employer || '') + '</div>' +
        (it.salary ? '<div class="m">' + it.salary + '</div>' : '') +
        (it.city ? '<div class="m">📍 ' + it.city + '</div>' : '') +
        '<div class="m"><a href="' + it.url + '" target="_blank">Открыть вакансию ↗</a></div>';
      box.appendChild(el);
    });
  } catch (err) {
    status.textContent = 'Ошибка: ' + err.message;
  }
});
