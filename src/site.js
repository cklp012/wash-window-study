const byId = id => document.getElementById(id);
const model = JSON.parse(byId('model-data').textContent);
const dailyRows = JSON.parse(byId('calendar-data').textContent);
const clock = hour => String(Math.floor(hour)).padStart(2, '0') + (hour % 1 ? ':30' : ':00');

byId('evening').textContent = model.evening.toFixed(2);
byId('noon').textContent = model.noon.toFixed(2);
for (const habit of ['evening', 'noon']) {
  byId('bar-' + habit).style.width = (100 * model[habit] / Math.max(model.evening, model.noon)) + '%';
  byId('value-' + habit).textContent = model[habit].toFixed(2);
}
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
      '–' + clock(hour + 2) + '</b> 洗衣，比 18:00 开洗省 <b>' + gap.toFixed(2) + '</b> 便士。';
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
const months = model.months;
const gains = model.fitted;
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
  const units = Math.round(model.reach * rate / 100 * Math.min(1, annual / price));
  byId('units').textContent = units + ' 套';
  byId('years').textContent = (price / annual).toFixed(2) + ' 年';
  byId('penetration').textContent = (100 * units / model.pool).toFixed(3) + '%';
  const target = Number(byId('target').value);
  byId('target-pct').textContent = target.toFixed(2) + '%';
  byId('target-count').textContent = '按估算的 ' + model.pool.toLocaleString('en-GB') +
    ' 户潜在家庭计算，达到这个比例需要售出约 ' + Math.round(target * model.pool / 100) + ' 套。';
  Array.from(byId('presets').children).forEach((button, i) => {
    const {price:p, rate:r, weekly:w} = model.sc[i];
    button.setAttribute('aria-pressed', price === p && rate === r && weekly === w);
  });
}
for (const {name, price, rate, weekly} of model.sc) {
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

