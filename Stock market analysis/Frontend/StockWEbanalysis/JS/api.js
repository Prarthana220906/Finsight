// ── Configuration ────────────────────────────
const ML_API_BASE  = 'http://localhost:5000';   // Mini Project 2 Flask API
const YF_BASE      = 'https://query1.finance.yahoo.com/v8/finance/chart';

// ── Fetch historical chart data from Yahoo Finance ──
async function fetchChartData(symbol, range = '1y') {
  const url = `${YF_BASE}/${symbol}?interval=1d&range=${range}`;
  try {
    const res  = await fetch(url);
    const json = await res.json();
    const result = json.chart.result[0];
    const quote  = result.indicators.quote[0];
    const meta   = result.meta;

    const dates  = result.timestamp.map(t => new Date(t * 1000).toLocaleDateString('en-IN'));
    const closes = quote.close.map(v => v ? parseFloat(v.toFixed(2)) : null);
    const opens  = quote.open.map(v  => v ? parseFloat(v.toFixed(2)) : null);
    const highs  = quote.high.map(v  => v ? parseFloat(v.toFixed(2)) : null);
    const lows   = quote.low.map(v   => v ? parseFloat(v.toFixed(2)) : null);
    const vols   = quote.volume.map(v => v || 0);

    return { dates, closes, opens, highs, lows, vols, meta };
  } catch (e) {
    console.error('Chart data fetch failed:', e);
    return null;
  }
}

// ── Fetch ML prediction from Mini Project 2 ──
async function fetchMLPrediction(symbol) {
  try {
    const res  = await fetch(`${ML_API_BASE}/predict?symbol=${symbol}`);
    return await res.json();
  } catch (e) {
    console.warn('ML API not available:', e.message);
    return null;
  }
}

// ── Technical indicators (computed in JS) ──
function computeSMA(data, period) {
  return data.map((_, i) => {
    if (i < period - 1) return null;
    const slice = data.slice(i - period + 1, i + 1).filter(v => v !== null);
    return slice.length === period
      ? parseFloat((slice.reduce((a, b) => a + b, 0) / period).toFixed(2))
      : null;
  });
}

function computeEMA(data, period) {
  const k = 2 / (period + 1);
  let ema  = [];
  let prev = null;
  data.forEach((val, i) => {
    if (val === null) { ema.push(null); return; }
    if (prev === null) {
      if (i >= period - 1) {
        const slice = data.slice(0, period).filter(v => v !== null);
        prev = slice.reduce((a, b) => a + b, 0) / slice.length;
        ema.push(parseFloat(prev.toFixed(2)));
      } else {
        ema.push(null);
      }
    } else {
      prev = val * k + prev * (1 - k);
      ema.push(parseFloat(prev.toFixed(2)));
    }
  });
  return ema;
}

function computeRSI(closes, period = 14) {
  const rsi = new Array(closes.length).fill(null);
  for (let i = period; i < closes.length; i++) {
    const slice = closes.slice(i - period, i);
    const gains = [], losses = [];
    slice.forEach((v, j) => {
      if (j === 0) return;
      const diff = v - slice[j - 1];
      diff >= 0 ? gains.push(diff) : losses.push(Math.abs(diff));
    });
    const avgGain = gains.reduce((a, b) => a + b, 0) / period;
    const avgLoss = losses.reduce((a, b) => a + b, 0) / period;
    const rs = avgLoss === 0 ? 100 : avgGain / avgLoss;
    rsi[i] = parseFloat((100 - 100 / (1 + rs)).toFixed(1));
  }
  return rsi;
}

function computeMACD(closes) {
  const ema12   = computeEMA(closes, 12);
  const ema26   = computeEMA(closes, 26);
  const macd    = ema12.map((v, i) => (v !== null && ema26[i] !== null)
    ? parseFloat((v - ema26[i]).toFixed(3)) : null);
  const signal  = computeEMA(macd.filter(v => v !== null), 9);
  const sigFull = new Array(closes.length).fill(null);
  let si = 0;
  macd.forEach((v, i) => { if (v !== null) { sigFull[i] = signal[si++] ?? null; } });
  const hist = macd.map((v, i) => (v !== null && sigFull[i] !== null)
    ? parseFloat((v - sigFull[i]).toFixed(3)) : null);
  return { macd, signal: sigFull, hist };
}
