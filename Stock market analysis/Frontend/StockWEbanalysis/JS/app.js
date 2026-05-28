// ── Live clock ────────────────────────────
setInterval(() => {
  const el = document.getElementById('clock');
  if (el) el.textContent = new Date().toLocaleTimeString('en-IN');
}, 1000);

// ── KPI helpers ───────────────────────────
function setKPI(id, value, colorClass = '') {
  const el = document.getElementById(id);
  if (!el) return;
  el.textContent = value;
  el.style.color = colorClass === 'green' ? '#34d399'
                 : colorClass === 'red'   ? '#f87171'
                 : colorClass === 'amber' ? '#fbbf24'
                 : '#e2e8f0';
}

function formatVolume(v) {
  if (v >= 1e9) return (v / 1e9).toFixed(1) + 'B';
  if (v >= 1e6) return (v / 1e6).toFixed(1) + 'M';
  if (v >= 1e3) return (v / 1e3).toFixed(1) + 'K';
  return v.toString();
}

// ── RSI badge coloring ────────────────────
function updateRsiBadge(rsiValues) {
  const last = rsiValues.filter(v => v !== null).at(-1);
  const badge = document.getElementById('rsiBadge');
  if (!badge || last === undefined) return;
  badge.textContent = last.toFixed(1);
  badge.style.color = last > 70 ? '#f87171' : last < 30 ? '#34d399' : '#a78bfa';
}

// ── Main load function ────────────────────
async function loadDashboard() {
  const symbol = (document.getElementById('symbolInput').value || 'AAPL').toUpperCase().trim();
  const range  = document.getElementById('rangeSelect').value;

  document.getElementById('symbolInput').value = symbol;
  document.getElementById('priceChartTitle').textContent = `${symbol} — Price chart`;

  // 1. Fetch chart data
  const data = await fetchChartData(symbol, range);
  if (!data) {
    alert('Could not load data. Check symbol and internet connection.');
    return;
  }

  const { dates, closes, opens, highs, lows, vols, meta } = data;

  // 2. Update KPI cards
  const price      = meta.regularMarketPrice;
  const prevClose  = meta.chartPreviousClose;
  const change     = price - prevClose;
  const changePct  = (change / prevClose * 100);
  const changeStr  = `${change >= 0 ? '+' : ''}$${change.toFixed(2)} (${changePct.toFixed(2)}%)`;

  setKPI('kpiPrice',  `$${price.toFixed(2)}`);
  setKPI('kpiChange', changeStr, change >= 0 ? 'green' : 'red');
  setKPI('kpi52High', `$${meta.fiftyTwoWeekHigh?.toFixed(2) ?? '—'}`);
  setKPI('kpi52Low',  `$${meta.fiftyTwoWeekLow?.toFixed(2)  ?? '—'}`);
  setKPI('kpiVolume', formatVolume(meta.regularMarketVolume ?? 0));

  // 3. Compute indicators
  const sma20  = computeSMA(closes, 20);
  const sma50  = computeSMA(closes, 50);
  const ema12  = computeEMA(closes, 12);
  const rsi    = computeRSI(closes);
  const macd   = computeMACD(closes);

  // 4. Build all charts
  buildPriceChart(dates, closes, sma20, sma50, ema12);
  buildRsiChart(dates, rsi);
  buildMacdChart(dates, macd);
  buildVolumeChart(dates, vols);
  updateRsiBadge(rsi);

  // 5. Fetch ML prediction (Mini Project 2)
  const ml = await fetchMLPrediction(symbol);
  if (ml && !ml.error) {
    const sig   = ml.rf_signal;
    const color = sig === 'BUY' ? 'green' : sig === 'SELL' ? 'red' : 'amber';
    setKPI('kpiSignal', `${sig} (${ml.rf_confidence}%)`, color);
  } else {
    setKPI('kpiSignal', 'API offline', 'amber');
  }
}

// ── Run on page load ──────────────────────
loadDashboard();