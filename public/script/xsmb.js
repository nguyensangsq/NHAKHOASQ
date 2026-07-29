// Nguồn dữ liệu: github.com/khiemdoan/vietnam-lottery-xsmb-analysis (tự cập nhật hàng ngày)
const DATA_URL = 'https://raw.githubusercontent.com/khiemdoan/vietnam-lottery-xsmb-analysis/main/data/xsmb.csv';

let _data = null;

// ── Đọc & phân tích CSV ───────────────────────────────────────────────────────

function parseCSV(text) {
  const lines = text.trim().split('\n');
  return lines.slice(1).map(line => {
    const v = line.split(',');
    return {
      date:    v[0],
      special: v[1],
      prize1:  v[2],
      prize2:  [v[3], v[4]],
      prize3:  [v[5], v[6], v[7], v[8], v[9], v[10]],
      prize4:  [v[11], v[12], v[13], v[14]],
      prize5:  [v[15], v[16], v[17], v[18], v[19], v[20]],
      prize6:  [v[21], v[22], v[23]],
      prize7:  [v[24], v[25], v[26], v[27]]
    };
  });
}

function pad(n, len) {
  return String(n).padStart(len, '0');
}

// Tất cả 27 số của một kỳ (có padding)
function allNums(row) {
  return [
    pad(row.special, 5), pad(row.prize1, 5),
    ...row.prize2.map(n => pad(n, 5)),
    ...row.prize3.map(n => pad(n, 5)),
    ...row.prize4.map(n => pad(n, 4)),
    ...row.prize5.map(n => pad(n, 4)),
    ...row.prize6.map(n => pad(n, 3)),
    ...row.prize7.map(n => pad(n, 2))
  ];
}

// Lô 2 số cuối của tất cả giải
function getLo(row) {
  return allNums(row).map(n => n.slice(-2));
}

async function loadData() {
  if (_data) return _data;
  const resp = await fetch(DATA_URL);
  if (!resp.ok) throw new Error(`Không thể tải dữ liệu (HTTP ${resp.status})`);
  const text = await resp.text();
  _data = parseCSV(text);
  return _data;
}

function fmtDate(d) {
  // YYYY-MM-DD → DD/MM/YYYY
  return d.split('-').reverse().join('/');
}

// ── Render kết quả một kỳ ─────────────────────────────────────────────────────

function renderResultTable(row) {
  const prizes = [
    { label: 'Đặc biệt', cls: 'table-danger', nums: [pad(row.special, 5)], big: true },
    { label: 'Nhất',     cls: '',             nums: [pad(row.prize1, 5)] },
    { label: 'Nhì',      cls: '',             nums: row.prize2.map(n => pad(n, 5)) },
    { label: 'Ba',       cls: '',             nums: row.prize3.map(n => pad(n, 5)) },
    { label: 'Tư',       cls: '',             nums: row.prize4.map(n => pad(n, 4)) },
    { label: 'Năm',      cls: '',             nums: row.prize5.map(n => pad(n, 4)) },
    { label: 'Sáu',      cls: '',             nums: row.prize6.map(n => pad(n, 3)) },
    { label: 'Bảy',      cls: '',             nums: row.prize7.map(n => pad(n, 2)) }
  ];

  const rows = prizes.map(p => {
    const nums = p.nums.map(n =>
      p.big
        ? `<span class="prize-db">${n}</span>`
        : `<span class="mono me-2">${n}</span>`
    ).join(' ');
    return `<tr class="${p.cls}">
      <td style="width:90px"><strong>${p.label}</strong></td>
      <td>${nums}</td>
    </tr>`;
  }).join('');

  const lo = getLo(row);
  const deNum = pad(row.special, 5).slice(-2);

  return `
    <h5 class="mb-3">Kết quả XSMB — ${fmtDate(row.date)}</h5>
    <table class="table table-bordered table-sm" style="max-width:620px">
      <tbody>${rows}</tbody>
    </table>
    <div class="d-flex gap-3 flex-wrap mt-2">
      <span class="text-muted small">🎯 Đề: <strong class="text-danger">${deNum}</strong></span>
      <span class="text-muted small">🎲 27 lô: <strong class="mono">${lo.join(' ')}</strong></span>
    </div>
  `;
}

// ── Render bảng lịch sử ───────────────────────────────────────────────────────

function renderHistoryTable(rows) {
  const body = [...rows].reverse().map(row => {
    const lo7 = row.prize7.map(n => pad(n, 2)).join(' ');
    const de  = pad(row.special, 5).slice(-2);
    return `<tr>
      <td>${fmtDate(row.date)}</td>
      <td class="text-danger fw-bold mono">${pad(row.special, 5)}</td>
      <td class="text-danger mono">${de}</td>
      <td class="mono">${pad(row.prize1, 5)}</td>
      <td class="mono small text-muted">${lo7}</td>
    </tr>`;
  }).join('');

  return `
    <table class="table table-sm table-striped table-hover table-bordered">
      <thead class="table-dark">
        <tr>
          <th>Ngày</th>
          <th>Đặc biệt</th>
          <th>Đề (2 cuối)</th>
          <th>Giải nhất</th>
          <th>Giải bảy</th>
        </tr>
      </thead>
      <tbody>${body}</tbody>
    </table>
  `;
}

// ── Thống kê tần suất lô ─────────────────────────────────────────────────────

function calcFreq(rows) {
  const freq = {};
  for (let i = 0; i < 100; i++) freq[i.toString().padStart(2, '0')] = 0;
  for (const row of rows) {
    for (const lo of getLo(row)) freq[lo]++;
  }
  return freq;
}

function renderFreqGrid(freq, nDays, nKy) {
  const vals = Object.values(freq);
  const maxF = Math.max(...vals), minF = Math.min(...vals);
  const range = maxF - minF || 1;

  let grid = '<div>';
  for (let i = 0; i < 100; i++) {
    const num = i.toString().padStart(2, '0');
    const cnt = freq[num];
    const t   = (cnt - minF) / range;
    // Xanh lam → Đỏ theo tần suất
    const r = Math.round(70  + t * 185);
    const g = Math.round(130 - t * 110);
    const b = Math.round(180 - t * 160);
    const fg = t > 0.5 ? '#fff' : '#212529';
    if (i % 10 === 0) grid += '<div class="d-flex">';
    grid += `<div class="grid-cell" style="background:rgb(${r},${g},${b});color:${fg}" title="${num}: ${cnt} lần">
      <div>${num}</div>
      <div style="font-size:0.6em">${cnt}</div>
    </div>`;
    if (i % 10 === 9) grid += '</div>';
  }
  grid += '</div>';

  const sorted = Object.entries(freq).sort((a, b) => b[1] - a[1]);
  const top10  = sorted.slice(0, 10).map(([n, c]) =>
    `<span class="badge bg-danger me-1">${n} <small>(${c})</small></span>`).join('');
  const low10  = sorted.slice(-10).map(([n, c]) =>
    `<span class="badge bg-secondary me-1">${n} <small>(${c})</small></span>`).join('');

  return `
    <p class="text-muted mb-2">Tần suất lô 2 số trong <strong>${nDays} ngày</strong> gần nhất
      (<strong>${nKy} kỳ</strong>, mỗi kỳ 27 số lô).</p>
    ${grid}
    <div class="mt-3 p-3 bg-white rounded border">
      <div class="mb-2"><strong>🔴 Ra nhiều nhất (top 10):</strong><br>${top10}</div>
      <div><strong>⚪ Ra ít nhất — lô gan (top 10):</strong><br>${low10}</div>
    </div>
    <div class="alert alert-info mt-3 small mb-0">
      ⚠️ <strong>Lưu ý:</strong> Đây là thống kê mô tả lịch sử —
      không có giá trị dự đoán. Mỗi kỳ xổ số là sự kiện <strong>độc lập</strong>.
    </div>
  `;
}

// ── Khởi tạo ─────────────────────────────────────────────────────────────────

const todayISO = new Date().toISOString().split('T')[0];
document.getElementById('result-date').value = todayISO;

// Tự động tải kết quả khi mở trang
(async () => {
  const area = document.getElementById('result-area');
  try {
    const rows = await loadData();
    const row  = rows.find(r => r.date === todayISO) ?? rows[rows.length - 1];
    area.innerHTML = renderResultTable(row);
  } catch (e) {
    area.innerHTML = `<div class="alert alert-danger">Lỗi tải dữ liệu: ${e.message}</div>`;
  }
})();

document.getElementById('btn-load').addEventListener('click', async () => {
  const dateVal = document.getElementById('result-date').value;
  const area    = document.getElementById('result-area');
  area.innerHTML = '<div class="text-muted p-2">Đang tải...</div>';
  try {
    const rows = await loadData();
    const row  = rows.find(r => r.date === dateVal);
    area.innerHTML = row
      ? renderResultTable(row)
      : '<div class="alert alert-warning">Không có dữ liệu cho ngày này (kết quả chưa được cập nhật).</div>';
  } catch (e) {
    area.innerHTML = `<div class="alert alert-danger">Lỗi: ${e.message}</div>`;
  }
});

document.getElementById('btn-history').addEventListener('click', async () => {
  const days = parseInt(document.getElementById('history-days').value);
  const area = document.getElementById('history-area');
  area.innerHTML = '<div class="text-muted p-2">Đang tải...</div>';
  try {
    const rows = await loadData();
    area.innerHTML = renderHistoryTable(rows.slice(-days));
  } catch (e) {
    area.innerHTML = `<div class="alert alert-danger">Lỗi: ${e.message}</div>`;
  }
});

document.getElementById('btn-stats').addEventListener('click', async () => {
  const days = parseInt(document.getElementById('stats-days').value);
  const area = document.getElementById('stats-area');
  area.innerHTML = '<div class="text-muted p-2">Đang tính...</div>';
  try {
    const rows   = await loadData();
    const recent = rows.slice(-days);
    const freq   = calcFreq(recent);
    area.innerHTML = renderFreqGrid(freq, days, recent.length);
  } catch (e) {
    area.innerHTML = `<div class="alert alert-danger">Lỗi: ${e.message}</div>`;
  }
});

// ── Soi Cầu ──────────────────────────────────────────────────────────────────

// Lấy tập hợp lô 2 số từ một row theo vị trí giải được chọn
function getLoByPos(row, pos) {
  const sets = {
    any: () => getLo(row),
    db:  () => [pad(row.special, 5).slice(-2)],
    g1:  () => [pad(row.prize1,  5).slice(-2)],
    g2:  () => row.prize2.map(n => pad(n, 5).slice(-2)),
    g3:  () => row.prize3.map(n => pad(n, 5).slice(-2)),
    g4:  () => row.prize4.map(n => pad(n, 4).slice(-2)),
    g5:  () => row.prize5.map(n => pad(n, 4).slice(-2)),
    g6:  () => row.prize6.map(n => pad(n, 3).slice(-2)),
    g7:  () => row.prize7.map(n => pad(n, 2).slice(-2)),
  };
  return new Set((sets[pos] || sets.any)());
}

// Render kết quả tóm tắt một row (dùng trong bảng soi cầu)
function rowSummary(row) {
  return {
    db:  pad(row.special, 5),
    g1:  pad(row.prize1,  5),
    g7:  row.prize7.map(n => pad(n, 2)).join(' '),
    lo:  getLo(row)
  };
}

function renderCauResult(srcNum, srcPos, offset, winDays, cases, allRows) {
  const posLabel = {
    any:'bất kỳ giải', db:'Đặc biệt', g1:'Giải Nhất',
    g2:'Giải Nhì', g3:'Giải Ba', g4:'Giải Tư',
    g5:'Giải Năm', g6:'Giải Sáu', g7:'Giải Bảy'
  };

  if (cases.length === 0) {
    return `<div class="alert alert-warning">
      Số <strong>${srcNum}</strong> không xuất hiện ở <strong>${posLabel[srcPos]}</strong>
      trong ${winDays} ngày gần nhất. Thử mở rộng cửa sổ hoặc đổi vị trí.
    </div>`;
  }

  const n = cases.length;

  // Tính baseline thật từ toàn bộ lịch sử
  const baseFreq = {};
  for (let i = 0; i < 100; i++) baseFreq[i.toString().padStart(2,'0')] = 0;
  for (const row of allRows) for (const lo of getLo(row)) baseFreq[lo]++;
  const totalRows = allRows.length;

  // Đếm tần suất lô ở ngày hôm sau trong các cases
  const hitFreq = {};
  for (let i = 0; i < 100; i++) hitFreq[i.toString().padStart(2,'0')] = 0;
  for (const c of cases) for (const lo of c.nextLo) hitFreq[lo]++;

  // Tính Lift cho mỗi số, lọc ứng viên có triển vọng
  const candidates = Object.entries(hitFreq).map(([num, hits]) => {
    const rate     = hits / n;
    const baseline = (baseFreq[num] || 0) / totalRows;
    const lift     = baseline > 0 ? rate / baseline : 0;
    return { num, hits, rate, baseline, lift };
  }).filter(c => c.hits >= 2 && c.lift > 1.0)
    .sort((a, b) => b.lift - a.lift);

  const top3 = candidates.slice(0, 3);

  // Xếp loại mức độ tin cậy
  function conf(c) {
    if (n >= 8 && c.lift >= 1.5)  return { label:'Cao',         cls:'success',  icon:'🟢' };
    if (n >= 5 && c.lift >= 1.25) return { label:'Trung bình',  cls:'warning',  icon:'🟡' };
    return                               { label:'Thấp',         cls:'secondary',icon:'⚪' };
  }

  // Card ứng viên
  const candidateSection = top3.length === 0
    ? `<div class="alert alert-secondary mb-3">
         Không có ứng viên nổi bật (cần Lift > 1.0 và ≥ 2 lần trùng).
         Thử mở rộng cửa sổ hoặc chọn vị trí khác.
       </div>`
    : `<div class="row g-2 mb-3">
        ${top3.map((c, idx) => {
          const cf   = conf(c);
          const rank = ['🥇','🥈','🥉'][idx];
          const txtCls = cf.cls === 'warning' ? 'text-dark' : 'text-white';
          return `<div class="col-auto">
            <div class="card h-100 border-${cf.cls} text-center shadow-sm" style="min-width:140px">
              <div class="card-header bg-${cf.cls} ${txtCls} py-1 small fw-bold">
                ${rank} Ứng viên ${idx+1} &nbsp;${cf.icon} ${cf.label}
              </div>
              <div class="card-body py-3 px-2">
                <div class="mono fw-bold text-danger" style="font-size:2.6em;line-height:1">${c.num}</div>
                <div class="mt-1 small">
                  <span class="text-dark fw-bold">${c.hits}/${n}</span>
                  <span class="text-muted"> = ${Math.round(c.rate*100)}%</span>
                </div>
                <div class="small text-muted">Nền: ${Math.round(c.baseline*100)}%</div>
                <div class="mt-1">
                  <span class="badge bg-${cf.cls} ${txtCls}">Lift ${c.lift.toFixed(2)}×</span>
                </div>
              </div>
            </div>
          </div>`;
        }).join('')}
      </div>
      <div class="small text-muted mb-3">
        <strong>Lift</strong> = tỉ lệ xuất hiện sau trigger ÷ nền thống kê.
        Lift 1.5× nghĩa là xác suất cao hơn 50% so với ngày bình thường.
        Cần Lift ≥ 1.5 <em>và</em> ≥ 8 lần để có căn cứ rõ.
      </div>`;

  // Cảnh báo mẫu nhỏ
  const sampleWarn = n < 5
    ? `<div class="alert alert-warning py-2 small mb-3">
        ⚠️ Chỉ <strong>${n} lần</strong> — mẫu nhỏ, quan sát tham khảo thôi, chưa đủ độ tin cậy thống kê.
       </div>`
    : '';

  // Bảng chi tiết — in đậm các số ứng viên
  const top3Nums = new Set(top3.map(c => c.num));
  const tableRows = cases.map(c => {
    const hasCandidate = c.nextLo.some(lo => top3Nums.has(lo));
    const rowCls       = hasCandidate ? 'table-success' : '';
    const loHtml       = c.nextLo.map(lo =>
      top3Nums.has(lo)
        ? `<strong class="text-danger">[${lo}]</strong>`
        : `<span class="text-muted">${lo}</span>`
    ).join(' ');
    return `<tr class="${rowCls}">
      <td>${fmtDate(c.date)}</td>
      <td class="mono text-danger fw-bold">${c.srcDB}</td>
      <td class="mono small">${c.srcG7}</td>
      <td class="mono text-danger fw-bold">${c.nextDB}</td>
      <td class="mono small">${c.nextG7}</td>
      <td class="mono small">${loHtml}</td>
    </tr>`;
  }).join('');

  return `
    <div class="d-flex align-items-center gap-2 mb-3 flex-wrap">
      <span>Số <strong class="mono fs-5">${srcNum}</strong> tại <strong>${posLabel[srcPos]}</strong></span>
      <span class="badge bg-primary">Xuất hiện ${n} lần / ${winDays} ngày</span>
      <span class="text-muted small">→ +${offset} ngày sau</span>
    </div>
    ${sampleWarn}

    <div class="fw-bold mb-2">Ứng viên lô ngày +${offset} (trong 27 giải):</div>
    ${candidateSection}

    <details>
      <summary class="text-muted small" style="cursor:pointer">
        Xem bảng chi tiết ${n} lần ▾
      </summary>
      <div class="table-responsive mt-2">
        <table class="table table-sm table-bordered table-hover">
          <thead class="table-dark">
            <tr>
              <th>Ngày nguồn</th><th>ĐB hôm đó</th><th>G7 hôm đó</th>
              <th>ĐB +${offset}</th><th>G7 +${offset}</th>
              <th>Lô hôm sau (<span class="text-danger fw-bold">[ứng viên]</span>)</th>
            </tr>
          </thead>
          <tbody>${tableRows}</tbody>
        </table>
      </div>
      <p class="text-muted small mt-1">🟢 Hàng xanh = ít nhất 1 ứng viên xuất hiện hôm sau.</p>
    </details>
  `;
}

document.getElementById('btn-cau').addEventListener('click', async () => {
  const srcRaw  = document.getElementById('cau-src-num').value.trim();
  const srcPos  = document.getElementById('cau-src-pos').value;
  const winDays = parseInt(document.getElementById('cau-window').value);
  const offset  = parseInt(document.getElementById('cau-offset').value);
  const area    = document.getElementById('cau-area');

  if (!srcRaw || !/^\d{1,2}$/.test(srcRaw)) {
    area.innerHTML = '<div class="alert alert-danger">Nhập đúng 2 chữ số (00–99).</div>';
    return;
  }
  const srcNum = srcRaw.padStart(2, '0');
  area.innerHTML = '<div class="text-muted p-2">Đang tìm kiếm...</div>';

  try {
    const allRows = await loadData();
    const recent  = allRows.slice(-winDays);
    const cases   = [];

    for (let i = 0; i < recent.length - offset; i++) {
      const row    = recent[i];
      const loSet  = getLoByPos(row, srcPos);
      if (!loSet.has(srcNum)) continue;

      const nextRow = recent[i + offset];
      const s       = rowSummary(row);
      const ns      = rowSummary(nextRow);

      cases.push({
        date:   row.date,
        srcDB:  s.db,
        srcG7:  s.g7,
        nextDB: ns.db,
        nextG7: ns.g7,
        nextLo: ns.lo
      });
    }

    area.innerHTML = renderCauResult(srcNum, srcPos, offset, winDays, cases, allRows);
  } catch (e) {
    area.innerHTML = `<div class="alert alert-danger">Lỗi: ${e.message}</div>`;
  }
});

// ── Tham Chiếu — tổng hợp 7 tín hiệu ────────────────────────────────────────

function computeReference(allRows, baseDate) {
  // baseDate: YYYY-MM-DD — kỳ "hôm nay" để lấy trigger
  const idx = baseDate
    ? allRows.findIndex(r => r.date === baseDate)
    : allRows.length - 1;
  if (idx < 10) return null;

  const today   = allRows[idx];
  const history = allRows.slice(0, idx);   // lịch sử trước ngày trigger
  const N       = history.length;
  const next    = allRows[idx + 1] ?? null; // kết quả ngày hôm sau (nếu có)

  const todayLoArr = getLo(today);
  const todayLoSet = new Set(todayLoArr);
  const allLo      = Array.from({length: 100}, (_, i) => i.toString().padStart(2, '0'));

  // Tiền tính mảng lô cho mỗi ngày lịch sử (tránh gọi lại nhiều lần)
  const histLo = history.map(r => getLo(r));

  // Chỉ mục ngược: lô → danh sách index ngày có lô đó
  const loIdx = {};
  for (const lo of allLo) loIdx[lo] = [];
  for (let i = 0; i < N; i++)
    for (const lo of histLo[i]) loIdx[lo].push(i);

  // Baseline toàn lịch sử
  const baseCnt = {};
  for (const lo of allLo) baseCnt[lo] = 0;
  for (let i = 0; i < N; i++) for (const lo of histLo[i]) baseCnt[lo]++;
  const baseRate = lo => baseCnt[lo] / N;

  const scores = {}, sigs = {};
  for (const lo of allLo) { scores[lo] = 0; sigs[lo] = []; }

  // Khoảng cách "gan" cho từng lô
  const lastSeen = {};
  for (let i = 0; i < N; i++) for (const lo of histLo[i]) lastSeen[lo] = i;
  const gapOf = lo => N - (lastSeen[lo] ?? -1);

  // S1 — Lô Gan
  for (const lo of allLo) {
    if (todayLoSet.has(lo)) continue;
    const gap = gapOf(lo);
    if (gap >= 5) {
      scores[lo] += Math.min(gap / 20, 3.0);
      sigs[lo].push(`Gan ${gap}ngày`);
    }
  }

  // S2 — Lô Nóng 14 ngày
  const cnt14 = {};
  for (const lo of allLo) cnt14[lo] = 0;
  for (const row of histLo.slice(-14)) for (const lo of row) cnt14[lo]++;
  const avg14 = 14 * 27 / 100;
  for (const lo of allLo) {
    if (todayLoSet.has(lo)) continue;
    const w = (cnt14[lo] - avg14) / Math.max(avg14, 1) * 1.5;
    if (w > 0.3) { scores[lo] += w; sigs[lo].push(`Nóng ${cnt14[lo]}lần/14ngày`); }
  }

  // S3 — Pair Lift (từng trigger lô → target lô ngày sau)
  const pairH = {}, pairT = {};
  for (const lo of allLo) { pairH[lo] = 0; pairT[lo] = 0; }
  for (const a of todayLoSet) {
    const days = loIdx[a] || [];
    for (const i of days) {
      if (i + 1 >= N) continue;
      const nextLoSet = new Set(histLo[i + 1]);
      for (const bk of allLo) {
        pairT[bk]++;
        if (nextLoSet.has(bk)) pairH[bk]++;
      }
    }
  }
  for (const bk of allLo) {
    if (todayLoSet.has(bk) || pairT[bk] < 80) continue;
    const lift = (pairH[bk] / pairT[bk]) / Math.max(baseRate(bk), 0.001);
    if (lift > 1.08) {
      scores[bk] += (lift - 1) * 2.5;
      sigs[bk].push(`Lift ${lift.toFixed(2)}×`);
    }
  }

  // S4 — Đầu hot 30 ngày
  const dauC = {};
  for (let d = 0; d < 10; d++) dauC[d] = 0;
  for (const row of histLo.slice(-30)) for (const lo of row) dauC[+lo[0]]++;
  const todayDau  = new Set(todayLoArr.map(lo => lo[0]));
  const dauHot    = Object.entries(dauC).sort((a,b)=>b[1]-a[1]).map(([d])=>d).filter(d=>!todayDau.has(d)).slice(0,2);
  for (const d of dauHot)
    for (let t = 0; t < 10; t++) {
      const lo = `${d}${t}`;
      if (!todayLoSet.has(lo)) { scores[lo] += 0.8; sigs[lo].push(`Đầu hot: ${d}x`); }
    }

  // S5 — Đuôi hot 30 ngày
  const duoiC = {};
  for (let d = 0; d < 10; d++) duoiC[d] = 0;
  for (const row of histLo.slice(-30)) for (const lo of row) duoiC[+lo[1]]++;
  const todayDuoi = new Set(todayLoArr.map(lo => lo[1]));
  const duoiHot   = Object.entries(duoiC).sort((a,b)=>b[1]-a[1]).map(([d])=>d).filter(d=>!todayDuoi.has(d)).slice(0,2);
  for (const d of duoiHot)
    for (let h = 0; h < 10; h++) {
      const lo = `${h}${d}`;
      if (!todayLoSet.has(lo)) { scores[lo] += 0.8; sigs[lo].push(`Đuôi hot: x${d}`); }
    }

  // S6 — Ghép Giải Đặc Biệt
  const dbLo2  = pad(today.special, 5).slice(-2);
  const dbDuoi = dbLo2[1];
  const dbDau  = dbLo2[0];
  for (let x = 0; x < 10; x++) {
    for (const lo of [`${x}${dbDuoi}`, `${dbDuoi}${x}`]) {
      if (!todayLoSet.has(lo) && lo !== dbLo2) {
        scores[lo] += 0.5;
        sigs[lo].push(`ĐB ghép: ${dbLo2}`);
      }
    }
  }

  // S7 — Lô kép gan (00 11 22 … 99)
  for (let d = 0; d < 10; d++) {
    const lo = `${d}${d}`;
    if (todayLoSet.has(lo)) continue;
    const gap = gapOf(lo);
    if (gap > 5) { scores[lo] += 1.0; sigs[lo].push(`Kép gan ${gap}ngày`); }
  }

  // Tổng hợp, sắp xếp
  const candidates = allLo
    .filter(lo => !todayLoSet.has(lo) && scores[lo] > 0)
    .map(lo => ({ lo, sc: scores[lo], sigs: sigs[lo] }))
    .sort((a, b) => b.sc - a.sc);

  // Chi tiết phụ cho render
  const ganList  = allLo.filter(lo=>!todayLoSet.has(lo))
    .map(lo=>({lo, gap: gapOf(lo)})).sort((a,b)=>b.gap-a.gap).slice(0,10);
  const hot14List= allLo.filter(lo=>!todayLoSet.has(lo))
    .map(lo=>({lo, cnt: cnt14[lo]})).sort((a,b)=>b.cnt-a.cnt).slice(0,10);
  const kepList  = Array.from({length:10},(_,d)=>`${d}${d}`)
    .filter(lo=>!todayLoSet.has(lo))
    .map(lo=>({lo, gap: gapOf(lo)})).sort((a,b)=>b.gap-a.gap);

  // Kiểm chứng ngược (nếu có kết quả ngày hôm sau)
  let verification = null;
  if (next) {
    const nextLoSet = new Set(getLo(next));
    const top5 = candidates.slice(0, 5).map(c => c.lo);
    const hits  = top5.filter(lo => nextLoSet.has(lo));
    verification = { nextDate: next.date, top5, hits };
  }

  return { today, todayLo: todayLoArr, todayLoSet,
    candidates, ganList, hot14List, kepList,
    dbLo2, dbDuoi, dbDau, dauHot, duoiHot, verification };
}

function renderReference(data) {
  if (!data) return '<div class="alert alert-warning">Không đủ dữ liệu cho ngày này.</div>';

  const { today, todayLo, candidates, ganList, hot14List,
          kepList, dbLo2, dbDuoi, dbDau, dauHot, duoiHot, verification } = data;

  // Ngày hôm sau
  const [yy, mm, dd] = today.date.split('-').map(Number);
  const dt = new Date(yy, mm - 1, dd + 1);
  const tomorrow = `${dt.getDate().toString().padStart(2,'0')}/${(dt.getMonth()+1).toString().padStart(2,'0')}/${dt.getFullYear()}`;

  const top5 = candidates.slice(0, 5);

  const top5Html = top5.map((c, i) => {
    const color = ['#dc3545','#e07b00','#198754','#0d6efd','#6f42c1'][i];
    const mainSig = c.sigs.slice(0,2).join(' · ');
    return `<div class="text-center px-3 py-2">
      <div style="font-size:2.4em;font-weight:900;font-family:monospace;color:${color};line-height:1">${c.lo}</div>
      <div style="font-size:0.68em;color:#6c757d;margin-top:2px">${mainSig}</div>
    </div>`;
  }).join('<div style="border-left:1px solid #dee2e6;margin:8px 0"></div>');

  const candRows = candidates.slice(0, 20).map((c, i) => {
    const sigBadges = c.sigs.slice(0, 4).map(s =>
      `<span class="badge rounded-pill bg-light text-dark border me-1" style="font-size:0.7em">${s}</span>`
    ).join('');
    const hi = i < 5 ? 'fw-bold text-danger' : (i < 10 ? 'text-dark' : 'text-muted');
    return `<tr>
      <td class="text-center text-muted small">${i+1}</td>
      <td class="mono fs-5 ${hi}">${c.lo}</td>
      <td class="mono text-end">${c.sc.toFixed(1)}</td>
      <td>${sigBadges}</td>
    </tr>`;
  }).join('');

  const ganBadges = ganList.slice(0,8).map(({lo,gap}) =>
    `<span class="badge bg-secondary me-1 mb-1">${lo}<small class="ms-1 opacity-75">${gap}ngày</small></span>`
  ).join('');

  const hotBadges = hot14List.slice(0,8).map(({lo,cnt}) =>
    `<span class="badge bg-danger me-1 mb-1">${lo}<small class="ms-1 opacity-75">${cnt}×</small></span>`
  ).join('');

  const kepBadges = kepList.map(({lo,gap}) =>
    `<span class="badge bg-dark me-1 mb-1">${lo}<small class="ms-1 opacity-75">${gap}ngày</small></span>`
  ).join('') || '<span class="text-muted small">Tất cả lô kép đã về gần đây</span>';

  const duoiXArr = Array.from({length:10},(_,h)=>`${h}${dbDuoi}`).filter(lo=>!data.todayLoSet.has(lo));
  const xDuoiArr = Array.from({length:10},(_,t)=>`${dbDuoi}${t}`).filter(lo=>!data.todayLoSet.has(lo));

  const verifyHtml = verification
    ? `<div class="alert ${verification.hits.length > 0 ? 'alert-success' : 'alert-secondary'} py-2 mb-3 small">
        📋 <strong>Kiểm chứng ngày ${fmtDate(verification.nextDate)}:</strong>
        Top 5 dự đoán: <strong class="mono">${verification.top5.join(' ')}</strong> →
        Trúng <strong>${verification.hits.length}/5</strong>
        ${verification.hits.length > 0 ? `(<span class="text-success fw-bold">${verification.hits.join(', ')}</span>)` : ''}
      </div>`
    : '';

  return `
    <div class="card mb-3 border-warning shadow-sm">
      <div class="card-header bg-warning text-dark d-flex justify-content-between align-items-center">
        <strong>🎯 Tham chiếu cho ngày ${tomorrow}</strong>
        <span class="small opacity-75">Dựa trên: ${fmtDate(today.date)}</span>
      </div>
      <div class="card-body py-2">
        <div class="small text-muted">
          ĐB hôm nay: <strong class="text-danger mono">${pad(today.special,5)}</strong>
          &nbsp;·&nbsp; Đề: <strong class="text-danger">${dbLo2}</strong>
          &nbsp;·&nbsp; 27 lô: <span class="mono">${todayLo.join(' ')}</span>
        </div>
      </div>
    </div>

    ${verifyHtml}

    <div class="card mb-3 shadow-sm">
      <div class="card-header fw-bold">🏆 Top 5 ứng viên tổng hợp</div>
      <div class="card-body p-2">
        <div class="d-flex justify-content-center align-items-stretch flex-wrap gap-1 py-2 mb-3" style="border:1px solid #dee2e6;border-radius:8px;background:#fafafa">
          ${top5Html}
        </div>
        <div class="table-responsive">
          <table class="table table-sm table-hover mb-0">
            <thead class="table-light">
              <tr><th style="width:32px">#</th><th>Lô</th><th class="text-end">Điểm</th><th>Tín hiệu</th></tr>
            </thead>
            <tbody>${candRows}</tbody>
          </table>
        </div>
      </div>
    </div>

    <div class="row g-3 mb-3">
      <div class="col-sm-6">
        <div class="card h-100 shadow-sm">
          <div class="card-header fw-bold py-2">⏳ Lô Gan <small class="fw-normal text-muted">(lâu chưa về)</small></div>
          <div class="card-body py-2">${ganBadges}</div>
        </div>
      </div>
      <div class="col-sm-6">
        <div class="card h-100 shadow-sm">
          <div class="card-header fw-bold py-2">🔥 Lô Nóng <small class="fw-normal text-muted">(14 ngày gần nhất)</small></div>
          <div class="card-body py-2">${hotBadges}</div>
        </div>
      </div>
    </div>

    <div class="row g-3 mb-3">
      <div class="col-sm-6">
        <div class="card h-100 shadow-sm">
          <div class="card-header fw-bold py-2">🎯 Ghép Đặc Biệt <small class="fw-normal text-muted">${pad(today.special,5)} → đuôi ${dbDuoi}</small></div>
          <div class="card-body py-2">
            <div class="small mb-1">Đuôi <strong>${dbDuoi}</strong> (x${dbDuoi}): ${duoiXArr.map(lo=>`<span class="badge bg-light text-dark border me-1">${lo}</span>`).join('')}</div>
            <div class="small mb-1">Đầu <strong>${dbDuoi}</strong> (${dbDuoi}x): ${xDuoiArr.map(lo=>`<span class="badge bg-light text-dark border me-1">${lo}</span>`).join('')}</div>
            ${dauHot.length ? `<div class="small text-muted mt-2">Đầu hot 30ngày: <strong>${dauHot.map(d=>d+'x').join(', ')}</strong></div>` : ''}
            ${duoiHot.length ? `<div class="small text-muted">Đuôi hot 30ngày: <strong>${duoiHot.map(d=>'x'+d).join(', ')}</strong></div>` : ''}
          </div>
        </div>
      </div>
      <div class="col-sm-6">
        <div class="card h-100 shadow-sm">
          <div class="card-header fw-bold py-2">🎰 Lô Kép Gan <small class="fw-normal text-muted">(00 11 22…99)</small></div>
          <div class="card-body py-2">${kepBadges}</div>
        </div>
      </div>
    </div>

    <div class="alert alert-light border small mb-0 text-muted">
      ⚠️ <strong>Mục đích giải trí:</strong> Tín hiệu tổng hợp từ thống kê lịch sử
      (tần suất, lô gan, cặp lô, ghép vị trí). Backtest 295 ngày cho thấy Lift ~1.0 — không có phương pháp
      nào đảm bảo kết quả. Chơi có trách nhiệm.
    </div>
  `;
}

document.getElementById('btn-ref').addEventListener('click', async () => {
  const area     = document.getElementById('ref-area');
  const dateVal  = document.getElementById('ref-date').value || null;
  area.innerHTML = '<div class="text-muted p-3 text-center">⏳ Đang tính toán...</div>';
  try {
    const allRows = await loadData();
    const data    = computeReference(allRows, dateVal);
    area.innerHTML = renderReference(data);
  } catch (e) {
    area.innerHTML = `<div class="alert alert-danger">Lỗi: ${e.message}</div>`;
  }
});
