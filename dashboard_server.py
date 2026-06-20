import duckdb
import json
import os
import sys
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
import webbrowser
import threading

# Sabit yol yerine scriptin çalıştığı dizini baz alıyoruz
PROJE_DIZINI = os.path.dirname(os.path.abspath(__file__))
VERITABANI = os.path.join(PROJE_DIZINI, "patoloji_veri_sentetik.db")
PORT = 8765

HTML = """<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Patoloji Veri Havuzu — Rapor Sorgulama</title>
<link href="https://fonts.googleapis.com/css2?family=DM+Serif+Display:ital@0;1&family=DM+Mono:wght@400;500&family=Figtree:wght@300;400;500;600&display=swap" rel="stylesheet">
<style>
  :root{--bg:#f5f2ed;--surface:#fffef9;--surface2:#f0ece4;--border:#d9d2c5;--accent:#8b3a2a;--accent2:#c4602e;--text:#1a1612;--muted:#7a6f65;--success:#2d6a4f;--tag-bg:#f5e6d3;}
  *{box-sizing:border-box;margin:0;padding:0;}
  body{font-family:'Figtree',sans-serif;background:var(--bg);color:var(--text);min-height:100vh;}
  header{background:var(--accent);color:#fff;padding:0 2rem;display:flex;align-items:center;justify-content:space-between;height:64px;position:sticky;top:0;z-index:100;box-shadow:0 2px 12px rgba(0,0,0,.18);}
  .logo{display:flex;align-items:center;gap:.8rem;}
  .logo h1{font-family:'DM Serif Display';font-size:1.25rem;}
  .logo span{font-size:.75rem;opacity:.7;font-weight:300;margin-top:2px;}
  #stat-bar{font-size:.8rem;opacity:.8;font-family:'DM Mono';}
  .layout{display:grid;grid-template-columns:300px 1fr;gap:0;min-height:calc(100vh - 64px);}
  aside{background:var(--surface);border-right:1px solid var(--border);padding:1.2rem;display:flex;flex-direction:column;gap:.9rem;overflow-y:auto;}
  .panel-title{font-family:'DM Serif Display';font-size:1rem;color:var(--accent);padding-bottom:.4rem;border-bottom:1px solid var(--border);}
  label{font-size:.72rem;font-weight:600;color:var(--muted);text-transform:uppercase;letter-spacing:.06em;display:block;margin-bottom:.2rem;}
  .hint{font-size:.68rem;color:var(--muted);margin-top:.15rem;font-style:italic;}
  input,select{width:100%;padding:.45rem .65rem;border:1px solid var(--border);border-radius:6px;background:var(--bg);color:var(--text);font-family:'Figtree';font-size:.85rem;transition:border-color .15s,box-shadow .15s;outline:none;}
  input:focus,select:focus{border-color:var(--accent2);box-shadow:0 0 0 3px rgba(196,96,46,.15);}
  .row2{display:grid;grid-template-columns:1fr 1fr;gap:.5rem;}
  .sg{display:flex;gap:.35rem;}
  .sg input{flex:1;}
  .sg select{width:100px;flex-shrink:0;font-size:.75rem;padding:.45rem .35rem;}
  .btn{width:100%;padding:.65rem;background:var(--accent);color:#fff;border:none;border-radius:8px;cursor:pointer;font-family:'Figtree';font-size:.88rem;font-weight:600;transition:background .15s,transform .1s;}
  .btn:hover{background:#6e2e1e;}
  .btn:active{transform:scale(.98);}
  .btn-ghost{background:transparent;color:var(--muted);border:1px solid var(--border);margin-top:.15rem;}
  .btn-ghost:hover{background:var(--surface2);color:var(--text);}
  .stats-grid{display:grid;grid-template-columns:1fr 1fr;gap:.4rem;}
  .stat-chip{background:var(--tag-bg);border-radius:8px;padding:.55rem .7rem;text-align:center;}
  .stat-chip .num{font-family:'DM Serif Display';font-size:1.3rem;color:var(--accent);}
  .stat-chip .lbl{font-size:.65rem;color:var(--muted);text-transform:uppercase;letter-spacing:.05em;}
  main{display:flex;flex-direction:column;overflow:hidden;}
  .toolbar{background:var(--surface);border-bottom:1px solid var(--border);padding:.55rem 1.2rem;display:flex;align-items:center;justify-content:space-between;gap:.8rem;flex-wrap:wrap;}
  .result-count{font-size:.82rem;color:var(--muted);font-family:'DM Mono';}
  .toolbar-right{display:flex;align-items:center;gap:.5rem;flex-wrap:wrap;}
  .sel-info{font-size:.78rem;color:var(--accent);font-family:'DM Mono';font-weight:600;white-space:nowrap;}
  .tbtn{padding:.38rem .85rem;border:1px solid var(--border);border-radius:6px;cursor:pointer;font-family:'Figtree';font-size:.78rem;font-weight:600;background:var(--bg);color:var(--text);white-space:nowrap;}
  .tbtn:hover{background:var(--surface2);}
  .tbtn-green{background:var(--success);color:#fff;border-color:var(--success);}
  .tbtn-green:hover{background:#1f4f39;}
  .tbtn-green:disabled{opacity:.4;cursor:default;}
  .tbtn-outline{background:transparent;color:var(--accent);border-color:var(--accent);}
  .tbtn-outline:hover{background:var(--tag-bg);}
  .table-wrap{overflow:auto;flex:1;}
  table{width:100%;border-collapse:collapse;font-size:.8rem;}
  thead th{background:var(--surface2);color:var(--muted);text-transform:uppercase;letter-spacing:.06em;font-size:.65rem;padding:.6rem .9rem;text-align:left;white-space:nowrap;border-bottom:2px solid var(--border);position:sticky;top:0;z-index:10;}
  thead th.cb-col{width:36px;padding:.6rem .6rem;}
  tbody tr{border-bottom:1px solid var(--border);transition:background .1s;}
  tbody tr:hover{background:var(--tag-bg);}
  tbody tr.expanded{background:#fdf0e8;}
  tbody tr.selected{background:#fff0e8;}
  tbody tr.selected:hover{background:#ffe4d0;}
  tbody td{padding:.5rem .9rem;vertical-align:top;}
  tbody td.mono{font-family:'DM Mono';font-size:.75rem;}
  tbody td.cb-col{padding:.5rem .6rem;width:36px;}
  .row-cb, .head-cb{width:15px;height:15px;cursor:pointer;accent-color:var(--accent);}
  .exp-cell{max-width:200px;}
  .exp-short{display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;line-height:1.4;cursor:pointer;}
  .exp-short:hover{color:var(--accent);}
  .pill{display:inline-block;padding:.18rem .55rem;border-radius:20px;font-size:.68rem;font-weight:600;}
  .pill-m{background:#dbeafe;color:#1d4ed8;}
  .pill-f{background:#fce7f3;color:#9d174d;}
  .pill-u{background:#f3f4f6;color:#6b7280;}
  .empty{text-align:center;padding:4rem;color:var(--muted);font-size:.95rem;}
  .detail-row td{padding:0!important;background:var(--surface)!important;}
  .detail-panel{padding:1rem 1.5rem;display:grid;grid-template-columns:1fr 1fr;gap:.8rem 2rem;border-top:2px solid var(--accent2);animation:fadeIn .15s ease;}
  @keyframes fadeIn{from{opacity:0;transform:translateY(-4px)}to{opacity:1;transform:none}}
  .detail-field label{font-size:.68rem;font-weight:700;color:var(--muted);text-transform:uppercase;letter-spacing:.06em;margin-bottom:.2rem;}
  .detail-field p{font-size:.82rem;line-height:1.5;white-space:pre-wrap;word-break:break-word;}
  .detail-full{grid-column:1/-1;}
  .pagination{background:var(--surface);border-top:1px solid var(--border);padding:.65rem 1.5rem;display:flex;align-items:center;gap:.4rem;justify-content:flex-end;}
  .pg-btn{padding:.35rem .8rem;border:1px solid var(--border);border-radius:6px;background:var(--bg);cursor:pointer;font-family:'Figtree';font-size:.8rem;color:var(--text);}
  .pg-btn:hover{background:var(--surface2);}
  .pg-btn.active{background:var(--accent);color:#fff;border-color:var(--accent);}
  .pg-btn:disabled{opacity:.4;cursor:default;}
  .pg-info{font-size:.78rem;color:var(--muted);font-family:'DM Mono';}
  #loading{display:none;position:fixed;inset:0;background:rgba(245,242,237,.75);z-index:200;align-items:center;justify-content:center;flex-direction:column;gap:1rem;}
  .spinner{width:40px;height:40px;border-radius:50%;border:3px solid var(--border);border-top-color:var(--accent);animation:spin .7s linear infinite;}
  @keyframes spin{to{transform:rotate(360deg);}}
  .chart-bars{display:flex;align-items:flex-end;gap:4px;height:56px;margin-top:.4rem;}
  .bar-col{display:flex;flex-direction:column;align-items:center;flex:1;}
  .bar{width:100%;background:var(--accent);border-radius:3px 3px 0 0;min-height:3px;transition:height .4s;}
  .bar:hover{background:var(--accent2);}
  .bar-lbl{font-size:.55rem;color:var(--muted);margin-top:2px;font-family:'DM Mono';}
</style>
</head>
<body>
<header>
  <div class="logo">
    <svg width="28" height="28" viewBox="0 0 28 28" fill="none">
      <circle cx="14" cy="14" r="13" stroke="white" stroke-width="1.5" opacity=".4"/>
      <circle cx="14" cy="10" r="5" stroke="white" stroke-width="1.8"/>
      <rect x="12.5" y="14.5" width="3" height="8" rx="1.5" fill="white" opacity=".9"/>
      <rect x="9" y="21" width="10" height="1.8" rx=".9" fill="white" opacity=".7"/>
    </svg>
    <div><h1>Patoloji Veritabanı</h1><span>Rapor Sorgulama Sistemi</span></div>
  </div>
  <div id="stat-bar">Veritabanı bağlanıyor...</div>
</header>
<div id="loading"><div class="spinner"></div><div style="font-size:.9rem;color:var(--muted)">Sorgulanıyor...</div></div>
<div class="layout">
  <aside>
    <div class="panel-title">🔍 Filtrele</div>
    <div>
      <label>Tanı</label>
      <div class="sg">
        <input id="f_tani" type="text" placeholder="örn: adenokarsinom...">
        <select id="f_tani_mod"><option value="icerir">İçerir</option><option value="baslar">İle Başlar</option><option value="tam">Tam Eşleşir</option><option value="icermez">İçermez</option></select>
      </div>
      <div class="hint"><b>,</b> ile VE | <b>|</b> ile VEYA | <b>-</b> ile HARİÇ (Örn: metastaz, -meme)</div>
    </div>
    <div>
      <label>Lokalizasyon</label>
      <div class="sg">
        <input id="f_topografi" type="text" placeholder="örn: meme, akciğer...">
        <select id="f_topografi_mod"><option value="icerir">İçerir</option><option value="baslar">İle Başlar</option><option value="tam">Tam Eşleşir</option><option value="icermez">İçermez</option></select>
      </div>
    </div>
    <div>
      <label>Morfoloji Kod Tanımı</label>
      <div class="sg">
        <input id="f_morfoloji" type="text" placeholder="örn: adenokarsinom...">
        <select id="f_morfoloji_mod"><option value="icerir">İçerir</option><option value="baslar">İle Başlar</option><option value="tam">Tam Eşleşir</option><option value="icermez">İçermez</option></select>
      </div>
    </div>
    <div>
      <label>Epkriz</label>
      <div class="sg">
        <input id="f_epkriz" type="text" placeholder="Epkriz içinde ara...">
        <select id="f_epkriz_mod"><option value="icerir">İçerir</option><option value="baslar">İle Başlar</option><option value="tam">Tam Eşleşir</option><option value="icermez">İçermez</option></select>
      </div>
    </div>
    <div>
      <label>Ek Rapor</label>
      <div class="sg">
        <input id="f_ek_rapor" type="text" placeholder="Ek rapor içinde ara...">
        <select id="f_ek_rapor_mod"><option value="icerir">İçerir</option><option value="baslar">İle Başlar</option><option value="tam">Tam Eşleşir</option><option value="icermez">İçermez</option></select>
      </div>
    </div>
    <div>
      <label>Ön Tanı</label>
      <div class="sg">
        <input id="f_on_tani" type="text" placeholder="Ön tanı...">
        <select id="f_on_tani_mod"><option value="icerir">İçerir</option><option value="baslar">İle Başlar</option><option value="tam">Tam Eşleşir</option><option value="icermez">İçermez</option></select>
      </div>
    </div>
    <div>
      <label>Hizmet Birimi</label>
      <div class="sg">
        <input id="f_birim" type="text" placeholder="örn: göğüs cerrahisi...">
        <select id="f_birim_mod"><option value="icerir">İçerir</option><option value="baslar">İle Başlar</option><option value="tam">Tam Eşleşir</option><option value="icermez">İçermez</option></select>
      </div>
    </div>
    <div><label>Doktor</label><input id="f_doktor" type="text" placeholder="Doktor adı..."></div>
    <div><label>İmza</label><input id="f_imza" type="text" placeholder="İmza..."></div>
    <div><label>Protokol No</label><input id="f_protokol_no" type="text" placeholder="Protokol numarası..."></div>
    <div><label>Defter No</label><input id="f_defter_no" type="text" placeholder="Defter numarası..."></div>
    <div class="row2">
      <div>
        <label>Yıl (başlangıç)</label>
        <select id="f_yil_bas">
          <option value="">Tümü</option><option>2015</option><option>2016</option><option>2017</option>
          <option>2018</option><option>2019</option><option>2020</option><option>2021</option>
          <option>2022</option><option>2023</option><option>2024</option><option>2025</option><option>2026</option>
        </select>
      </div>
      <div>
        <label>Yıl (bitiş)</label>
        <select id="f_yil_bit">
          <option value="">Tümü</option><option>2015</option><option>2016</option><option>2017</option>
          <option>2018</option><option>2019</option><option>2020</option><option>2021</option>
          <option>2022</option><option>2023</option><option>2024</option><option>2025</option><option>2026</option>
        </select>
      </div>
    </div>
    <div>
      <label>Cinsiyet</label>
      <select id="f_cinsiyet"><option value="">Tümü</option><option value="E">Erkek</option><option value="K">Kadın</option></select>
    </div>
    <div class="row2">
      <div><label>Min Yaş</label><input id="f_yas_min" type="number" min="0" max="120" placeholder="0"></div>
      <div><label>Max Yaş</label><input id="f_yas_max" type="number" min="0" max="120" placeholder="120"></div>
    </div>
    
    <div style="margin-top:1rem; padding-top:1rem; border-top:1px solid var(--border);">
      <label style="display:flex; align-items:center; gap:0.5rem; cursor:pointer; font-size:.8rem; color:var(--accent); font-weight:600; line-height:1.3;">
        <input type="checkbox" id="f_mukerrer" style="width:16px; height:16px; flex-shrink:0;">
        Aynı hastanın eski raporlarını gizle (Sadece 1 güncel rapor)
      </label>
    </div>

    <button class="btn" style="margin-top:0.8rem" onclick="aramaYap()">🔎 Sorgula</button>
    <button class="btn btn-ghost" onclick="temizle()">✕ Temizle</button>
    
    <div style="margin-top:1rem;">
      <div class="panel-title">📈 Gelişmiş İstatistikler</div>
      <div id="adv-stats-content" style="font-size:0.8rem; margin-top:0.5rem; line-height:1.6;">Sorgu bekleniyor...</div>
    </div>

    <div style="margin-top:1rem; border-top:1px solid var(--border); padding-top:1rem;">
      <div class="panel-title">📊 Temel İstatistikler</div>
      <div class="stats-grid" style="margin-top:.5rem">
        <div class="stat-chip"><div class="num" id="st-toplam">—</div><div class="lbl">Toplam Kayıt</div></div>
        <div class="stat-chip"><div class="num" id="st-yillar">—</div><div class="lbl">Yıl Aralığı</div></div>
        <div class="stat-chip"><div class="num" id="st-birim">—</div><div class="lbl">Hizmet Birimi</div></div>
        <div class="stat-chip"><div class="num" id="st-doktor">—</div><div class="lbl">Farklı Doktor</div></div>
      </div>
    </div>
    <div>
      <div class="panel-title" style="margin-top:1rem; margin-bottom:.4rem">📅 Yıllara Göre Dağılım</div>
      <div class="chart-bars" id="year-chart"></div>
    </div>
  </aside>

  <main>
    <div class="toolbar">
      <div class="result-count" id="result-count">Sorgu bekleniyor • Satıra tıklayarak detay görebilirsiniz</div>
      <div class="toolbar-right">
        <span class="sel-info" id="sel-info" style="display:none"></span>
        <button class="tbtn tbtn-outline" onclick="selectAll()" id="btn-sel-all" style="display:none">☑ Tümünü Seç</button>
        <button class="tbtn" onclick="clearSelection()" id="btn-sel-none" style="display:none">☐ Seçimi Kaldır</button>
        <button class="tbtn tbtn-green" onclick="exportSelected()" id="btn-export-sel" disabled>⬇ Seçilenleri İndir</button>
        <button class="tbtn tbtn-green" onclick="exportAll()">⬇ Tümünü İndir</button>
      </div>
    </div>
    <div class="table-wrap">
      <table>
        <thead>
          <tr>
            <th class="cb-col"><input type="checkbox" class="head-cb" id="head-cb" onclick="toggleHeadCb()" title="Sayfadakileri seç/kaldır"></th>
            <th>Defter No</th><th>Protokol No</th><th>Hasta Adı</th><th>Soyadı</th><th>Cin.</th><th>Yaş</th>
            <th>Tanı</th><th>Lokalizasyon</th><th>Morfoloji</th><th>Epkriz</th><th>Doktor</th><th>İmza</th>
          </tr>
        </thead>
        <tbody id="tablo-body"><tr><td colspan="13" class="empty">Sol panelden filtre uygulayın ve "Sorgula"ya tıklayın.</td></tr></tbody>
      </table>
    </div>
    <div class="pagination" id="pagination"></div>
  </main>
</div>

<script>
const PER_PAGE = 50;
let currentPage = 1, lastParams = {}, expandedRow = null, currentRows = [], selectedRows = new Map();

async function api(endpoint, params) {
  const qs = new URLSearchParams(params).toString();
  const r = await fetch('/' + endpoint + '?' + qs);
  if (!r.ok) throw new Error('HTTP ' + r.status);
  return r.json();
}

async function loadStats() {
  try {
    const d = await api('stats', {});
    document.getElementById('st-toplam').textContent = Number(d.toplam).toLocaleString('tr');
    document.getElementById('st-yillar').textContent = d.yil_min + '–' + d.yil_max;
    document.getElementById('st-birim').textContent = d.birim_sayisi;
    document.getElementById('st-doktor').textContent = d.doktor_sayisi;
    document.getElementById('stat-bar').textContent = 'Toplam ' + Number(d.toplam).toLocaleString('tr') + ' kayıt';
    renderYearChart(d.yillik);
  } catch(e) { document.getElementById('stat-bar').textContent = 'Bağlantı hatası!'; }
}

function renderYearChart(yillik) {
  const cont = document.getElementById('year-chart');
  if (!yillik || !yillik.length) { cont.innerHTML = ''; return; }
  const max = Math.max(...yillik.map(y => y.sayi));
  cont.innerHTML = yillik.map(y =>
    '<div class="bar-col" title="' + y.yil + ': ' + Number(y.sayi).toLocaleString('tr') + ' kayıt">' +
    '<div class="bar" style="height:' + Math.round((y.sayi/max)*52) + 'px"></div>' +
    '<div class="bar-lbl">' + String(y.yil).slice(2) + '</div></div>'
  ).join('');
}

function rowKey(r) { return (r.protokol_no || '') + '|' + (r.defter_no || '') + '|' + (r.hasta_adi || '') + '|' + (r.yil || ''); }

function updateSelectionUI() {
  const count = selectedRows.size;
  const selInfo = document.getElementById('sel-info');
  const btnSelAll = document.getElementById('btn-sel-all');
  const btnSelNone = document.getElementById('btn-sel-none');
  const btnExportSel = document.getElementById('btn-export-sel');

  if (count > 0) {
    selInfo.style.display = ''; selInfo.textContent = count.toLocaleString('tr') + ' seçili';
    btnSelNone.style.display = ''; btnExportSel.disabled = false;
  } else {
    selInfo.style.display = 'none'; btnSelNone.style.display = 'none'; btnExportSel.disabled = true;
  }
  if (currentRows.length > 0) btnSelAll.style.display = '';
  
  const hcb = document.getElementById('head-cb');
  if (hcb && currentRows.length > 0) {
    const pageSelected = currentRows.filter(r => selectedRows.has(rowKey(r))).length;
    hcb.checked = pageSelected === currentRows.length;
    hcb.indeterminate = pageSelected > 0 && pageSelected < currentRows.length;
  }
  overrideStatsWithSelection();
}

function toggleRowCb(i, e) {
  e.stopPropagation();
  const r = currentRows[i], k = rowKey(r);
  const cb = document.getElementById('cb-' + i), row = document.getElementById('row-' + i);
  if (cb.checked) { selectedRows.set(k, r); row.classList.add('selected'); } 
  else { selectedRows.delete(k); row.classList.remove('selected'); }
  updateSelectionUI();
}

function toggleHeadCb() {
  const hcb = document.getElementById('head-cb');
  currentRows.forEach((r, i) => {
    const k = rowKey(r), cb = document.getElementById('cb-' + i), row = document.getElementById('row-' + i);
    if (hcb.checked) { selectedRows.set(k, r); if (cb) cb.checked = true; if (row) row.classList.add('selected'); } 
    else { selectedRows.delete(k); if (cb) cb.checked = false; if (row) row.classList.remove('selected'); }
  });
  updateSelectionUI();
}

function selectAll() {
  currentRows.forEach((r, i) => {
    selectedRows.set(rowKey(r), r);
    const cb = document.getElementById('cb-' + i), row = document.getElementById('row-' + i);
    if (cb) cb.checked = true; if (row) row.classList.add('selected');
  });
  updateSelectionUI();
}

function clearSelection() {
  selectedRows.clear();
  currentRows.forEach((r, i) => {
    const cb = document.getElementById('cb-' + i), row = document.getElementById('row-' + i);
    if (cb) cb.checked = false; if (row) row.classList.remove('selected');
  });
  const hcb = document.getElementById('head-cb');
  if (hcb) { hcb.checked = false; hcb.indeterminate = false; }
  updateSelectionUI();
}

async function aramaYap(page) {
  if (page === undefined) page = 1;
  currentPage = page; expandedRow = null;
  const params = {
    tani: document.getElementById('f_tani').value.trim(), tani_mod: document.getElementById('f_tani_mod').value,
    topografi: document.getElementById('f_topografi').value.trim(), topografi_mod: document.getElementById('f_topografi_mod').value,
    morfoloji: document.getElementById('f_morfoloji').value.trim(), morfoloji_mod: document.getElementById('f_morfoloji_mod').value,
    epkriz: document.getElementById('f_epkriz').value.trim(), epkriz_mod: document.getElementById('f_epkriz_mod').value,
    ek_rapor: document.getElementById('f_ek_rapor').value.trim(), ek_rapor_mod: document.getElementById('f_ek_rapor_mod').value,
    on_tani: document.getElementById('f_on_tani').value.trim(), on_tani_mod: document.getElementById('f_on_tani_mod').value,
    birim: document.getElementById('f_birim').value.trim(), birim_mod: document.getElementById('f_birim_mod').value,
    doktor: document.getElementById('f_doktor').value.trim(), imza: document.getElementById('f_imza').value.trim(),
    protokol_no: document.getElementById('f_protokol_no').value.trim(), defter_no: document.getElementById('f_defter_no').value.trim(),
    yil_bas: document.getElementById('f_yil_bas').value, yil_bit: document.getElementById('f_yil_bit').value,
    cinsiyet: document.getElementById('f_cinsiyet').value, yas_min: document.getElementById('f_yas_min').value,
    yas_max: document.getElementById('f_yas_max').value, mukerrer: document.getElementById('f_mukerrer').checked ? 'true' : '',
    page: page, per_page: PER_PAGE
  };
  lastParams = params;
  document.getElementById('loading').style.display = 'flex';
  try {
    const d = await api('query', params);
    document.getElementById('result-count').textContent = Number(d.total).toLocaleString('tr') + ' sonuç  •  Satıra tıklayarak detay görebilirsiniz';
    renderTable(d.rows); renderPagination(d.total); loadAdvancedStats(params);
  } catch(e) { document.getElementById('result-count').textContent = 'Sorgu hatası: ' + e.message; }
  document.getElementById('loading').style.display = 'none';
}

async function loadAdvancedStats(params) {
  document.getElementById('adv-stats-content').innerHTML = '<div class="spinner" style="width:20px;height:20px;border-width:2px;border-top-color:var(--accent);"></div>';
  try {
    const d = await api('advanced_stats', params);
    renderAdvancedStats(d);
  } catch(e) { document.getElementById('adv-stats-content').innerHTML = '<span style="color:red">İstatistik hesaplanamadı. Sistem hatası oluştu.</span>'; }
}

function renderAdvancedStats(d, prefixHtml = '') {
  let h = prefixHtml;
  if (d.is_tekillestir && d.haric_tutulan > 0) {
      h += `<div style="padding:0.4rem; background:#e2e8f0; border-left:3px solid #64748b; margin-bottom:0.8rem; font-size:0.75rem; color:var(--text);">
          <b>Bilgi:</b> İstatistikler her hastanın en güncel raporuna göre hesaplanmıştır. <b>${d.haric_tutulan} eski rapor elendi.</b>
      </div>`;
  }
  h += `
  <div style="display:grid; grid-template-columns:1fr 1fr; gap:0.5rem; margin-bottom:0.8rem;">
      <div class="stat-chip"><div class="num" style="font-size:1rem">${d.yas.ort}</div><div class="lbl">Ort. Yaş</div></div>
      <div class="stat-chip"><div class="num" style="font-size:1rem">${d.yas.medyan}</div><div class="lbl">Medyan Yaş</div></div>
      <div class="stat-chip"><div class="num" style="font-size:1rem">${d.yas.min}-${d.yas.max}</div><div class="lbl">Min-Max Yaş</div></div>
      <div class="stat-chip"><div class="num" style="font-size:1rem">%${d.cinsiyet.kadin_oran}</div><div class="lbl">Kadın Oranı</div></div>
  </div>
  <div style="font-size:0.75rem; color:var(--muted); margin-bottom:0.5rem; text-align:center;">K: ${d.cinsiyet.kadin} | E: ${d.cinsiyet.erkek}</div>`;

  if(!d.is_tekillestir && d.mukerrer_zaman && d.mukerrer_zaman.ort_fark > 0) {
      h += `<div style="padding:0.4rem; background:#fff3cd; border-left:3px solid #ffc107; margin-bottom:0.8rem; font-size:0.75rem;">
          <b>Takip Süresi:</b> Vakalar arasında ortalama <b>${d.mukerrer_zaman.ort_fark} yıllık</b> hasta takipleri mevcuttur.
      </div>`;
  }

  h += `<div><label>En Sık Lokalizasyonlar</label><ul style="padding-left:1.2rem; margin-top:0.3rem;">`;
  (d.top_lokalizasyon || []).forEach(l => { h += `<li>${l.isim || 'Belirtilmemiş'} <span style="color:var(--muted)">(${l.sayi})</span></li>`; });
  h += `</ul></div>`;
  
  if (d.yillik_trend && d.yillik_trend.length > 0) {
      renderYearChart(d.yillik_trend);
      h += `<div style="margin-top:1rem; border-top:1px dashed var(--border); padding-top:0.8rem;">
              <label>📅 Yıllık Vaka Sayıları</label>
              <div style="display:grid; grid-template-columns: repeat(auto-fill, minmax(50px, 1fr)); gap:4px; margin-top:0.3rem;">`;
      d.yillik_trend.forEach(yt => {
          h += `<div style="background:var(--surface2); padding:0.3rem 0; text-align:center; border-radius:4px; border:1px solid var(--border);">
                   <div style="font-weight:bold; color:var(--muted); font-size:0.65rem;">${yt.yil}</div>
                   <div style="font-size:0.85rem; color:var(--text); font-weight:600;">${yt.sayi}</div>
                </div>`;
      });
      h += `</div></div>`;
  } else {
      renderYearChart([]); 
  }
  document.getElementById('adv-stats-content').innerHTML = h;
}

function overrideStatsWithSelection() {
  if(selectedRows.size === 0) {
      if (Object.keys(lastParams).length > 0) loadAdvancedStats(lastParams);
      return;
  }
  let isMukerrerChecked = document.getElementById('f_mukerrer').checked;
  let arr = Array.from(selectedRows.values());
  let haric_tutulan = 0, tekil_hasta = 0;

  if (isMukerrerChecked) {
      let unique_arr = [], seen = new Set();
      arr.sort((a,b) => (b.yil || 0) - (a.yil || 0)); 
      arr.forEach(r => { if (!seen.has(r.protokol_no)) { seen.add(r.protokol_no); unique_arr.push(r); } });
      haric_tutulan = arr.length - unique_arr.length; tekil_hasta = unique_arr.length; arr = unique_arr; 
  }

  let yaslar = arr.map(r => parseInt(r.yas)).filter(y => !isNaN(y));
  let yas_min = yaslar.length ? Math.min(...yaslar) : '-';
  let yas_max = yaslar.length ? Math.max(...yaslar) : '-';
  let yas_ort = yaslar.length ? (yaslar.reduce((a,b)=>a+b,0)/yaslar.length).toFixed(1) : '-';
  yaslar.sort((a,b)=>a-b);
  let yas_medyan = '-';
  if(yaslar.length > 0) {
      let mid = Math.floor(yaslar.length/2);
      yas_medyan = yaslar.length % 2 !== 0 ? yaslar[mid] : ((yaslar[mid-1] + yaslar[mid]) / 2).toFixed(1);
  }

  let e = arr.filter(r => ['E','ERKEK','M','MALE','BAY'].includes((r.cinsiyet||'').toUpperCase().trim())).length;
  let k = arr.filter(r => ['K','KADIN','F','FEMALE','BAYAN','KIZ'].includes((r.cinsiyet||'').toUpperCase().trim())).length;
  let tot = e + k, koran = tot > 0 ? ((k/tot)*100).toFixed(1) : 0;
  let lok_map = {}, yil_map = {};
  
  arr.forEach(r => {
      let l = r.kod_tanimi || r.topografi_kodu || 'Belirtilmemiş'; lok_map[l] = (lok_map[l] || 0) + 1;
      let y = r.yil || 'Bilinmiyor'; yil_map[y] = (yil_map[y] || 0) + 1;
  });
  let top_lok = Object.entries(lok_map).sort((a,b)=>b[1]-a[1]).slice(0,5);
  let mock_yillik = Object.keys(yil_map).sort().map(y => ({yil: y, sayi: yil_map[y]}));

  let mock_d = {
      yas: {ort: yas_ort, medyan: yas_medyan, min: yas_min, max: yas_max},
      cinsiyet: {erkek: e, kadin: k, kadin_oran: koran},
      mukerrer_zaman: {ort_fark: 0}, top_lokalizasyon: top_lok.map(x => ({isim: x[0], sayi: x[1]})),
      yillik_trend: mock_yillik, haric_tutulan: haric_tutulan, tekil_hasta: tekil_hasta, is_tekillestir: isMukerrerChecked
  };
  let prefix = `<div style="background:var(--accent); color:white; padding:0.4rem; border-radius:4px; text-align:center; font-weight:bold; margin-bottom:0.5rem; font-size:0.75rem;">Sadece Seçili Vakalar (${selectedRows.size} satır)</div>`;
  renderAdvancedStats(mock_d, prefix);
}

function safe(v) { return (v === null || v === undefined || String(v).trim() === '' || v === 'nan') ? '—' : String(v).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;'); }
function shortCell(text, maxW) { return '<div class="exp-cell" style="max-width:' + maxW + 'px"><div class="exp-short">' + safe(text) + '</div></div>'; }
function cinsPill(c) {
  if (!c) return '<span class="pill pill-u">—</span>';
  const v = c.toUpperCase().trim();
  if (['E','ERKEK','M','MALE','BAY'].includes(v)) return '<span class="pill pill-m">E</span>';
  if (['K','KADIN','F','FEMALE','BAYAN','KIZ'].includes(v)) return '<span class="pill pill-f">K</span>';
  return '<span class="pill pill-u">' + safe(c) + '</span>';
}
function detailField(lbl, val, full) { return '<div class="detail-field' + (full?' detail-full':'') + '"><label>' + lbl + '</label><p>' + safe(val) + '</p></div>'; }

function renderTable(rows) {
  currentRows = rows;
  const tbody = document.getElementById('tablo-body');
  if (!rows.length) {
    tbody.innerHTML = '<tr><td colspan="13" class="empty">Sonuç bulunamadı.</td></tr>';
    document.getElementById('head-cb').checked = false; document.getElementById('head-cb').indeterminate = false;
    document.getElementById('btn-sel-all').style.display = 'none'; return;
  }
  tbody.innerHTML = rows.map((r, i) => {
    const k = rowKey(r), isSel = selectedRows.has(k);
    return '<tr id="row-' + i + '" class="' + (isSel?'selected':'') + '" onclick="toggleDetail(' + i + ')">' +
      '<td class="cb-col" onclick="event.stopPropagation()"><input type="checkbox" class="row-cb" id="cb-' + i + '" ' + (isSel?'checked':'') + ' onchange="toggleRowCb(' + i + ', event)"></td>' +
      '<td class="mono">' + safe(r.defter_no) + '</td><td class="mono">' + safe(r.protokol_no) + '</td><td>' + safe(r.hasta_adi) + '</td><td>' + safe(r.hasta_soyadi) + '</td>' +
      '<td style="text-align:center">' + cinsPill(r.cinsiyet) + '</td><td class="mono" style="text-align:center">' + safe(r.yas) + '</td><td>' + shortCell(r.tani, 190) + '</td>' +
      '<td>' + safe(r.kod_tanimi) + '</td><td>' + safe(r.morfoloji_kod_tanim) + '</td><td>' + shortCell(r.epkriz, 150) + '</td><td>' + safe(r.doktor) + '</td><td>' + safe(r.imza) + '</td></tr>';
  }).join('');
  updateSelectionUI();
}

function toggleDetail(i) {
  const existingDetail = document.getElementById('detail-' + i);
  if (existingDetail) { existingDetail.remove(); document.getElementById('row-' + i).classList.remove('expanded'); expandedRow = null; return; }
  if (expandedRow !== null) {
    const prev = document.getElementById('detail-' + expandedRow); if (prev) prev.remove();
    const prevRow = document.getElementById('row-' + expandedRow); if (prevRow) prevRow.classList.remove('expanded');
  }
  expandedRow = i; const r = currentRows[i], row = document.getElementById('row-' + i); row.classList.add('expanded');
  const detailTr = document.createElement('tr'); detailTr.id = 'detail-' + i; detailTr.className = 'detail-row';
  detailTr.innerHTML = '<td colspan="13">' + 
    '<div class="detail-panel">' + detailField('Ön Tanı', r.on_tani) + detailField('Hizmet Birimi', r.hizmet_birimi) +
    detailField('Tanı (Tam)', r.tani, true) + detailField('Epkriz (Tam)', r.epkriz, true) + detailField('Makroskobi', r.makroskobi, true) +
    detailField('Mikroskobi', r.mikroskobi, true) + detailField('Ek Rapor', r.ek_rapor, true) + '</div>' + 
    '<div id="hist-' + i + '" style="padding: 1rem 1.5rem; background: var(--surface2); border-top: 1px dashed var(--border); font-size: 0.8rem; color:var(--text);">Geçmiş raporlar yükleniyor...</div>' +
    '</td>';
  row.insertAdjacentElement('afterend', detailTr);
  loadHistory(i, r);
}

async function loadHistory(i, r) {
  const hDiv = document.getElementById('hist-' + i);
  if (!r.protokol_no || String(r.protokol_no).trim() === '' || String(r.protokol_no).toLowerCase() === 'nan') {
     hDiv.innerHTML = '<span style="color:var(--muted)">Protokol numarası eksik olduğu için geçmiş raporlar aranamadı.</span>';
     return;
  }
  try {
    const hist = await api('history', {protokol_no: r.protokol_no, current_defter: r.defter_no});
    if (hist && hist.length > 0) {
      let ht = '<b style="color:var(--accent); font-family:\\'DM Serif Display\\'; font-size:1rem;">Bu Hastanın Sistemdeki Diğer Raporları (' + hist.length + ' Adet)</b><ul style="margin-top:0.6rem; padding-left:0; list-style:none; display:flex; flex-direction:column; gap:0.4rem;">';
      hist.forEach(h => {
         ht += '<li><span class="pill pill-u" style="margin-right:0.4rem; padding:0.15rem 0.4rem;">' + safe(h.yil) + '</span><span class="mono" style="font-weight:600; margin-right:0.5rem; color:var(--accent2);">' + safe(h.defter_no) + '</span> ' + safe(h.tani) + '</li>';
      });
      ht += '</ul>';
      hDiv.innerHTML = ht;
    } else {
      hDiv.innerHTML = '<span style="color:var(--muted); font-style:italic;">Bu hastaya ait sistemde başka bir geçmiş/gelecek rapor bulunmamaktadır.</span>';
    }
  } catch(e) {
    hDiv.innerHTML = '<span style="color:red">Geçmiş raporlar alınırken bir hata oluştu.</span>';
  }
}

function renderPagination(total) {
  const pages = Math.ceil(total / PER_PAGE), cont = document.getElementById('pagination');
  if (pages <= 1) { cont.innerHTML = ''; return; }
  let html = '<span class="pg-info">' + currentPage + ' / ' + pages + ' sayfa</span>';
  html += '<button class="pg-btn" onclick="aramaYap(1)" ' + (currentPage===1?'disabled':'') + '>«</button>';
  html += '<button class="pg-btn" onclick="aramaYap(' + (currentPage-1) + ')" ' + (currentPage===1?'disabled':'') + '>‹</button>';
  const start = Math.max(1, currentPage-2), end = Math.min(pages, currentPage+2);
  for (let p = start; p <= end; p++) html += '<button class="pg-btn ' + (p===currentPage?'active':'') + '" onclick="aramaYap(' + p + ')">' + p + '</button>';
  html += '<button class="pg-btn" onclick="aramaYap(' + (currentPage+1) + ')" ' + (currentPage===pages?'disabled':'') + '>›</button>';
  html += '<button class="pg-btn" onclick="aramaYap(' + pages + ')" ' + (currentPage===pages?'disabled':'') + '>»</button>';
  cont.innerHTML = html;
}

const CSV_COLS = ['defter_no','protokol_no','hasta_adi','hasta_soyadi','cinsiyet','yas','tani','kod_tanimi','morfoloji_kod_tanim','epkriz','doktor','imza','on_tani','hizmet_birimi','makroskobi','mikroskobi','ek_rapor'];
function rowsToCSV(rows) {
  const header = CSV_COLS.join(';');
  const lines = rows.map(r => CSV_COLS.map(c => '"' + (r[c]||'').toString().replace(/"/g,'""') + '"').join(';'));
  return '\\uFEFF' + [header, ...lines].join('\\n');
}
function downloadCSV(csv, filename) {
  const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([csv], {type:'text/csv;charset=utf-8'})); a.download = filename; a.click();
}
function exportSelected() {
  if (selectedRows.size === 0) return;
  downloadCSV(rowsToCSV(Array.from(selectedRows.values())), 'patoloji_secili_' + new Date().toISOString().slice(0,10) + '.csv');
}
async function exportAll() {
  const p = Object.assign({}, lastParams, {page: 1, per_page: 999999}); document.getElementById('loading').style.display = 'flex';
  try { const d = await api('query', p); downloadCSV(rowsToCSV(d.rows), 'patoloji_tümü_' + new Date().toISOString().slice(0,10) + '.csv'); } 
  catch(e) { alert('Hata: ' + e.message); } document.getElementById('loading').style.display = 'none';
}

function temizle() {
  ['f_tani','f_topografi','f_morfoloji','f_epkriz','f_ek_rapor','f_on_tani','f_birim','f_doktor','f_imza','f_protokol_no','f_defter_no','f_yas_min','f_yas_max'].forEach(id => document.getElementById(id).value = '');
  ['f_tani_mod','f_topografi_mod','f_morfoloji_mod','f_epkriz_mod','f_ek_rapor_mod','f_on_tani_mod','f_birim_mod','f_yil_bas','f_yil_bit','f_cinsiyet'].forEach(id => document.getElementById(id).selectedIndex = 0);
  document.getElementById('f_mukerrer').checked = false; document.getElementById('adv-stats-content').innerHTML = 'Sorgu bekleniyor...';
  document.getElementById('tablo-body').innerHTML = '<tr><td colspan="13" class="empty">Filtreler temizlendi.</td></tr>';
  document.getElementById('result-count').textContent = 'Sorgu bekleniyor'; document.getElementById('pagination').innerHTML = '';
  expandedRow = null; currentRows = []; selectedRows.clear(); updateSelectionUI(); document.getElementById('btn-sel-all').style.display = 'none';
}

document.addEventListener('keydown', e => { if (e.key === 'Enter') aramaYap(); });
loadStats();
</script>
</body>
</html>"""

class Handler(BaseHTTPRequestHandler):
    def log_message(self, format, *args): pass

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path
        p = {k: v[0] for k, v in parse_qs(parsed.query).items()}
        if path == '/':
            self.send_response(200)
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.end_headers()
            self.wfile.write(HTML.encode('utf-8'))
        elif path == '/stats':
            self.json_response(self.get_stats())
        elif path == '/query':
            self.json_response(self.run_query(p))
        elif path == '/advanced_stats':
            self.json_response(self.get_advanced_stats(p))
        elif path == '/history':
            self.json_response(self.get_history(p))
        else:
            self.send_response(404); self.end_headers()

    def json_response(self, data):
        body = json.dumps(data, ensure_ascii=False, default=str).encode('utf-8')
        self.send_response(200)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', len(body))
        self.end_headers()
        self.wfile.write(body)

    def get_stats(self):
        con = duckdb.connect(VERITABANI, read_only=True)
        try:
            toplam = con.execute("SELECT COUNT(*) FROM raporlar").fetchone()[0]
            yil_min, yil_max = con.execute("SELECT MIN(yil), MAX(yil) FROM raporlar").fetchone()
            birim  = con.execute("SELECT COUNT(DISTINCT hizmet_birimi) FROM raporlar").fetchone()[0]
            doktor = con.execute("SELECT COUNT(DISTINCT doktor) FROM raporlar").fetchone()[0]
            yillik = con.execute("SELECT yil, COUNT(*) FROM raporlar GROUP BY yil ORDER BY yil").fetchall()
            return {"toplam": toplam, "yil_min": yil_min, "yil_max": yil_max,
                    "birim_sayisi": birim, "doktor_sayisi": doktor,
                    "yillik": [{"yil": r[0], "sayi": r[1]} for r in yillik]}
        finally:
            con.close()

    def cond(self, col, val, mod):
        if not val: return None
        safe_val = val.replace("'", "''")
        if mod == 'tam':    return f"LOWER(COALESCE({col},'')) = LOWER('{safe_val}')"
        if mod == 'baslar': return f"LOWER(COALESCE({col},'')) LIKE LOWER('{safe_val}%')"
        if '|' in val:
            terms = [t.strip().replace("'", "''") for t in val.split('|')]
            join_op = " OR "
        else:
            terms = [t.strip().replace("'", "''") for t in val.split(',')]
            join_op = " AND "
        sql_parts = []
        for term in terms:
            if not term: continue
            is_not = False
            if term.startswith('-'):
                is_not = True
                term = term[1:].strip()
            if not term: continue
            actual_not = not is_not if mod == 'icermez' else is_not
            if actual_not:
                sql_parts.append(f"LOWER(COALESCE({col},'')) NOT LIKE LOWER('%{term}%')")
            else:
                sql_parts.append(f"LOWER(COALESCE({col},'')) LIKE LOWER('%{term}%')")
        if not sql_parts: return None
        return "(" + join_op.join(sql_parts) + ")"

    def build_where_clause(self, p):
        conds = []
        def add(col, key, mod_key):
            sql = self.cond(col, p.get(key,'').strip(), p.get(mod_key,'icerir'))
            if sql: conds.append(sql)

        add('tani',                'tani',      'tani_mod')
        add('morfoloji_kod_tanim', 'morfoloji', 'morfoloji_mod')
        add('epkriz',              'epkriz',    'epkriz_mod')
        add('ek_rapor',            'ek_rapor',  'ek_rapor_mod')
        add('on_tani',             'on_tani',   'on_tani_mod')
        add('hizmet_birimi',       'birim',     'birim_mod')

        tv = p.get('topografi','').strip()
        tm = p.get('topografi_mod','icerir')
        if tv:
            s1 = self.cond('kod_tanimi',     tv, tm)
            s2 = self.cond('topografi_kodu', tv, tm)
            if s1 and s2:
                if tm == 'icermez':
                    conds.append(f"({s1} AND {s2})")
                else:
                    conds.append(f"({s1} OR {s2})")

        for k in ['doktor', 'imza', 'protokol_no', 'defter_no']:
            val = p.get(k,'').strip()
            if val:
                safe_val = val.replace("'", "''")
                conds.append(f"LOWER(COALESCE({k},'')) LIKE LOWER('%{safe_val}%')")

        if p.get('yil_bas'): conds.append(f"TRY_CAST(yil AS INTEGER) >= {int(p['yil_bas'])}")
        if p.get('yil_bit'): conds.append(f"TRY_CAST(yil AS INTEGER) <= {int(p['yil_bit'])}")

        cin = p.get('cinsiyet','').strip().upper()
        if cin == 'E':
            conds.append("UPPER(TRIM(COALESCE(cinsiyet,''))) IN ('E','ERKEK','M','MALE','BAY')")
        elif cin == 'K':
            conds.append("UPPER(TRIM(COALESCE(cinsiyet,''))) IN ('K','KADIN','F','FEMALE','BAYAN','KIZ')")

        if p.get('yas_min'): conds.append(f"TRY_CAST(yas AS INTEGER) >= {int(p['yas_min'])}")
        if p.get('yas_max'): conds.append(f"TRY_CAST(yas AS INTEGER) <= {int(p['yas_max'])}")

        return conds

    def get_history(self, p):
        pno = p.get('protokol_no', '').strip()
        cno = p.get('current_defter', '').strip()
        if not pno: return []
        con = duckdb.connect(VERITABANI, read_only=True)
        try:
            safe_pno = pno.replace("'", "''")
            safe_cno = cno.replace("'", "''")
            rows = con.execute(f"""
                SELECT yil, defter_no, tani 
                FROM raporlar 
                WHERE protokol_no = '{safe_pno}' AND defter_no != '{safe_cno}' 
                ORDER BY yil DESC, sira_no DESC
            """).fetchall()
            return [{"yil": r[0], "defter_no": r[1], "tani": r[2]} for r in rows]
        finally:
            con.close()

    def get_advanced_stats(self, p):
        conds = self.build_where_clause(p)
        is_tekillestir = p.get('mukerrer') == 'true'
        
        where = ("WHERE " + " AND ".join(conds)) if conds else ""
        con = duckdb.connect(VERITABANI, read_only=True)
        try:
            haric_tutulan = 0
            tekil_hasta = 0
            
            if is_tekillestir:
                counts = con.execute(f"SELECT COUNT(*), COUNT(DISTINCT protokol_no) FROM raporlar {where}").fetchone()
                haric_tutulan = counts[0] - counts[1]
                tekil_hasta = counts[1]
                
                cte_prefix = f"""
                WITH tekil_vaka AS (
                    SELECT 
                        yas, cinsiyet, kod_tanimi, topografi_kodu, yil,
                        ROW_NUMBER() OVER(PARTITION BY protokol_no ORDER BY yil DESC) as rn 
                    FROM raporlar {where}
                )
                """
                f_tbl = "FROM tekil_vaka WHERE rn = 1"
            else:
                cte_prefix = ""
                f_tbl = f"FROM raporlar {where}"

            yas_cins = con.execute(f'''
                {cte_prefix}
                SELECT 
                    ROUND(AVG(TRY_CAST(yas AS INTEGER)), 1),
                    MEDIAN(TRY_CAST(yas AS INTEGER)),
                    MIN(TRY_CAST(yas AS INTEGER)),
                    MAX(TRY_CAST(yas AS INTEGER)),
                    SUM(CASE WHEN UPPER(TRIM(COALESCE(cinsiyet,''))) IN ('E','ERKEK','M','MALE','BAY') THEN 1 ELSE 0 END),
                    SUM(CASE WHEN UPPER(TRIM(COALESCE(cinsiyet,''))) IN ('K','KADIN','F','FEMALE','BAYAN','KIZ') THEN 1 ELSE 0 END)
                {f_tbl}
            ''').fetchone()

            e_sayi = int(yas_cins[4] or 0)
            k_sayi = int(yas_cins[5] or 0)
            k_oran = round((k_sayi / (e_sayi + k_sayi) * 100), 1) if (e_sayi + k_sayi) > 0 else 0

            top_lok = con.execute(f'''
                {cte_prefix}
                SELECT COALESCE(kod_tanimi, topografi_kodu, 'Belirtilmemiş') as lok, COUNT(*) as c 
                {f_tbl}
                GROUP BY lok ORDER BY c DESC LIMIT 5
            ''').fetchall()
            
            y_trend = con.execute(f'''
                {cte_prefix}
                SELECT yil, COUNT(*) 
                {f_tbl}
                GROUP BY yil ORDER BY yil
            ''').fetchall()

            muk_zaman = con.execute(f'''
                SELECT ROUND(AVG(fark), 1) FROM (
                    SELECT MAX(TRY_CAST(yil AS INTEGER)) - MIN(TRY_CAST(yil AS INTEGER)) as fark 
                    FROM raporlar {where} 
                    GROUP BY protokol_no 
                    HAVING COUNT(protokol_no) > 1 AND MAX(TRY_CAST(yil AS INTEGER)) > MIN(TRY_CAST(yil AS INTEGER))
                )
            ''').fetchone()[0]

            return {
                "yas": {"ort": yas_cins[0] or '-', "medyan": yas_cins[1] or '-', "min": yas_cins[2] or '-', "max": yas_cins[3] or '-'},
                "cinsiyet": {"erkek": e_sayi, "kadin": k_sayi, "kadin_oran": k_oran},
                "mukerrer_zaman": {"ort_fark": muk_zaman or 0},
                "top_lokalizasyon": [{"isim": r[0], "sayi": r[1]} for r in top_lok],
                "yillik_trend": [{"yil": r[0] if r[0] else "Bilinmiyor", "sayi": r[1]} for r in y_trend],
                "haric_tutulan": haric_tutulan,
                "tekil_hasta": tekil_hasta,
                "is_tekillestir": is_tekillestir
            }
        finally:
            con.close()

    def run_query(self, p):
        page     = int(p.get('page', 1))
        per_page = min(int(p.get('per_page', 50)), 999999)
        offset   = (page - 1) * per_page
        
        conds = self.build_where_clause(p)
        is_tekillestir = p.get('mukerrer') == 'true'

        where = ("WHERE " + " AND ".join(conds)) if conds else ""
        con = duckdb.connect(VERITABANI, read_only=True)
        try:
            if is_tekillestir:
                total = con.execute(f"SELECT COUNT(DISTINCT protokol_no) FROM raporlar {where}").fetchone()[0]
                rows = con.execute(f"""
                    WITH tekil_vaka AS (
                        SELECT defter_no, protokol_no, hasta_adi, hasta_soyadi, cinsiyet, yas,
                               tani, kod_tanimi, morfoloji_kod_tanim, epkriz, doktor, imza,
                               on_tani, hizmet_birimi, makroskobi, mikroskobi, ek_rapor, yil, sira_no,
                               ROW_NUMBER() OVER(PARTITION BY protokol_no ORDER BY yil DESC, sira_no DESC) as rn 
                        FROM raporlar {where}
                    )
                    SELECT defter_no, protokol_no, hasta_adi, hasta_soyadi, cinsiyet, yas,
                           tani, kod_tanimi, morfoloji_kod_tanim, epkriz, doktor, imza,
                           on_tani, hizmet_birimi, makroskobi, mikroskobi, ek_rapor, yil
                    FROM tekil_vaka
                    WHERE rn = 1
                    ORDER BY yil DESC, sira_no ASC
                    LIMIT {per_page} OFFSET {offset}
                """).fetchall()
            else:
                total = con.execute(f"SELECT COUNT(*) FROM raporlar {where}").fetchone()[0]
                rows  = con.execute(f"""
                    SELECT defter_no, protokol_no, hasta_adi, hasta_soyadi, cinsiyet, yas,
                           tani, kod_tanimi, morfoloji_kod_tanim, epkriz, doktor, imza,
                           on_tani, hizmet_birimi, makroskobi, mikroskobi, ek_rapor, yil
                    FROM raporlar {where}
                    ORDER BY yil DESC, sira_no ASC
                    LIMIT {per_page} OFFSET {offset}
                """).fetchall()
            
            cols = ['defter_no','protokol_no','hasta_adi','hasta_soyadi','cinsiyet','yas',
                    'tani','kod_tanimi','morfoloji_kod_tanim','epkriz','doktor','imza',
                    'on_tani','hizmet_birimi','makroskobi','mikroskobi','ek_rapor','yil']
            return {"total": total, "rows": [dict(zip(cols, r)) for r in rows]}
        finally:
            con.close()

def main():
    if not os.path.exists(VERITABANI):
        print(f"\nVeritabani bulunamadi: {VERITABANI}")
        input("Enter'a basin..."); sys.exit(1)
    print("="*55)
    print("  Patoloji Veritabanı Sorgu Paneli")
    print("="*55)
    print(f"\nVeritabani: {VERITABANI}")
    print(f"Adres: http://localhost:{PORT}")
    print("Durdurmak icin: Ctrl+C\n")
    threading.Timer(1.2, lambda: webbrowser.open(f"http://localhost:{PORT}")).start()
    server = HTTPServer(('localhost', PORT), Handler)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nSunucu durduruldu.")

if __name__ == "__main__":
    main()