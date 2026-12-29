const byId = id => document.getElementById(id);
const model = JSON.parse(byId('model-data').textContent);
const dailyRows = JSON.parse(byId('calendar-data').textContent);
const clock = hour => String(Math.floor(hour)).padStart(2, '0') + (hour % 1 ? ':30' : ':00');

byId('evening').textContent = model.evening.toFixed(2);
byId('noon').textContent = model.noon.toFixed(2);
const byMonth = new Map();
for (const row of dailyRows) {
  const month = row[0].slice(0, 7);
  if (!byMonth.has(month)) byMonth.set(month, []);
  byMonth.get(month).push(row);
}
const monthPicker = byId('calmonth');
for (const month of byMonth.keys()) monthPicker.add(new Option(month, month));
monthPicker.selectedIndex = monthPicker.length - 1;

function renderCalendar() {
  const rows = byMonth.get(monthPicker.value);
  const grid = byId('days');
  grid.replaceChildren();
  let selected;
  function show(row, button) {
    if (selected) selected.setAttribute('aria-pressed', 'false');
    selected = button;
    button.setAttribute('aria-pressed', 'true');
    const [date, hour, gap] = row;
    byId('daily').innerHTML = date.slice(5).replace('-', '/') + '　<b>' + clock(hour) +
      '–' + clock(hour + 2) + '</b> 开洗至结束，比傍晚省 <b>' + gap.toFixed(2) + '</b> 便士。';
  }
  for (const row of rows) {
    const [date, hour, gap] = row;
    const button = document.createElement('button');
    button.className = gap < 5 ? 'tone0' : gap < 10 ? 'tone1' : 'tone2';
    button.innerHTML = '<span>' + Number(date.slice(8)) + '</span><b>' + clock(hour) + '</b>';
    button.setAttribute('aria-label', date + '，最低成本开洗时间 ' + clock(hour));
    button.setAttribute('aria-pressed', 'false');
    if (row === rows[0]) button.style.gridColumnStart = 1 + (new Date(date + 'T12:00:00Z').getUTCDay() + 6) % 7;
    button.onclick = () => show(row, button);
    grid.append(button);
    if (row === rows[rows.length - 1]) show(row, button);
  }
}
monthPicker.onchange = renderCalendar;
renderCalendar();

byId('s4').before(byId('lab-template').content.cloneNode(true));
const months = [...model.months, '2026-12'];
const gains = [...model.fitted, model.f];
months.forEach((month, i) => {
  if (gains[i] !== null) byId('month').add(new Option(month, i));
});
byId('month').selectedIndex = byId('month').length - 1;
function calculate() {
  const gain = gains[Number(byId('month').value)];
  const price = Number(byId('price').value);
  const rate = Number(byId('rate').value);
  const weekly = Number(byId('week').value);
  const annual = gain * weekly * 52 / 100;
  byId('pv').textContent = '£' + price;
  byId('rv').textContent = rate + '%';
  byId('wv').textContent = weekly + ' 次';
  byId('gain').textContent = gain.toFixed(2) + ' 便士';
  byId('saving').textContent = '£' + annual.toFixed(2);
  byId('units').textContent = Math.round(100 * rate * Math.min(1, Math.max(0, annual / price))) + ' 套';
  Array.from(byId('presets').children).forEach((button, i) => {
    const [, p, r, w] = model.sc[i];
    button.setAttribute('aria-pressed', price === p && rate === r && weekly === w);
  });
}
for (const [name, price, rate, weekly] of model.sc) {
  const button = document.createElement('button');
  button.textContent = name;
  button.onclick = () => {
    byId('price').value = price;
    byId('rate').value = rate;
    byId('week').value = weekly;
    calculate();
  };
  byId('presets').append(button);
}
byId('lab').addEventListener('input', calculate);
calculate();

const navLinks = document.querySelectorAll('.reading nav a');
const observer = new IntersectionObserver(entries => {
  for (const entry of entries) {
    if (!entry.isIntersecting) continue;
    for (const link of navLinks) {
      if (link.hash === '#' + entry.target.id) link.setAttribute('aria-current', 'location');
      else link.removeAttribute('aria-current');
    }
  }
}, {rootMargin:'0px 0px -55% 0px'});
document.querySelectorAll('.story section').forEach(section => observer.observe(section));
