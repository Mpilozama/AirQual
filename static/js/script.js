// Show feedback while the AI is working, so the page doesn't look frozen
const form = document.getElementById('check-form');
if (form) {
    form.addEventListener('submit', () => {
        const btn = document.getElementById('submit-btn');
        btn.disabled = true;
        btn.textContent = 'Checking your air…';
    });
}

// Hide the distance question for walkers and cyclists — it doesn't apply
const transport = document.getElementById('transport');
const distanceField = document.getElementById('distance-field');
if (transport && distanceField) {
    const toggle = () => { distanceField.hidden = transport.value === 'walk'; };
    transport.addEventListener('change', toggle);
    toggle();
}