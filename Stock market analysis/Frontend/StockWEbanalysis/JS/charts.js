// ── Chart registry ────────────────────────
let priceChart, rsiChart, macdChart, volumeChart;
const macdState = { sma20: true, sma50: true, ema12: false };

const CHART_DEFAULTS = {
  responsive: true,
  animation: { duration: 400 },
  plugins: { legend: { display: false } },
  scales: {
    x: {
      ticks: { color: '#64748b', maxTicksLimit: 10, maxRotation: 0 },
      grid:  { color: 'rgba(255,255,255,0.04)' }
    },
    y: {
      ticks: { color: '#64748b' },
      grid:  { color: 'rgba(255,255,255,0.04)' }
    }
  }
};

function buildPriceChart(dates, closes, sma20, sma50, ema12) {
  if (priceChart) priceChart.destroy();
  const ctx = document.getElementById('priceChart').getContext('2d');

  priceChart = new Chart(ctx, {
    type: 'line',
    data: {
      labels: dates,
      datasets: [
        {
          label: 'Close', data: closes,
          borderColor: '#63d2ff', backgroundColor: 'rgba(99,210,255,0.07)',
          fill: true, tension: 0.3, pointRadius: 0, borderWidth: 2
        },
        {
          label: 'SMA 20', data: sma20, id: 'sma20',
          borderColor: '#fbbf24', pointRadius: 0, borderWidth: 1.5,
          tension: 0.3, fill: false,
          hidden: !macdState.sma20
        },
        {
          label: 'SMA 50', data: sma50, id: 'sma50',
          borderColor: '#63d2ff', pointRadius: 0, borderWidth: 1.5,
          tension: 0.3, fill: false,
          hidden: !macdState.sma50
        },
        {
          label: 'EMA 12', data: ema12, id: 'ema12',
          borderColor: '#a78bfa', pointRadius: 0, borderWidth: 1.5,
          tension: 0.3, fill: false,
          hidden: !macdState.ema12
        }
      ]
    },
    options: {
      ...CHART_DEFAULTS,
      plugins: {
        legend: { display: false },
        tooltip: {
          callbacks: {
            label: ctx => ` $${ctx.parsed.y.toFixed(2)}`
          }
        }
      }
    }
  });
}

function buildRsiChart(dates, rsiValues) {
  if (rsiChart) rsiChart.destroy();
  const ctx = document.getElementById('rsiChart').getContext('2d');

  const colors = rsiValues.map(v =>
    v === null ? 'transparent' : v > 70 ? '#f87171' : v < 30 ? '#34d399' : '#a78bfa'
  );

  rsiChart = new Chart(ctx, {
    type: 'line',
    data: {
      labels: dates,
      datasets: [{
        label: 'RSI', data: rsiValues,
        borderColor: '#a78bfa', pointRadius: 0,
        borderWidth: 1.5, tension: 0.3, fill: false
      }]
    },
    options: {
      ...CHART_DEFAULTS,
      scales: {
        ...CHART_DEFAULTS.scales,
        y: {
          ...CHART_DEFAULTS.scales.y,
          min: 0, max: 100,
          ticks: { color: '#64748b', stepSize: 20 }
        }
      },
      plugins: {
        legend: { display: false },
        annotation: {}
      }
    }
  });
}

function buildMacdChart(dates, macdData) {
  if (macdChart) macdChart.destroy();
  const ctx = document.getElementById('macdChart').getContext('2d');

  macdChart = new Chart(ctx, {
    type: 'bar',
    data: {
      labels: dates,
      datasets: [
        {
          label: 'Histogram', type: 'bar', data: macdData.hist,
          backgroundColor: macdData.hist.map(v =>
            v === null ? 'transparent' : v >= 0 ? 'rgba(52,211,153,0.6)' : 'rgba(248,113,113,0.6)'
          ),
          borderWidth: 0
        },
        {
          label: 'MACD', type: 'line', data: macdData.macd,
          borderColor: '#63d2ff', pointRadius: 0, borderWidth: 1.5, fill: false, tension: 0.3
        },
        {
          label: 'Signal', type: 'line', data: macdData.signal,
          borderColor: '#fbbf24', pointRadius: 0, borderWidth: 1.5, fill: false, tension: 0.3
        }
      ]
    },
    options: CHART_DEFAULTS
  });
}

function buildVolumeChart(dates, volumes) {
  if (volumeChart) volumeChart.destroy();
  const ctx = document.getElementById('volumeChart').getContext('2d');
  const avg = volumes.reduce((a, b) => a + b, 0) / volumes.length;

  volumeChart = new Chart(ctx, {
    type: 'bar',
    data: {
      labels: dates,
      datasets: [{
        label: 'Volume', data: volumes,
        backgroundColor: volumes.map(v => v > avg * 1.5
          ? 'rgba(251,191,36,0.7)' : 'rgba(99,210,255,0.35)'),
        borderWidth: 0
      }]
    },
    options: {
      ...CHART_DEFAULTS,
      plugins: {
        legend: { display: false },
        tooltip: {
          callbacks: {
            label: ctx => ` ${(ctx.parsed.y / 1e6).toFixed(1)}M shares`
          }
        }
      }
    }
  });
}

function toggleMA(id) {
  macdState[id] = !macdState[id];
  const badge = document.querySelector(`.badge-${id}`);
  if (badge) badge.classList.toggle('off', !macdState[id]);
  if (!priceChart) return;
  const ds = priceChart.data.datasets.find(d => d.id === id);
  if (ds) {
    ds.hidden = !macdState[id];
    priceChart.update();
  }
}