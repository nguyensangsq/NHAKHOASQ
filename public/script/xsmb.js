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
