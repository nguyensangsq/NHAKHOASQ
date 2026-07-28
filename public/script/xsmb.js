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

function renderCauResult(srcNum, srcPos, offset, window, cases) {
  const posLabel = {
    any:'bất kỳ giải', db:'Đặc biệt', g1:'Giải Nhất',
    g2:'Giải Nhì', g3:'Giải Ba', g4:'Giải Tư',
    g5:'Giải Năm', g6:'Giải Sáu', g7:'Giải Bảy'
  };

  if (cases.length === 0) {
    return `<div class="alert alert-warning">
      Số <strong>${srcNum}</strong> không xuất hiện ở <strong>${posLabel[srcPos]}</strong>
      trong ${window} ngày gần nhất. Thử mở rộng cửa sổ hoặc đổi vị trí.
    </div>`;
  }

  // Đếm tần suất lô ở ngày hôm sau (offset)
  const freq = {};
  for (let i = 0; i < 100; i++) freq[i.toString().padStart(2,'0')] = 0;
  for (const c of cases) {
    for (const lo of c.nextLo) freq[lo]++;
  }

  const sorted  = Object.entries(freq).sort((a, b) => b[1] - a[1]);
  const top5    = sorted.slice(0, 5).filter(([,c]) => c > 0);
  const n       = cases.length;

  // Màu badge theo tỉ lệ
  function badgeCls(cnt) {
    const r = cnt / n;
    if (r >= 0.6) return 'bg-danger';
    if (r >= 0.4) return 'bg-warning text-dark';
    if (r >= 0.25) return 'bg-info text-dark';
    return 'bg-secondary';
  }

  // Cảnh báo mẫu nhỏ
  const sampleWarn = n < 5
    ? `<div class="alert alert-warning py-2 small mb-3">
        ⚠️ Chỉ có <strong>${n} lần</strong> — mẫu quá nhỏ, kết quả mang tính tham khảo, chưa đủ căn cứ thống kê.
       </div>`
    : '';

  // Bảng các trường hợp
  const tableRows = cases.map(c => {
    const highlight = c.nextLo.includes(srcNum) ? 'table-success' : '';
    return `<tr class="${highlight}">
      <td>${fmtDate(c.date)}</td>
      <td class="mono text-danger fw-bold">${c.srcDB}</td>
      <td class="mono small">${c.srcG7}</td>
      <td class="mono text-danger fw-bold">${c.nextDB}</td>
      <td class="mono small">${c.nextG7}</td>
      <td class="mono small text-muted">${c.nextLo.slice(0,10).join(' ')}</td>
    </tr>`;
  }).join('');

  const top5html = top5.map(([num, cnt]) =>
    `<span class="badge ${badgeCls(cnt)} me-2 fs-6">${num}
      <small class="fw-normal">${cnt}/${n} = ${Math.round(cnt/n*100)}%</small>
    </span>`
  ).join('');

  return `
    <div class="mb-3">
      <strong>Số ${srcNum}</strong> xuất hiện ở <strong>${posLabel[srcPos]}</strong>:
      <span class="badge bg-primary ms-1">${n} lần / ${window} ngày</span>
      ${n < 5 ? '<span class="badge bg-warning text-dark ms-1">Mẫu nhỏ</span>' : ''}
    </div>
    ${sampleWarn}

    <div class="card mb-3">
      <div class="card-header fw-bold">
        Lô xuất hiện nhiều nhất ở <strong>+${offset} ngày sau</strong> (trong ${n} lần)
      </div>
      <div class="card-body">
        ${top5html || '<span class="text-muted">Không đủ dữ liệu</span>'}
        <div class="mt-2 small text-muted">
          Nền kỳ vọng mỗi lô: ~${Math.round(27/100*100)}% (27 số/100 ô mỗi kỳ).
          Chỉ đáng chú ý khi tỉ lệ <strong>cao hơn rõ rệt</strong> và mẫu <strong>≥ 5 lần</strong>.
        </div>
      </div>
    </div>

    <div class="table-responsive">
      <table class="table table-sm table-bordered table-hover">
        <thead class="table-dark">
          <tr>
            <th>Ngày nguồn</th>
            <th>ĐB hôm đó</th>
            <th>G7 hôm đó</th>
            <th>ĐB +${offset} ngày</th>
            <th>G7 +${offset} ngày</th>
            <th>Lô hôm sau (đầu)</th>
          </tr>
        </thead>
        <tbody>${tableRows}</tbody>
      </table>
    </div>
    <p class="text-muted small">🟢 Hàng xanh = hôm sau số <strong>${srcNum}</strong> tiếp tục xuất hiện.</p>
  `;
}

document.getElementById('btn-cau').addEventListener('click', async () => {
  const srcRaw = document.getElementById('cau-src-num').value.trim();
  const srcPos = document.getElementById('cau-src-pos').value;
  const window = parseInt(document.getElementById('cau-window').value);
  const offset = parseInt(document.getElementById('cau-offset').value);
  const area   = document.getElementById('cau-area');

  if (!srcRaw || !/^\d{1,2}$/.test(srcRaw)) {
    area.innerHTML = '<div class="alert alert-danger">Nhập đúng 2 chữ số (00–99).</div>';
    return;
  }
  const srcNum = srcRaw.padStart(2, '0');
  area.innerHTML = '<div class="text-muted p-2">Đang tìm kiếm...</div>';

  try {
    const rows   = await loadData();
    const recent = rows.slice(-window);
    const cases  = [];

    for (let i = 0; i < recent.length - offset; i++) {
      const row     = recent[i];
      const loSet   = getLoByPos(row, srcPos);
      if (!loSet.has(srcNum)) continue;

      const nextRow = recent[i + offset];
      const s = rowSummary(row);
      const ns = rowSummary(nextRow);

      cases.push({
        date:   row.date,
        srcDB:  s.db,
        srcG7:  s.g7,
        nextDB: ns.db,
        nextG7: ns.g7,
        nextLo: ns.lo
      });
    }

    area.innerHTML = renderCauResult(srcNum, srcPos, offset, window, cases);
  } catch (e) {
    area.innerHTML = `<div class="alert alert-danger">Lỗi: ${e.message}</div>`;
  }
});
