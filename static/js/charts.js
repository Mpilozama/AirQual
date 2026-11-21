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

// We expect the data to be injected by the template
const data = window.AIRQUAL || {};

// 1. Model vs Ground Monitor Chart
const c = data.compare;
const cEl = document.getElementById('compareChart');
if (c && cEl && window.Chart) {
    new Chart(cEl, {
        data: {
            labels: c.labels,
            datasets: [
                { 
                    type: 'bar', 
                    label: 'Model estimate (µg/m³)', 
                    data: c.model, 
                    backgroundColor: '#9bb3bd',
                    borderRadius: 4
                },
                { 
                    type: 'bar', 
                    label: 'AirQo monitor (µg/m³)', 
                    data: c.airqo, 
                    backgroundColor: '#12a5a5',
                    borderRadius: 4
                },
                { 
                    type: 'line', 
                    label: 'WHO 24h Guideline (15)', 
                    data: c.labels.map(() => 15),
                    borderColor: '#d93838', 
                    borderDash: [6, 4], 
                    pointRadius: 0,
                    borderWidth: 2
                }
            ]
        },
        options: {
            maintainAspectRatio: false,
            plugins: { 
                legend: { 
                    position: 'bottom',
                    labels: { font: { family: 'Inter' } }
                } 
            },
            scales: { 
                y: { 
                    beginAtZero: true, 
                    grid: { color: '#dce5e1' },
                    title: { display: true, text: 'Fine dust, µg/m³', font: { family: 'Inter' } } 
                },
                x: { grid: { display: false } }
            }
        }
    });
}

// 2. Footprint Doughnut Chart
const f = data.footprint;
const fEl = document.getElementById('footprintChart');
if (f && fEl && window.Chart) {
    new Chart(fEl, {
        type: 'doughnut',
        data: {
            labels: f.map(r => r.label),
            datasets: [{ 
                data: f.map(r => r.kg), 
                backgroundColor: ['#0b4a27', '#12a5a5', '#d99a2b'],
                borderWidth: 0
            }]
        },
        options: { 
            maintainAspectRatio: false, 
            cutout: '70%',
            plugins: { 
                legend: { 
                    position: 'bottom',
                    labels: { font: { family: 'Inter' } }
                } 
            } 
        }
    });
}