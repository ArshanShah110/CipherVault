// ── Tab Switching ──────────────────────────────────────────
function switchTab(name) {
  document.querySelectorAll('.tab-content').forEach(el => el.classList.remove('active'));
  document.querySelectorAll('.tab-btn').forEach(el => el.classList.remove('active'));
  document.getElementById('tab-' + name).classList.add('active');
  event.currentTarget.classList.add('active');
}

// ── Loader ─────────────────────────────────────────────────
function showLoader() { document.getElementById('loader').classList.remove('hidden'); }
function hideLoader() { document.getElementById('loader').classList.add('hidden'); }

// ── Fetch Helper ───────────────────────────────────────────
async function apiFetch(url) {
  showLoader();
  try {
    const res = await fetch(url);
    const json = await res.json();
    hideLoader();
    if (!json.success) throw new Error(json.error || 'Unknown error');
    return json.data;
  } catch (e) {
    hideLoader();
    alert('Error: ' + e.message);
    return null;
  }
}

// ══════════════════════════════════════════════════════════
// Q1: TORNADO CASH
// ══════════════════════════════════════════════════════════
async function runTornado() {
  const data = await apiFetch('/api/tornado');
  if (!data) return;

  document.getElementById('tornado-result').classList.remove('hidden');

  // Deposits
  const depEl = document.getElementById('tornado-deposits');
  depEl.innerHTML = data.deposits.map(d => `
    <div class="info-card success">
      <div class="user">👤 ${d.user}</div>
      <div class="row"><span class="lbl">Secret</span><span class="val">${d.secret_preview}</span></div>
      <div class="row"><span class="lbl">Commitment</span><span class="val">${d.commitment}</span></div>
      <div class="row"><span class="lbl">Nullifier</span><span class="val">${d.nullifier}</span></div>
      <div class="row"><span class="lbl">Pool Size</span><span class="val">${d.pool_size} commitments</span></div>
      <span class="badge green">✅ Deposited</span>
    </div>
  `).join('');

  // Pool
  const poolEl = document.getElementById('tornado-pool');
  poolEl.innerHTML = data.pool.map((c, i) => `
    <div class="pool-item">[${i+1}] ${c}</div>
  `).join('') + `<div class="pool-note">⚠️ Only hashes visible — secrets are hidden. Withdrawal cannot be linked to any deposit!</div>`;

  // Withdrawals
  const wdEl = document.getElementById('tornado-withdrawals');
  wdEl.innerHTML = data.withdrawals.map(w => `
    <div class="info-card ${w.success ? 'success' : 'fail'}">
      <div class="user">👤 ${w.user}</div>
      <div class="row"><span class="lbl">Commitment</span><span class="val">${w.commitment}</span></div>
      <div class="row"><span class="lbl">Nullifier</span><span class="val">${w.nullifier}</span></div>
      <div class="row"><span class="lbl">Result</span><span class="val">${w.message}</span></div>
      <span class="badge ${w.success ? 'green' : 'red'}">${w.success ? '✅ Success' : '❌ Failed'}</span>
    </div>
  `).join('');

  // Attacks
  const atkEl = document.getElementById('tornado-attacks');
  const ds = data.double_spend;
  const fk = data.fake_attack;
  atkEl.innerHTML = `
    <div class="info-card attack">
      <div class="user">🔁 Double Spend Attempt — ${ds.user}</div>
      <div class="row"><span class="lbl">Nullifier</span><span class="val">${ds.nullifier}</span></div>
      <div class="row"><span class="lbl">Result</span><span class="val">${ds.message}</span></div>
      <span class="badge red">❌ Attack Blocked</span>
    </div>
    <div class="info-card attack">
      <div class="user">👿 Fake Secret Attack — ${fk.user}</div>
      <div class="row"><span class="lbl">Nullifier</span><span class="val">${fk.nullifier}</span></div>
      <div class="row"><span class="lbl">Result</span><span class="val">${fk.message}</span></div>
      <span class="badge red">❌ Attack Blocked</span>
    </div>
  `;
}

// ══════════════════════════════════════════════════════════
// Q2 PART 1: PIN ZKP
// ══════════════════════════════════════════════════════════
async function runPinZKP() {
  const data = await apiFetch('/api/pin-zkp');
  if (!data) return;

  document.getElementById('pin-result').classList.remove('hidden');

  document.getElementById('pin-honest').textContent = `${data.honest_pass}/100`;
  document.getElementById('pin-cheat').textContent  = `${data.cheat_pass}/100`;
  document.getElementById('pin-prob').textContent   = data.cheat_probability;

  // Rounds table
  const tbody = document.getElementById('pin-rounds');
  tbody.innerHTML = data.rounds_preview.map(r => `
    <tr>
      <td>#${r.round}</td>
      <td style="color: var(--green)">${r.honest}</td>
      <td style="color: ${r.cheater.includes('Pass') ? 'var(--yellow)' : 'var(--red)'}">${r.cheater}</td>
    </tr>
  `).join('');

  // Explanation
  const expEl = document.getElementById('pin-explanation');
  expEl.innerHTML = data.explanation.map((e, i) => `
    <div class="exp-item">
      <span class="exp-num">${i+1}.</span>
      <span>${e}</span>
    </div>
  `).join('');
}

// ══════════════════════════════════════════════════════════
// Q2 PART 2: MERKLE TREE
// ══════════════════════════════════════════════════════════
async function runMerkle() {
  const data = await apiFetch('/api/merkle');
  if (!data) return;

  document.getElementById('merkle-result').classList.remove('hidden');

  // Tree display
  const treeEl = document.getElementById('merkle-tree-display');
  treeEl.innerHTML = [...data.tree_display].reverse().map(layer => `
    <div class="tree-layer">
      <div class="tree-layer-label">${layer.label} — ${layer.nodes.length} node(s)</div>
      <div class="tree-nodes">
        ${layer.nodes.map(n => `<div class="tree-node ${layer.label === 'ROOT' ? 'root-node' : ''}">${n}</div>`).join('')}
      </div>
    </div>
  `).join('');

  // Verifications
  const verEl = document.getElementById('merkle-verifications');
  verEl.innerHTML = data.verifications.map(v => `
    <div class="verify-card">
      <div class="v-title">Leaf Index ${v.leaf_index}</div>
      <div class="v-row"><span class="v-lbl">Deposit</span><span>${v.deposit}</span></div>
      <div class="v-row"><span class="v-lbl">Proof Steps</span><span>${v.proof_steps} sibling hashes</span></div>
      <div class="v-row"><span class="v-lbl">Result</span><span>${v.message}</span></div>
      <span class="badge green">✅ Verified</span>
    </div>
  `).join('');

  // Fake attack
  const fa = data.fake_attack;
  document.getElementById('merkle-attack').innerHTML = `
    <div class="info-card attack">
      <div class="user">👿 Attacker tries fake leaf</div>
      <div class="row"><span class="lbl">Fake Leaf</span><span class="val">${fa.leaf}</span></div>
      <div class="row"><span class="lbl">Result</span><span class="val">${fa.message}</span></div>
      <span class="badge red">❌ Attack Blocked</span>
    </div>
  `;

  // Anonymity answer
  const ans = data.anonymity_answer;
  const ansEl = document.getElementById('merkle-answer');
  ansEl.innerHTML = `
    <div class="exp-item" style="margin-bottom:14px">
      <span class="exp-num">Q.</span>
      <span style="color:var(--yellow); font-weight:600">${ans.question}</span>
    </div>
    <div class="exp-item" style="margin-bottom:14px">
      <span class="exp-num">A.</span>
      <span style="color:var(--green); font-weight:700; font-size:1.1rem">${ans.answer} — An outsider CANNOT determine which leaf was spent.</span>
    </div>
    ${ans.reasons.map((r, i) => `
      <div class="exp-item">
        <span class="exp-num">${i+1}.</span>
        <span>${r}</span>
      </div>
    `).join('')}
  `;
}