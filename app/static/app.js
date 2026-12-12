'use strict';

const $ = (id) => document.getElementById(id);
let state = { system: null, printers: [], jobs: [] };
let pickedFile = null;
let cardFrontImg = null;
let cardBackImg = null;

function toast(msg, kind = '') {
  const el = document.createElement('div');
  el.className = `toast ${kind}`;
  el.textContent = msg;
  $('toasts').appendChild(el);
  setTimeout(() => el.remove(), 3500);
}

async function copyText(text) {
  let ok = false;
  if (window.isSecureContext && navigator.clipboard?.writeText) {
    try {
      await navigator.clipboard.writeText(text);
      ok = true;
    } catch { ok = false; }
  }
  if (!ok) {
    const ta = document.createElement('textarea');
    ta.value = text;
    ta.setAttribute('readonly', '');
    ta.style.cssText = 'position:fixed;top:0;left:-9999px;opacity:0';
    document.body.appendChild(ta);
    ta.focus();
    ta.select();
    ta.setSelectionRange(0, text.length);
    try { ok = document.execCommand('copy'); } catch { ok = false; }
    document.body.removeChild(ta);
  }
  toast(ok ? 'Đã sao chép địa chỉ IPP' : 'Không sao chép tự động được, hãy bôi đen địa chỉ', ok ? 'ok' : 'err');
}

function fmtUptime(s) {
  const d = Math.floor(s / 86400), h = Math.floor((s % 86400) / 3600), m = Math.floor((s % 3600) / 60);
  return d ? `${d} ngày ${h}g ${m}p` : `${h}g ${m}p`;
}

function setPill(el, label, status) {
  el.className = 'pill ' + (status === 'active' ? 'ok' : status === 'failed' ? 'err' : 'warn');
  el.innerHTML = `<span class="dot"></span>${label}`;
}

function switchTab(name) {
  document.querySelectorAll('.tab').forEach((b) => b.classList.toggle('on', b.dataset.tab === name));
  document.querySelectorAll('.panel').forEach((p) => p.classList.toggle('on', p.id === `tab-${name}`));
  if (name === 'add') void scanDevices();
}

async function api(path, opts = {}) {
  const r = await fetch(path, opts);
  const j = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(j.error || `HTTP ${r.status}`);
  return j;
}

function renderState() {
  const sys = state.system;
  if (!sys) return;

  const defPrinter = state.printers.find((p) => p.default) || state.printers[0];
  document.title = defPrinter
    ? `${defPrinter.name} · AirPrint Linux`
    : `${sys.hostname} · AirPrint Linux`;

  $('brandSub').textContent = `${sys.board} · ${sys.ip}`;
  $('footVer').textContent = sys.version;
  $('cupsAdminLink').href = `http://${location.hostname}:631/`;
  $('pageHeading').textContent = defPrinter ? defPrinter.name : `Trạm in ${sys.hostname}`;
  $('hostSubtitle').textContent = `${sys.os} · ${sys.arch} · IP ${sys.ip} · Uptime ${fmtUptime(sys.uptime_s)}`;

  setPill($('cupsPill'), 'CUPS', sys.services.cups);
  setPill($('avahiPill'), 'AirPrint', sys.services.avahi);

  $('quickMetrics').innerHTML = [
    sys.temp_c != null ? `<span class="pill ${sys.temp_c > 75 ? 'warn' : 'ok'}">CPU ${sys.temp_c}°C</span>` : '',
    `<span class="pill">RAM ${sys.mem_used_mb}/${sys.mem_total_mb} MB</span>`,
    `<span class="pill">Ổ trống ${sys.disk_free_gb} GB</span>`,
  ].join('');

  // Printers grid & selects
  $('printerCount').textContent = String(state.printers.length);
  const prevSel = $('selPrinter').value;
  const prevCardSel = $('cardPrinter').value;
  const optsHtml = state.printers.length
    ? state.printers.map((p) => `<option value="${esc(p.name)}">${esc(p.name)}${p.default ? ' (Mặc định)' : ''}</option>`).join('')
    : '<option value="">Chưa có máy in</option>';
  $('selPrinter').innerHTML = optsHtml;
  $('cardPrinter').innerHTML = optsHtml;
  if (prevSel && state.printers.some((p) => p.name === prevSel)) $('selPrinter').value = prevSel;
  else if (defPrinter) $('selPrinter').value = defPrinter.name;
  if (prevCardSel && state.printers.some((p) => p.name === prevCardSel)) $('cardPrinter').value = prevCardSel;
  else if (defPrinter) $('cardPrinter').value = defPrinter.name;

  if (!state.printers.length) {
    $('printerGrid').innerHTML = '<div class="empty">Chưa có máy in nào trong CUPS. Cắm máy in USB vào box rồi bấm <b>+ Thêm máy in USB</b>.</div>';
  } else {
    $('printerGrid').innerHTML = state.printers.map((p) => {
      const tone = p.state === 'processing' ? 'busy' : p.state === 'stopped' ? 'err' : 'ok';
      const stLabel = p.state === 'processing' ? 'Đang in' : p.state === 'stopped' ? 'Tạm dừng' : 'Sẵn sàng';
      return `
        <div class="p-card ${p.default ? 'default' : ''}">
          <div class="row">
            <div class="grow">
              <div class="p-name">${esc(p.name)} ${p.default ? '<span class="pill ok">Mặc định</span>' : ''}</div>
              <div class="muted small">${esc(p.description || p.location || 'CUPS Shared Printer')}</div>
            </div>
            <span class="pill ${tone}"><span class="dot"></span>${stLabel}</span>
          </div>
          <div class="p-uri mono">${esc(p.uri || '—')}</div>
          ${p.reason ? `<div class="small" style="color:var(--warn)">Cảnh báo: ${esc(p.reason)}</div>` : ''}
          <div class="ipp-box">
            <code title="${esc(p.ipp_url)}">${esc(p.ipp_url)}</code>
            <button class="btn" data-copy="${esc(p.ipp_url)}">Chép IPP</button>
          </div>
          <div class="row">
            <button class="btn primary" data-act="test" data-name="${esc(p.name)}">In trang thử</button>
            ${!p.default ? `<button class="btn" data-act="default" data-name="${esc(p.name)}">Đặt mặc định</button>` : ''}
            <button class="btn" data-act="${p.state === 'stopped' ? 'enable' : 'pause'}" data-name="${esc(p.name)}">${p.state === 'stopped' ? 'Kích hoạt lại' : 'Tạm dừng'}</button>
            <button class="btn" data-act="clear" data-name="${esc(p.name)}">Xóa hàng đợi</button>
            <button class="btn danger" data-act="delete" data-name="${esc(p.name)}">Xóa</button>
          </div>
        </div>
      `;
    }).join('');
  }

  // Jobs list
  if (!state.jobs.length) {
    $('jobsList').innerHTML = '<div class="empty">Chưa có lệnh in nào trong hàng đợi.</div>';
  } else {
    $('jobsList').innerHTML = state.jobs.map((j) => `
      <div class="job-row">
        <div class="grow">
          <div><b>${esc(j.id)}</b> · <span class="pill ${j.state === 'active' ? 'busy' : 'ok'}">${j.state === 'active' ? 'Đang xử lý' : 'Hoàn tất'}</span></div>
          <div class="muted small">${esc(j.user)} · ${esc(j.size)} B · ${esc(j.time)}</div>
        </div>
        ${j.state === 'active' ? `<button class="btn danger" data-cancel="${esc(j.id)}">Hủy</button>` : ''}
      </div>
    `).join('');
  }

  // System details
  $('sysDetails').innerHTML = [
    ['Board / Kiến trúc', `${sys.board} (${sys.arch}, ${sys.cpus} nhân)`],
    ['Hệ điều hành', `${sys.os} · Kernel ${sys.kernel}`],
    ['Địa chỉ LAN / Web', `http://${sys.ip}:${sys.port}`],
    ['CUPS Admin / IPP', `http://${sys.ip}:631`],
    ['RAM / Ổ đĩa trống', `${sys.mem_used_mb} / ${sys.mem_total_mb} MB · Trống ${sys.disk_free_gb}/${sys.disk_total_gb} GB`],
    ['Nhiệt độ CPU', sys.temp_c != null ? `${sys.temp_c} °C` : 'Không có cảm biến'],
    ['Dịch vụ CUPS / Avahi', `${sys.services.cups} / ${sys.services.avahi}`],
  ].map(([k, v]) => `<div class="kv"><span class="muted">${esc(k)}</span><b class="mono">${esc(v)}</b></div>`).join('');

  $('gadgetInfo').innerHTML = [
    ['Bộ điều khiển USB OTG (UDC)', sys.udc.length ? sys.udc.join(', ') : 'Không phát hiện UDC trên board này'],
    ['Thiết bị /dev/g_printer0', sys.gadget_ready ? 'Đã sẵn sàng (đang chạy)' : 'Chưa kích hoạt'],
    ['Dịch vụ airprint-usb-gadget', sys.services.usb_gadget],
  ].map(([k, v]) => `<div class="kv"><span class="muted">${esc(k)}</span><b class="mono">${esc(v)}</b></div>`).join('');

  $('usbList').textContent = sys.usb_devices.length
    ? sys.usb_devices.join('\n')
    : '(Chưa phát hiện thiết bị USB ngoài nào đang cắm)';
}

function esc(s) {
  return String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
}

async function refresh() {
  try {
    state = await api('/api/state');
    renderState();
  } catch (e) {
    toast(`Mất kết nối tới máy chủ: ${e.message}`, 'err');
  }
}

async function scanDevices() {
  $('discoveredList').innerHTML = '<div class="empty">Đang quét cổng USB và mạng LAN…</div>';
  try {
    const { devices } = await api('/api/discover');
    if (!devices.length) {
      $('discoveredList').innerHTML = '<div class="empty">Chưa thấy máy in nào. Hãy kiểm tra cáp USB và nguồn máy in rồi bấm Quét lại.</div>';
      await loadDrivers('');
      return;
    }
    $('discoveredList').innerHTML = devices.map((d, i) => `
      <div class="dev-row" data-dev="${i}">
        <div class="grow">
          <div><b>${esc(d.make_model || d.info || 'USB Printer')}</b></div>
          <div class="p-uri mono">${esc(d.uri)}</div>
        </div>
        <span class="btn">Chọn</span>
      </div>
    `).join('');
    $('discoveredList').querySelectorAll('.dev-row').forEach((row) => {
      row.onclick = () => {
        const d = devices[Number(row.dataset.dev)];
        const base = (d.make_model || d.info || 'USB_Printer').replace(/[^A-Za-z0-9._-]+/g, '_').replace(/^_+|_+$/g, '').slice(0, 48) || 'USB_Printer';
        $('addName').value = base;
        $('addUri').value = d.uri;
        $('addDesc').value = d.make_model || d.info || base;
        $('driverQuery').value = d.make_model || d.info || '';
        void loadDrivers($('driverQuery').value);
      };
    });
    if (devices[0]) $('discoveredList').querySelector('.dev-row')?.click();
  } catch (e) {
    $('discoveredList').innerHTML = `<div class="empty">${esc(e.message)}</div>`;
  }
}

async function loadDrivers(q) {
  try {
    const { drivers } = await api(`/api/drivers?q=${encodeURIComponent(q)}`);
    $('addModel').innerHTML = drivers.map((d) => `<option value="${esc(d.model)}">${esc(d.desc)} [${esc(d.model)}]</option>`).join('');
  } catch (e) {
    toast(`Không đọc được danh sách driver: ${e.message}`, 'err');
  }
}

// ID Card 2-sided composer (ID-1 85.6 x 54 mm centered on A4 @ 150 dpi canvas -> scaled cleanly)
function drawCardSheet() {
  const c = $('cardCanvas');
  const ctx = c.getContext('2d');
  ctx.fillStyle = '#ffffff';
  ctx.fillRect(0, 0, c.width, c.height);

  // A4 = 210 x 297 mm -> card 85.6 x 54 mm
  const pxPerMm = c.width / 210;
  const cw = Math.round(85.6 * pxPerMm);
  const ch = Math.round(54.0 * pxPerMm);
  const x = Math.round((c.width - cw) / 2);
  const y1 = Math.round(45 * pxPerMm);
  const y2 = Math.round(115 * pxPerMm);
  const showBorder = $('cardBorder').checked;

  for (const [img, y, label] of [[cardFrontImg, y1, 'Mặt trước (85.6 × 54 mm)'], [cardBackImg, y2, 'Mặt sau (85.6 × 54 mm)']]) {
    if (img) {
      ctx.drawImage(img, x, y, cw, ch);
    } else {
      ctx.fillStyle = '#f1f5f9';
      ctx.fillRect(x, y, cw, ch);
      ctx.fillStyle = '#64748b';
      ctx.font = 'bold 26px sans-serif';
      ctx.textAlign = 'center';
      ctx.fillText(label, x + cw / 2, y + ch / 2 + 10);
    }
    if (showBorder) {
      ctx.strokeStyle = '#94a3b8';
      ctx.lineWidth = 2;
      ctx.strokeRect(x, y, cw, ch);
    }
  }
}

function loadCardImage(file, setter) {
  if (!file) return;
  const img = new Image();
  img.onload = () => { setter(img); drawCardSheet(); };
  img.src = URL.createObjectURL(file);
}

// Event bindings
$('brandReload').onclick = (e) => { e.preventDefault(); location.reload(); };
$('navTabs').onclick = (e) => {
  const btn = e.target.closest('.tab');
  if (btn) switchTab(btn.dataset.tab);
};
$('btnRefresh').onclick = () => void refresh();
$('btnGoAdd').onclick = () => switchTab('add');
$('btnScanDevices').onclick = () => void scanDevices();
$('btnSearchDriver').onclick = () => void loadDrivers($('driverQuery').value);

$('printerGrid').onclick = async (e) => {
  const cp = e.target.closest('[data-copy]');
  if (cp) return void copyText(cp.dataset.copy);
  const btn = e.target.closest('[data-act]');
  if (!btn) return;
  const { act, name } = btn.dataset;
  if (act === 'delete' && !confirm(`Xóa máy in "${name}" khỏi CUPS?`)) return;
  try {
    await api('/api/printers/action', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ name, action: act }),
    });
    toast(`Đã thực hiện "${act}" cho ${name}`, 'ok');
    void refresh();
  } catch (err) {
    toast(err.message, 'err');
  }
};

$('jobsList').onclick = async (e) => {
  const btn = e.target.closest('[data-cancel]');
  if (!btn) return;
  try {
    await api('/api/jobs/cancel', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ id: btn.dataset.cancel }),
    });
    toast(`Đã hủy lệnh ${btn.dataset.cancel}`, 'ok');
    void refresh();
  } catch (err) {
    toast(err.message, 'err');
  }
};

const dz = $('dropzone');
dz.onclick = () => $('fileInput').click();
dz.ondragover = (e) => { e.preventDefault(); dz.classList.add('drag'); };
dz.ondragleave = () => dz.classList.remove('drag');
dz.ondrop = (e) => {
  e.preventDefault();
  dz.classList.remove('drag');
  if (e.dataTransfer?.files?.[0]) {
    pickedFile = e.dataTransfer.files[0];
    $('dzTitle').textContent = `Đã chọn: ${pickedFile.name} (${(pickedFile.size / 1024).toFixed(1)} KB)`;
  }
};
$('fileInput').onchange = (e) => {
  if (e.target.files?.[0]) {
    pickedFile = e.target.files[0];
    $('dzTitle').textContent = `Đã chọn: ${pickedFile.name} (${(pickedFile.size / 1024).toFixed(1)} KB)`;
  }
};

$('printForm').onsubmit = async (e) => {
  e.preventDefault();
  if (!pickedFile) return toast('Hãy chọn hoặc kéo thả tệp PDF/ảnh trước', 'err');
  if (!$('selPrinter').value) return toast('Chưa có máy in nào được chọn', 'err');
  const fd = new FormData(e.target);
  fd.set('file', pickedFile, pickedFile.name);
  fd.set('fit', e.target.fit.checked ? '1' : '0');
  fd.set('reverse', e.target.reverse.checked ? '1' : '0');
  $('btnPrintSubmit').disabled = true;
  try {
    const r = await api('/api/print', { method: 'POST', body: fd });
    toast(r.message || 'Đã gửi lệnh in', 'ok');
    void refresh();
  } catch (err) {
    toast(err.message, 'err');
  } finally {
    $('btnPrintSubmit').disabled = false;
  }
};

$('addPrinterForm').onsubmit = async (e) => {
  e.preventDefault();
  try {
    const r = await api('/api/printers/add', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        name: $('addName').value.trim(),
        uri: $('addUri').value.trim(),
        model: $('addModel').value,
        description: $('addDesc').value.trim(),
        location: $('addLoc').value.trim(),
        default: $('addDefault').checked,
      }),
    });
    toast(r.message, 'ok');
    switchTab('print');
    void refresh();
  } catch (err) {
    toast(err.message, 'err');
  }
};

$('cardFront').onchange = (e) => loadCardImage(e.target.files?.[0], (im) => (cardFrontImg = im));
$('cardBack').onchange = (e) => loadCardImage(e.target.files?.[0], (im) => (cardBackImg = im));
$('cardBorder').onchange = () => drawCardSheet();
$('btnDownloadCard').onclick = () => {
  const a = document.createElement('a');
  a.href = $('cardCanvas').toDataURL('image/png');
  a.download = 'CCCD-2-mat-A4.png';
  a.click();
};
$('btnPrintCard').onclick = () => {
  if (!cardFrontImg && !cardBackImg) return toast('Hãy chọn ít nhất 1 ảnh thẻ trước', 'err');
  if (!$('cardPrinter').value) return toast('Chưa có máy in nào trong CUPS', 'err');
  $('cardCanvas').toBlob(async (blob) => {
    const fd = new FormData();
    fd.set('file', blob, 'CCCD-2-mat-A4.png');
    fd.set('printer', $('cardPrinter').value);
    fd.set('media', 'A4');
    fd.set('fit', '1');
    fd.set('color', 'mono');
    try {
      await api('/api/print', { method: 'POST', body: fd });
      toast('Đã gửi trang ghép CCCD tới máy in', 'ok');
      switchTab('print');
      void refresh();
    } catch (err) {
      toast(err.message, 'err');
    }
  }, 'image/png');
};

$('btnRestartCups').onclick = async () => {
  try {
    await api('/api/system/action', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ action: 'restart_cups' }) });
    toast('Đã khởi động lại CUPS & Avahi', 'ok');
    void refresh();
  } catch (err) { toast(err.message, 'err'); }
};
$('btnGadgetStart').onclick = async () => {
  try {
    await api('/api/system/action', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ action: 'gadget_start' }) });
    toast('Đã bật cầu nối USB Printer Gadget', 'ok');
    void refresh();
  } catch (err) { toast(err.message, 'err'); }
};
$('btnGadgetStop').onclick = async () => {
  try {
    await api('/api/system/action', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ action: 'gadget_stop' }) });
    toast('Đã tắt cầu nối USB Printer Gadget', 'ok');
    void refresh();
  } catch (err) { toast(err.message, 'err'); }
};
$('btnLoadLogs').onclick = async () => {
  try {
    const { logs } = await api('/api/logs?n=120');
    $('logsBox').textContent = logs;
  } catch (err) { toast(err.message, 'err'); }
};

drawCardSheet();
void refresh();
setInterval(() => { if (!document.hidden) void refresh(); }, 5000);
