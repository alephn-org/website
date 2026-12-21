(() => {
  'use strict';
  const lab = document.getElementById('osc-lab');
  const element = name => document.getElementById('osc-' + name);
  const resolution = element('resolution');
  const detail = element('detail');
  const plot = element('plot');
  const cycles = 6;
  let series;

  function run(count) {
    const h = 2 * Math.PI / count;
    const records = [];
    let x = 1, v = 0, q = 1, p = 0;
    for (let i = 0; i <= count * cycles; i++) {
      const t = i * h;
      const euler = (x * x + v * v) / 2;
      const verlet = (q * q + p * p) / 2;
      records.push({
        step: i, steps_per_period: count, h, time: t, periods: i / count,
        exact_x: Math.cos(t), exact_v: -Math.sin(t), exact_energy: 0.5,
        euler_x: x, euler_v: v, euler_energy: euler, euler_error_pct: 100 * (2 * euler - 1),
        verlet_x: q, verlet_v: p, verlet_energy: verlet, verlet_error_pct: 100 * (2 * verlet - 1)
      });
      v -= h * x;
      x += h * v;
      p -= h * q / 2;
      q += h * p;
      p -= h * q / 2;
    }
    return records;
  }

  function mark(name, attrs, text) {
    const node = document.createElementNS('http://www.w3.org/2000/svg', name);
    for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, v);
    if (text !== undefined) node.textContent = text;
    plot.appendChild(node);
  }

  function draw() {
    const width = plot.clientWidth, height = plot.clientHeight;
    if (!width || !height) return;
    const close = detail.checked;
    const left = 71, right = width - 11, top = 18, bottom = height - 51;
    const euler = series.map(row => row.euler_error_pct);
    const verlet = series.map(row => row.verlet_error_pct);
    const peak = values => Math.max(...values.map(Math.abs));
    const fullRange = close ? peak(verlet) : Math.max(peak(euler), peak(verlet));
    const unit = 10 ** Math.floor(Math.log10(fullRange));
    const limit = Math.ceil(10 * fullRange / unit) * unit / 10;
    const high = close ? 0 : limit, low = -limit;
    const x = period => left + (right - left) * period / cycles;
    const y = value => top + (bottom - top) * (high - value) / (high - low);
    plot.replaceChildren();
    plot.setAttribute('viewBox', [0, 0, width, height].join(' '));
    const summary = (close ? '' : 'Symplectic Euler reaches ' + peak(euler).toPrecision(3) +
      '% peak absolute error. ') + 'Velocity Verlet reaches ' + peak(verlet).toPrecision(3) +
      '%. The exact solution stays at zero error.';
    element('summary').textContent = summary;
    plot.setAttribute('aria-label', 'Relative energy error over six periods. ' + summary);
    for (let i = 0; i <= 4; i++) {
      const value = high - (high - low) * i / 4;
      mark('line', {x1:left, x2:right, y1:y(value), y2:y(value)});
      const label = Number(value.toPrecision(3)).toString().replace('-', '−') + '%';
      mark('text', {x:left - 8, y:y(value) + 4, 'text-anchor':'end'}, label);
    }
    for (let i = 0; i <= cycles; i++) {
      mark('line', {x1:x(i), x2:x(i), y1:top, y2:bottom});
      mark('text', {x:x(i), y:bottom + 20, 'text-anchor':'middle'}, i);
    }
    mark('text', {x:x(cycles / 2), y:height - 5, 'text-anchor':'middle'}, 'Elapsed periods');
    const trace = (values, name) => mark('path', {
      class:'osc-' + name,
      d:values.map((v, i) => (i ? 'L' : 'M') + x(series[i].periods).toFixed(2) + ',' + y(v).toFixed(2)).join('')
    });
    if (!close) trace(euler, 'euler');
    trace(verlet, 'verlet');
    mark('line', {class:'osc-exact', x1:left, x2:right, y1:y(0), y2:y(0)});
  }

  function update() {
    const count = resolution.valueAsNumber;
    series = run(count);
    lab.classList.toggle('osc-close', detail.checked);
    element('count').value = count;
    element('step').textContent = series[0].h.toFixed(6);
    element('total').textContent = (series.length - 1) + ' time steps';
    draw();
  }

  element('csv').addEventListener('click', () => {
    const lines = [Object.keys(series[0]).join(','), ...series.map(row => Object.values(row).join(','))];
    const csv = new Blob([lines.join('\r\n') + '\r\n'], {type:'text/csv;charset=utf-8'});
    const link = document.createElement('a');
    link.href = URL.createObjectURL(csv);
    link.download = 'alephn-oscillator-' + resolution.value + '.csv';
    document.body.appendChild(link);
    link.click();
    link.remove();
    setTimeout(() => URL.revokeObjectURL(link.href), 3000);
  });
  element('reset').addEventListener('click', () => {
    resolution.value = resolution.defaultValue;
    detail.checked = false;
    update();
  });
  resolution.addEventListener('input', update);
  detail.addEventListener('change', update);
  lab.hidden = false;
  update();
  new ResizeObserver(draw).observe(plot);
})();
