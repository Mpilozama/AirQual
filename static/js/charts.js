// Gauge count-up animation
const num = document.querySelector('.gauge-num');
if (num && !window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
    const target = parseFloat(num.dataset.to);
    const start = performance.now();
    const tick = now => {
        const t = Math.min((now - start) / 1100, 1);
        num.textContent = (target * (1 - Math.pow(1 - t, 3))).toFixed(1);
        if (t < 1) requestAnimationFrame(tick);
        else num.textContent = target;
    };
    requestAnimationFrame(tick);
}

const data = window.AIRQUAL || {};

// 1. Model vs Ground Monitor Chart
const c = data.compare;
const cEl = document.getElementById('compareChart');
if (c && cEl && window.Chart) {
    new Chart(cEl, {
        data: {
            labels: c.labels,
            datasets: [
                { type: 'bar', label: 'Model estimate (µg/m³)', data: c.model, backgroundColor: '#9bb3bd', borderRadius: 4 },
                { type: 'bar', label: 'AirQo monitor (µg/m³)', data: c.airqo, backgroundColor: '#12a5a5', borderRadius: 4 },
                { type: 'line', label: 'WHO 24h Guideline (15)', data: c.labels.map(() => 15), borderColor: '#d93838', borderDash: [6, 4], pointRadius: 0, borderWidth: 2 }
            ]
        },
        options: {
            maintainAspectRatio: false,
            plugins: { legend: { position: 'bottom', labels: { font: { family: 'Inter' } } } },
            scales: { 
                y: { beginAtZero: true, grid: { color: '#dce5e1' }, title: { display: true, text: 'Fine dust, µg/m³', font: { family: 'Inter' } } }, 
                x: { grid: { display: false } } 
            }
        }
    });
}

// 2. Footprint Doughnut Chart
const f = data.footprint;
const fEl = document.getElementById('footprintChart');
if (f && fEl && window.Chart) {
    window.footprintChart = new Chart(fEl, {
        type: 'doughnut',
        data: {
            labels: f.map(r => r.label),
            datasets: [{ data: f.map(r => r.kg), backgroundColor: ['#0b4a27', '#12a5a5', '#d99a2b'], borderWidth: 0 }]
        },
        options: { maintainAspectRatio: false, cutout: '70%', plugins: { legend: { position: 'bottom', labels: { font: { family: 'Inter' } } } } }
    });
}

// 3. Monitor map
const mp = data.map;
const mapEl = document.getElementById('monitorMap');
if (mp && mapEl && window.L) {
    const esc = s => String(s).replace(/[&<>"']/g, ch => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[ch]));
    const map = L.map(mapEl, { scrollWheelZoom: false }).setView([mp.place.lat, mp.place.lon], 10);
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', { maxZoom: 14, attribution: '&copy; OpenStreetMap contributors' }).addTo(map);

    [15000, 5000].forEach(r => L.circle([mp.place.lat, mp.place.lon], { radius: r, color: '#12a5a5', weight: 1.5, dashArray: '6 6', fill: false }).addTo(map));

    L.circleMarker([mp.place.lat, mp.place.lon], { radius: 9, color: '#fff', weight: 3, fillColor: '#d93838', fillOpacity: 1 }).bindTooltip('You: ' + esc(mp.place.name)).addTo(map);

    const pts = [[mp.place.lat, mp.place.lon]];
    mp.monitors.forEach(s => {
        const colour = s.network === 'AirQo' ? '#0b4a27' : '#5b2a86';
        L.circleMarker([s.lat, s.lon], { radius: 6, color: colour, fillColor: colour, fillOpacity: 0.9 }).bindTooltip(esc(s.network) + ': ' + esc(s.name) + ' (' + esc(s.km) + ' km)').addTo(map);
        pts.push([s.lat, s.lon]);
    });
    if (pts.length > 1) map.fitBounds(pts, { padding: [30, 30], maxZoom: 12 });
}

// 4. What-if panel
const wiOut = document.getElementById('wi-result');
if (data.inputs && wiOut) {
    const ids = { transport: 'wi-transport', diet: 'wi-diet', energy: 'wi-energy' };
    const state = Object.assign({}, data.inputs);
    Object.entries(ids).forEach(([key, id]) => {
        const el = document.getElementById(id);
        if (state[key]) el.value = state[key];
        el.addEventListener('change', refresh);
    });

    async function refresh() {
        Object.entries(ids).forEach(([key, id]) => { state[key] = document.getElementById(id).value; });
        try {
            const res = await fetch('/api/footprint?' + new URLSearchParams(state));
            const fp = await res.json();
            const diff = Math.round((data.total - fp.total) * 10) / 10;
            let msg;
            if (diff > 0) msg = 'That would bring you to ' + fp.total + ' kg a day: ' + diff + ' kg less (' + Math.round(diff / data.total * 100) + '%).';
            else if (diff < 0) msg = 'That would raise you to ' + fp.total + ' kg a day: ' + Math.abs(diff) + ' kg more.';
            else msg = 'No change from your current answers.';
            if (state.transport === 'electric' && state.energy === 'fossil') {
                msg += " On South Africa's coal-heavy grid, how your electricity is made matters as much as the car.";
            }
            wiOut.textContent = msg;
            if (window.footprintChart) {
                window.footprintChart.data.datasets[0].data = fp.breakdown.map(r => r.kg);
                window.footprintChart.update();
            }
        } catch (err) {
            wiOut.textContent = "Couldn't recalculate just now.";
        }
    }
}