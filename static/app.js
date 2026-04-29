console.log("Fake News Slayer: App JS Initializing...");

const hero = document.querySelector('.hero-3d');
const card = document.getElementById('tiltCard');
const confidenceFill = document.querySelector('.confidence-fill');

if (confidenceFill && confidenceFill.dataset.confidence) {
  const confidence = Number(confidenceFill.dataset.confidence || 0);
  requestAnimationFrame(() => {
    confidenceFill.style.width = `${Math.max(0, Math.min(confidence, 100))}%`;
  });
}

// smooth, capped tilt for the hero container
if (hero) {
  const maxRotateY = 10; // deg
  const maxRotateX = 8; // deg
  let raf = null;
  const state = { rx: 0, ry: 0 };

  const update = () => {
    hero.style.setProperty('--hero-rotate-x', `${state.rx}deg`);
    hero.style.setProperty('--hero-rotate-y', `${state.ry}deg`);
    raf = null;
  };

  hero.addEventListener('pointermove', (event) => {
    const bounds = hero.getBoundingClientRect();
    const offsetX = (event.clientX - bounds.left) / bounds.width;
    const offsetY = (event.clientY - bounds.top) / bounds.height;
    state.ry = (offsetX - 0.5) * maxRotateY;
    state.rx = (0.5 - offsetY) * maxRotateX;
    if (!raf) raf = requestAnimationFrame(update);
  });

  hero.addEventListener('pointerleave', () => {
    state.rx = 0; state.ry = 0;
    if (!raf) raf = requestAnimationFrame(update);
  });
}

// improved card tilt with easing and caps
if (card) {
  const maxY = 14;
  const maxX = 12;
  let raf = null;
  const state = { x: 0, y: 0 };

  const apply = () => {
    card.style.setProperty('--card-rotate-x', `${state.x}deg`);
    card.style.setProperty('--card-rotate-y', `${state.y}deg`);
    raf = null;
  };

  const reset = () => {
    state.x = 0; state.y = 0;
    if (!raf) raf = requestAnimationFrame(apply);
  };

  card.addEventListener('pointermove', (event) => {
    const bounds = card.getBoundingClientRect();
    const ox = (event.clientX - bounds.left) / bounds.width;
    const oy = (event.clientY - bounds.top) / bounds.height;
    state.y = (ox - 0.5) * maxY;
    state.x = (0.5 - oy) * maxX;
    if (!raf) raf = requestAnimationFrame(apply);
  });

  card.addEventListener('pointerleave', reset);
  reset();
}

// Handle modal dismissal
window.closeModal = function(event) {
  if (event) {
    event.stopPropagation();
    event.preventDefault();
  }
  const modal = document.getElementById('resultModal');
  if (modal) {
    modal.style.display = 'none';
  }
};

// Form Submission and Caching
const form = document.getElementById('newsForm');
if (form) {
  console.log("Form detected, adding submit listener.");
  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    console.log("Form submitted!");
    
    const textInput = document.getElementById('textInput').value.trim();
    const sourceInput = document.getElementById('sourceInput').value.trim();
    const cacheKey = `fakenews_${textInput}_|_${sourceInput}`;
    
    // Check Cache
    const cachedData = sessionStorage.getItem(cacheKey);
    if (cachedData) {
      console.log('Loaded from session cache');
      showModal(JSON.parse(cachedData));
      return;
    }

    const submitBtn = form.querySelector('button[type="submit"]');
    const originalText = submitBtn.textContent;
    submitBtn.textContent = 'Scanning...';
    submitBtn.disabled = true;

    try {
      console.log("Fetching prediction from server...");
      const response = await fetch('/', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Accept': 'application/json'
        },
        body: JSON.stringify({ textInput, sourceInput })
      });
      
      const data = await response.json();
      console.log("Received data:", data);
      sessionStorage.setItem(cacheKey, JSON.stringify(data));
      showModal(data);
    } catch (err) {
      console.error("Fetch error:", err);
      alert('Failed to analyze the news. The server might still be setting up the AI model.');
    } finally {
      submitBtn.textContent = originalText;
      submitBtn.disabled = false;
    }
  });
}

function showModal(data) {
  console.log("Showing modal with data.");
  const modal = document.getElementById('resultModal');
  const card = document.getElementById('resultCard');
  const label = document.getElementById('resultLabel');
  const confFill = document.getElementById('confidenceFill');
  const confText = document.getElementById('confidenceText');
  const desc = document.getElementById('humanDescription');
  
  if (!modal || !card || !label || !confFill || !confText || !desc) {
    console.error("One or more modal elements missing from DOM.");
    return;
  }

  card.className = 'result-card modal-content';
  card.classList.add(data.result.includes('Fake') ? 'fake' : 'real');
  
  label.textContent = data.result;
  
  const confPct = Math.round(data.confidence * 1000) / 10;
  confFill.style.width = `${confPct}%`;
  confText.textContent = `Confidence ${confPct}%`;
  
  desc.innerHTML = data.breakdown.human_description;
  
  modal.style.display = 'flex';
}
