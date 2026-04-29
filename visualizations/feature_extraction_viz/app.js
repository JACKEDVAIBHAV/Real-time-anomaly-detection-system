// === 28 Features Definition ===
const FEATURES = [
  { name: 'flow_duration', cat: 'flow', unit: 'μs' },
  { name: 'total_fwd_packets', cat: 'packet_count', unit: 'pkts' },
  { name: 'total_bwd_packets', cat: 'packet_count', unit: 'pkts' },
  { name: 'total_length_fwd_packets', cat: 'packet_size', unit: 'bytes' },
  { name: 'total_length_bwd_packets', cat: 'packet_size', unit: 'bytes' },
  { name: 'fwd_packet_length_max', cat: 'packet_size', unit: 'bytes' },
  { name: 'fwd_packet_length_min', cat: 'packet_size', unit: 'bytes' },
  { name: 'fwd_packet_length_mean', cat: 'packet_size', unit: 'bytes' },
  { name: 'bwd_packet_length_max', cat: 'packet_size', unit: 'bytes' },
  { name: 'bwd_packet_length_min', cat: 'packet_size', unit: 'bytes' },
  { name: 'bwd_packet_length_mean', cat: 'packet_size', unit: 'bytes' },
  { name: 'flow_bytes_per_sec', cat: 'flow', unit: 'B/s' },
  { name: 'flow_packets_per_sec', cat: 'flow', unit: 'pkt/s' },
  { name: 'flow_iat_mean', cat: 'timing', unit: 'μs' },
  { name: 'flow_iat_std', cat: 'timing', unit: 'μs' },
  { name: 'fwd_iat_total', cat: 'timing', unit: 'μs' },
  { name: 'fwd_iat_mean', cat: 'timing', unit: 'μs' },
  { name: 'bwd_iat_total', cat: 'timing', unit: 'μs' },
  { name: 'bwd_iat_mean', cat: 'timing', unit: 'μs' },
  { name: 'psh_flag_count', cat: 'flags', unit: 'count' },
  { name: 'syn_flag_count', cat: 'flags', unit: 'count' },
  { name: 'rst_flag_count', cat: 'flags', unit: 'count' },
  { name: 'ack_flag_count', cat: 'flags', unit: 'count' },
  { name: 'urg_flag_count', cat: 'flags', unit: 'count' },
  { name: 'down_up_ratio', cat: 'flow', unit: 'ratio' },
  { name: 'avg_packet_size', cat: 'packet_size', unit: 'bytes' },
  { name: 'fwd_header_length', cat: 'header', unit: 'bytes' },
  { name: 'bwd_header_length', cat: 'header', unit: 'bytes' },
];

const CATEGORIES = {
  flow: { label: 'Flow-Level Statistics', icon: '🔄', color: '#4f8cff', features: [] },
  packet_count: { label: 'Packet Count Features', icon: '📦', color: '#2ed573', features: [] },
  packet_size: { label: 'Packet Size Features', icon: '📏', color: '#ffa502', features: [] },
  timing: { label: 'Inter-Arrival Time (IAT)', icon: '⏱️', color: '#a855f7', features: [] },
  flags: { label: 'TCP Flag Counters', icon: '🚩', color: '#ff4757', features: [] },
  header: { label: 'Header Length Features', icon: '📋', color: '#00d4ff', features: [] },
};

FEATURES.forEach((f, i) => { f.index = i; CATEGORIES[f.cat].features.push(f); });

// === Taxonomy Section ===
function buildTaxonomy() {
  const grid = document.querySelector('.taxonomy-grid');
  Object.entries(CATEGORIES).forEach(([key, cat]) => {
    const card = document.createElement('div');
    card.className = 'tax-card';
    card.innerHTML = `
      <div class="tax-header">
        <div class="tax-icon" style="background:${cat.color}22;color:${cat.color}">${cat.icon}</div>
        <h4>${cat.label}</h4>
        <span class="tax-count">${cat.features.length} features</span>
      </div>
      <ul class="tax-features">
        ${cat.features.map(f => `<li><span class="feat-idx" style="color:${cat.color}">#${f.index + 1}</span>${f.name}</li>`).join('')}
      </ul>`;
    grid.appendChild(card);
  });
}

// === Feature Bars (Simulation Panel) ===
function buildFeatureBars() {
  const container = document.getElementById('feature-bars');
  FEATURES.forEach((f, i) => {
    const row = document.createElement('div');
    row.className = 'feat-row';
    row.innerHTML = `
      <span class="feat-name" title="${f.name}">${f.name}</span>
      <div class="feat-bar-bg"><div class="feat-bar-fill" id="bar-${i}"></div></div>
      <span class="feat-val" id="val-${i}">0</span>`;
    container.appendChild(row);
  });
}

// === Neural Network Layers ===
function buildNeurons() {
  const counts = { 'input-neurons': 14, 'h1-neurons': 8, 'h2-neurons': 4, 'out-neurons': 1 };
  Object.entries(counts).forEach(([id, n]) => {
    const el = document.getElementById(id);
    for (let i = 0; i < n; i++) {
      const d = document.createElement('div');
      d.className = 'neuron' + (id === 'out-neurons' ? ' output-neuron' : '');
      el.appendChild(d);
    }
    if (id === 'input-neurons') {
      const dots = document.createElement('div');
      dots.style.cssText = 'font-size:11px;color:#5a5a7a;letter-spacing:2px;margin:2px 0';
      dots.textContent = '···';
      el.insertBefore(dots, el.children[7]);
    }
  });
}

// === Traffic Simulation ===
const SIM = { running: false, mode: 'idle', interval: null, tick: 0 };

function randIP() {
  return `${Math.floor(Math.random()*223)+1}.${Math.floor(Math.random()*255)}.${Math.floor(Math.random()*255)}.${Math.floor(Math.random()*254)+1}`;
}
function randPort() { return Math.floor(Math.random() * 60000) + 1024; }

function generateNormalFeatures() {
  return {
    flow_duration: 500000 + Math.random() * 2000000,
    total_fwd_packets: Math.floor(3 + Math.random() * 15),
    total_bwd_packets: Math.floor(2 + Math.random() * 12),
    total_length_fwd_packets: Math.floor(200 + Math.random() * 2000),
    total_length_bwd_packets: Math.floor(150 + Math.random() * 1500),
    fwd_packet_length_max: Math.floor(100 + Math.random() * 400),
    fwd_packet_length_min: Math.floor(40 + Math.random() * 60),
    fwd_packet_length_mean: 80 + Math.random() * 200,
    bwd_packet_length_max: Math.floor(80 + Math.random() * 350),
    bwd_packet_length_min: Math.floor(30 + Math.random() * 50),
    bwd_packet_length_mean: 60 + Math.random() * 180,
    flow_bytes_per_sec: 500 + Math.random() * 5000,
    flow_packets_per_sec: 5 + Math.random() * 30,
    flow_iat_mean: 30000 + Math.random() * 200000,
    flow_iat_std: 5000 + Math.random() * 80000,
    fwd_iat_total: 100000 + Math.random() * 500000,
    fwd_iat_mean: 40000 + Math.random() * 150000,
    bwd_iat_total: 80000 + Math.random() * 400000,
    bwd_iat_mean: 35000 + Math.random() * 120000,
    psh_flag_count: Math.floor(Math.random() * 5),
    syn_flag_count: Math.floor(Math.random() * 2),
    rst_flag_count: 0,
    ack_flag_count: Math.floor(2 + Math.random() * 10),
    urg_flag_count: 0,
    down_up_ratio: 0.5 + Math.random() * 1.0,
    avg_packet_size: 80 + Math.random() * 250,
    fwd_header_length: Math.floor(100 + Math.random() * 300),
    bwd_header_length: Math.floor(80 + Math.random() * 250),
  };
}

function generateAttackFeatures() {
  const attacks = ['ddos', 'portscan', 'bruteforce'];
  const type = attacks[Math.floor(Math.random() * attacks.length)];
  const f = generateNormalFeatures();
  if (type === 'ddos') {
    f.total_fwd_packets = Math.floor(500 + Math.random() * 5000);
    f.flow_packets_per_sec = 800 + Math.random() * 9000;
    f.flow_bytes_per_sec = 50000 + Math.random() * 500000;
    f.flow_duration = 10000 + Math.random() * 100000;
    f.flow_iat_mean = 100 + Math.random() * 1000;
    f.syn_flag_count = Math.floor(50 + Math.random() * 500);
    f.avg_packet_size = 40 + Math.random() * 60;
  } else if (type === 'portscan') {
    f.total_fwd_packets = Math.floor(100 + Math.random() * 500);
    f.total_bwd_packets = Math.floor(0 + Math.random() * 3);
    f.syn_flag_count = Math.floor(80 + Math.random() * 300);
    f.rst_flag_count = Math.floor(60 + Math.random() * 200);
    f.fwd_packet_length_mean = 40 + Math.random() * 20;
    f.down_up_ratio = Math.random() * 0.1;
  } else {
    f.total_fwd_packets = Math.floor(200 + Math.random() * 1000);
    f.flow_packets_per_sec = 100 + Math.random() * 2000;
    f.psh_flag_count = Math.floor(50 + Math.random() * 200);
    f.ack_flag_count = Math.floor(100 + Math.random() * 500);
    f.fwd_iat_mean = 500 + Math.random() * 5000;
  }
  f._attack_type = type;
  return f;
}

// Normalization ranges for bar display
const NORM = {
  flow_duration: 5000000, total_fwd_packets: 5000, total_bwd_packets: 3000,
  total_length_fwd_packets: 50000, total_length_bwd_packets: 30000,
  fwd_packet_length_max: 1500, fwd_packet_length_min: 200, fwd_packet_length_mean: 500,
  bwd_packet_length_max: 1200, bwd_packet_length_min: 150, bwd_packet_length_mean: 400,
  flow_bytes_per_sec: 500000, flow_packets_per_sec: 10000,
  flow_iat_mean: 500000, flow_iat_std: 200000,
  fwd_iat_total: 1000000, fwd_iat_mean: 300000,
  bwd_iat_total: 800000, bwd_iat_mean: 250000,
  psh_flag_count: 300, syn_flag_count: 500, rst_flag_count: 300, ack_flag_count: 600, urg_flag_count: 10,
  down_up_ratio: 3, avg_packet_size: 500,
  fwd_header_length: 1000, bwd_header_length: 800,
};

function computeScore(features, isAttack) {
  // Simulate DNN output: anomaly score 0-1
  if (isAttack) return 0.75 + Math.random() * 0.24;
  return 0.05 + Math.random() * 0.35;
}

function updateBars(features, isAttack) {
  FEATURES.forEach((f, i) => {
    const val = features[f.name] || 0;
    const pct = Math.min((val / NORM[f.name]) * 100, 100);
    const bar = document.getElementById(`bar-${i}`);
    const valEl = document.getElementById(`val-${i}`);
    bar.style.width = pct + '%';
    bar.className = 'feat-bar-fill' + (isAttack ? ' attack-bar' : '');
    valEl.textContent = val >= 1000 ? (val / 1000).toFixed(1) + 'k' : val.toFixed(1);
  });
}

function addPacketLine(isAttack) {
  const stream = document.getElementById('packet-stream');
  const proto = Math.random() > 0.3 ? 'TCP' : 'UDP';
  const src = randIP() + ':' + randPort();
  const dst = randIP() + ':' + (isAttack ? (Math.random() > 0.5 ? 22 : 80) : randPort());
  const len = isAttack ? Math.floor(40 + Math.random() * 60) : Math.floor(60 + Math.random() * 1400);
  const flags = proto === 'TCP' ? (isAttack ? ' [SYN]' : ' [ACK,PSH]') : '';

  const line = document.createElement('div');
  line.className = `pkt-line ${proto.toLowerCase()} ${isAttack ? 'attack' : ''}`;
  const time = new Date().toISOString().slice(11, 23);
  line.innerHTML = `<span style="color:#5a5a7a">${time}</span> ${proto} ${src} → ${dst} len=${len}${flags}`;
  stream.prepend(line);

  // Keep max 80 lines
  while (stream.children.length > 80) stream.removeChild(stream.lastChild);
}

function updateGauge(score) {
  const maxDash = 251.2;
  const fill = document.getElementById('gauge-fill');
  const valEl = document.getElementById('gauge-value');
  const labelEl = document.getElementById('gauge-label');
  const resultEl = document.getElementById('detection-result');

  fill.setAttribute('stroke-dasharray', `${score * maxDash} ${maxDash}`);
  valEl.textContent = score.toFixed(2);

  if (score > 0.7) {
    valEl.className = 'gauge-value danger';
    resultEl.className = 'detection-result anomaly';
    resultEl.textContent = '⚠ ANOMALY DETECTED';
  } else {
    valEl.className = 'gauge-value';
    resultEl.className = 'detection-result normal';
    resultEl.textContent = '✓ Normal Traffic';
  }
}

function simulationTick() {
  const isAttack = SIM.mode === 'attack';
  const features = isAttack ? generateAttackFeatures() : generateNormalFeatures();

  // Packets
  const pktCount = isAttack ? Math.floor(3 + Math.random() * 5) : Math.floor(1 + Math.random() * 2);
  for (let i = 0; i < pktCount; i++) addPacketLine(isAttack);

  // Feature bars
  updateBars(features, isAttack);

  // Score
  const score = computeScore(features, isAttack);
  updateGauge(score);

  // Flow info
  const info = document.getElementById('flow-info');
  info.innerHTML = `Flow: ${randIP()}:${randPort()} ↔ ${randIP()}:${isAttack ? 80 : randPort()}<br>` +
    `Protocol: ${Math.random() > 0.3 ? 'TCP' : 'UDP'}<br>` +
    `Packets: ${features.total_fwd_packets} fwd / ${features.total_bwd_packets} bwd<br>` +
    `Duration: ${(features.flow_duration / 1e6).toFixed(2)}s` +
    (isAttack ? `<br><span style="color:#ff4757">Type: ${features._attack_type || 'unknown'}</span>` : '');

  SIM.tick++;
}

function startSim(mode) {
  stopSim();
  SIM.mode = mode;
  SIM.running = true;
  SIM.tick = 0;

  const status = document.getElementById('sim-status');
  status.textContent = mode === 'attack' ? 'ATTACK SIMULATION' : 'NORMAL TRAFFIC';
  status.className = 'sim-status ' + (mode === 'attack' ? 'attack' : 'normal');

  simulationTick();
  SIM.interval = setInterval(simulationTick, mode === 'attack' ? 600 : 1200);
}

function stopSim() {
  if (SIM.interval) clearInterval(SIM.interval);
  SIM.running = false;
  SIM.interval = null;
}

function resetSim() {
  stopSim();
  SIM.mode = 'idle';
  document.getElementById('sim-status').textContent = 'IDLE';
  document.getElementById('sim-status').className = 'sim-status idle';
  document.getElementById('packet-stream').innerHTML = '';
  document.getElementById('detection-result').textContent = 'Waiting...';
  document.getElementById('detection-result').className = 'detection-result';
  document.getElementById('flow-info').innerHTML = '';
  document.getElementById('gauge-fill').setAttribute('stroke-dasharray', '0 251.2');
  document.getElementById('gauge-value').textContent = '0.00';
  document.getElementById('gauge-value').className = 'gauge-value';
  FEATURES.forEach((_, i) => {
    document.getElementById(`bar-${i}`).style.width = '0%';
    document.getElementById(`val-${i}`).textContent = '0';
  });
}

// === Heatmap ===
function drawHeatmap() {
  const canvas = document.getElementById('heatmap-canvas');
  const ctx = canvas.getContext('2d');
  const W = canvas.width, H = canvas.height;
  const pad = { top: 30, bottom: 60, left: 10, right: 20 };
  const barW = Math.floor((W - pad.left - pad.right) / 28) - 2;
  const barGroupW = barW * 2 + 6;
  const totalW = barGroupW * 28;
  canvas.width = Math.max(W, totalW + pad.left + pad.right + 20);

  ctx.fillStyle = '#161638';
  ctx.fillRect(0, 0, canvas.width, H);

  // Generate synthetic normal and attack distributions
  const normalVals = FEATURES.map(() => 0.15 + Math.random() * 0.35);
  const attackVals = FEATURES.map((f) => {
    if (['syn_flag_count','rst_flag_count','total_fwd_packets','flow_packets_per_sec','flow_bytes_per_sec','psh_flag_count'].includes(f.name))
      return 0.6 + Math.random() * 0.38;
    if (['flow_iat_mean','flow_duration','bwd_iat_mean','fwd_iat_mean'].includes(f.name))
      return 0.05 + Math.random() * 0.15;
    return 0.2 + Math.random() * 0.4;
  });

  const chartH = H - pad.top - pad.bottom;

  FEATURES.forEach((f, i) => {
    const x = pad.left + i * barGroupW + 10;

    // Normal bar
    const nh = normalVals[i] * chartH;
    ctx.fillStyle = '#4f8cff';
    ctx.fillRect(x, pad.top + chartH - nh, barW, nh);

    // Attack bar
    const ah = attackVals[i] * chartH;
    ctx.fillStyle = '#ff4757';
    ctx.fillRect(x + barW + 2, pad.top + chartH - ah, barW, ah);

    // Label
    ctx.save();
    ctx.translate(x + barW, H - pad.bottom + 8);
    ctx.rotate(-Math.PI / 3);
    ctx.fillStyle = '#8888aa';
    ctx.font = '9px "JetBrains Mono", monospace';
    ctx.fillText(f.name.replace(/_/g, '_'), 0, 0);
    ctx.restore();
  });
}

// === Init ===
document.addEventListener('DOMContentLoaded', () => {
  buildTaxonomy();
  buildFeatureBars();
  buildNeurons();
  drawHeatmap();

  document.getElementById('btn-normal').addEventListener('click', () => startSim('normal'));
  document.getElementById('btn-attack').addEventListener('click', () => startSim('attack'));
  document.getElementById('btn-reset').addEventListener('click', resetSim);
});
