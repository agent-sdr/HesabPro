/* HesabPro v3.0 — Modern Clean Persian Accounting & POS Client */
"use strict";

const STATE = {
  token: localStorage.getItem("hp_token") || "",
  user: null,
  settings: {},
  profiles: [],
  license: {},
  accounts: [],
  categories: [],
  products: [],
  parties: [],
  tables: [],
  hardware: {},
  openShift: null,
  todayShamsi: "",
  lanUrl: "",
  cart: [],
  priceTier: "retail",
  productStockFilter: "",
  activeTableId: null,
  activeInvoiceId: null,
  selectedPosCat: "",
  lastPrintedInvoiceId: null,
};

const THEMES = [
  { key: "ivory",    label: "روشن مدرن",    sub: "تمیز و مینیمال",     swatch: "linear-gradient(135deg,#ffffff 50%,#4f46e5 50%)" },
  { key: "midnight", label: "شب اقیانوسی",  sub: "تیره و چشم‌نواز",    swatch: "linear-gradient(135deg,#0f172a 50%,#6366f1 50%)" },
  { key: "emerald",  label: "زمردی اجرایی", sub: "رسمی و مالی",        swatch: "linear-gradient(135deg,#f3f7f5 50%,#047857 50%)" },
  { key: "obsidian", label: "کربن خالص",    sub: "مدرن و کم‌نور",      swatch: "linear-gradient(135deg,#121216 50%,#10b981 50%)" },
];

const ICONS = {
  bag: `<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.9"><path d="M6 7h12l1 13H5L6 7z"/><path d="M9 7V5a3 3 0 016 0v2"/></svg>`,
  car: `<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.9"><path d="M5 17H3v-5l2-5h14l2 5v5h-2M7 17a2 2 0 104 0 2 2 0 00-4 0zm6 0a2 2 0 104 0 2 2 0 00-4 0z"/></svg>`,
  cpu: `<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.9"><rect x="6" y="6" width="12" height="12" rx="2"/><path d="M9 2v4M15 2v4M9 18v4M15 18v4M2 9h4M2 15h4M18 9h4M18 15h4"/></svg>`,
  layers: `<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.9"><path d="M12 2L2 7l10 5 10-5-10-5zM2 17l10 5 10-5M2 12l10 5 10-5"/></svg>`,
  box: `<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.9"><path d="M21 8l-9-5-9 5v8l9 5 9-5V8z"/><path d="M3 8l9 5 9-5M12 13v9"/></svg>`,
  droplet: `<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.9"><path d="M12 2.7l5.7 5.7a8 8 0 11-11.4 0L12 2.7z"/></svg>`,
  utensils: `<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.9"><path d="M4 3v7a3 3 0 003 3v8M7 3v7M10 3v7M17 3v18M17 3c2.5 0 4 2.2 4 5.5S19.5 13 17 13"/></svg>`,
  sparkles: `<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.9"><path d="M12 3l1.8 4.8L18.5 9.5l-4.7 1.7L12 16l-1.8-4.8L5.5 9.5l4.7-1.7L12 3z"/></svg>`,
  scale: `<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.9"><path d="M12 3v18M5 7h14M6 7l-3 7h6l-3-7zm12 0l-3 7h6l-3-7z"/></svg>`,
  cart: `<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.9"><circle cx="9" cy="20" r="1.5"/><circle cx="18" cy="20" r="1.5"/><path d="M2 3h3l2.4 12h11l2-8H6.2"/></svg>`,
  factory: `<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.9"><path d="M2 20h20V10l-6 4V10l-6 4V4H2v16z"/></svg>`,
  wrench: `<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.9"><path d="M14.7 6.3a4 4 0 00-5.4 5.4L3 18l3 3 6.3-6.3a4 4 0 005.4-5.4l-2.3 2.3-3-3 2.3-2.3z"/></svg>`,
  sliders: `<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.9"><path d="M4 6h16M4 12h16M4 18h16"/><circle cx="8" cy="6" r="2" fill="var(--surface)"/><circle cx="16" cy="12" r="2" fill="var(--surface)"/><circle cx="10" cy="18" r="2" fill="var(--surface)"/></svg>`,
  trend: `<svg viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="currentColor" stroke-width="2"><path d="M22 7l-8.5 8.5-5-5L2 17"/><path d="M16 7h6v6"/></svg>`,
  wallet: `<svg viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="currentColor" stroke-width="2"><rect x="2" y="5" width="20" height="14" rx="2.5"/><path d="M16 12h4"/></svg>`,
  chart: `<svg viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="currentColor" stroke-width="2"><path d="M18 20V10M12 20V4M6 20v-6"/></svg>`,
  users: `<svg viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="currentColor" stroke-width="2"><circle cx="9" cy="8" r="3.5"/><path d="M2 20a7 7 0 0114 0"/><circle cx="17" cy="9" r="2.5"/><path d="M17 14a5 5 0 015 6"/></svg>`,
};

// ---------------- Formatters ----------------
function isToman() { return (STATE.settings.currency_display || "toman") === "toman"; }
function curLabel() { return isToman() ? "تومان" : "ریال"; }
function toDisplay(rial) {
  if (rial === null || rial === undefined) return 0;
  return isToman() ? Math.round(Number(rial) / 10) : Math.round(Number(rial));
}
function fromDisplay(val) {
  const n = Number(val || 0);
  return isToman() ? Math.round(n * 10) : Math.round(n);
}
function fmtMoney(rial, withUnit = true) {
  if (rial === null || rial === undefined) return "مخفی";
  const str = Number(toDisplay(rial)).toLocaleString("fa-IR");
  return withUnit ? `${str} ${curLabel()}` : str;
}
function esc(s) {
  return String(s ?? "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
}
function getProductPriceForTier(p, tier = STATE.priceTier) {
  if (tier === "vip" && p.vip_price) return Number(p.vip_price);
  if (tier === "wholesale" && p.wholesale_price) return Number(p.wholesale_price);
  return Number(p.sell_price || 0);
}

// ---------------- API, Modals & Toasts ----------------
async function api(path, opts = {}) {
  const headers = Object.assign({}, opts.headers || {});
  if (STATE.token) headers["X-Auth-Token"] = STATE.token;
  if (!(opts.body instanceof FormData) && opts.body !== undefined) {
    headers["Content-Type"] = "application/json";
    if (typeof opts.body !== "string") opts.body = JSON.stringify(opts.body);
  }
  const res = await fetch(path, Object.assign({}, opts, { headers }));
  if (!res.ok) {
    let msg = `خطای سرور (${res.status})`;
    try { const err = await res.json(); msg = err.detail || err.message || msg; } catch (_) {}
    toast(msg, "error");
    throw new Error(msg);
  }
  const ct = res.headers.get("content-type") || "";
  return ct.includes("application/json") ? res.json() : res.text();
}

function toast(msg, type = "info") {
  const wrap = document.getElementById("toast-wrap");
  const el = document.createElement("div");
  el.className = `toast ${type}`;
  el.textContent = msg;
  wrap.appendChild(el);
  setTimeout(() => el.remove(), 3500);
}

function openModal(title, html, large = false) {
  document.getElementById("modal-title").textContent = title;
  document.getElementById("modal-body").innerHTML = html;
  document.getElementById("modal-box").classList.toggle("modal-lg", !!large);
  document.getElementById("modal-backdrop").classList.add("open");
}
function closeModal() { document.getElementById("modal-backdrop").classList.remove("open"); }
document.getElementById("modal-backdrop").addEventListener("click", (e) => { if (e.target.id === "modal-backdrop") closeModal(); });

// ---------------- Code128B SVG Barcode ----------------
const C128_PATTERNS = [
  "212222","222122","222221","121223","121322","131222","122213","122312","132212","221213",
  "221312","231212","112232","122132","122231","113222","123122","123221","223211","221132",
  "221231","213212","223112","312131","311222","321122","321221","312212","322112","322211",
  "212123","212321","232121","111323","131123","131321","112313","132113","132311","211313",
  "231113","231311","112133","112331","132131","113123","113321","133121","313121","211331",
  "231131","213113","213311","213131","311123","311321","331121","312113","312311","332111",
  "314111","221411","431111","111224","111422","121124","121421","141122","141221","112214",
  "112412","122114","122411","142112","142211","241211","221114","413111","241112","134111",
  "111242","121142","121241","114212","124112","124211","411212","421112","421211","212141",
  "214121","412121","111143","111341","131141","114113","114311","411113","411311","113141",
  "114131","311141","411131","211412","211214","211232","2331112"
];
function renderCode128SVG(text, height = 46) {
  const safe = String(text || "000000").replace(/[^\x20-\x7E]/g, "") || "000000";
  const codes = [104]; let checksum = 104;
  for (let i = 0; i < safe.length; i++) { const val = safe.charCodeAt(i) - 32; codes.push(val); checksum += val * (i + 1); }
  codes.push(checksum % 103, 106);
  let x = 10, bars = "";
  for (const c of codes) {
    const pat = C128_PATTERNS[c] || C128_PATTERNS[0];
    for (let j = 0; j < pat.length; j++) {
      const w = parseInt(pat[j], 10) * 1.6;
      if (j % 2 === 0) bars += `<rect x="${x.toFixed(1)}" y="0" width="${w.toFixed(1)}" height="${height}" fill="#000"/>`;
      x += w;
    }
  }
  const totalW = x + 10;
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${totalW.toFixed(1)} ${height + 16}" style="width:100%;max-width:220px;height:auto">${bars}<text x="${(totalW / 2).toFixed(1)}" y="${height + 13}" text-anchor="middle" font-family="monospace" font-size="11" fill="#000">${esc(safe)}</text></svg>`;
}

// ---------------- Themes & Typography Scale ----------------
function applyTheme(theme) {
  const valid = THEMES.some((t) => t.key === theme) ? theme : "ivory";
  document.documentElement.setAttribute("data-theme", valid);
  localStorage.setItem("hp_theme", valid);
  STATE.settings.theme = valid;
  renderThemePicker();
}
function cycleTheme() {
  const cur = document.documentElement.getAttribute("data-theme") || "ivory";
  const idx = THEMES.findIndex((t) => t.key === cur);
  const next = THEMES[(idx + 1) % THEMES.length];
  applyTheme(next.key);
  toast(`تم ظاهری: ${next.label}`, "info");
  api("/api/settings", { method: "PUT", body: { theme: next.key } }).catch(() => {});
}
function applyFontScale(scale) {
  const valid = ["compact", "normal", "large"].includes(scale) ? scale : "normal";
  document.documentElement.setAttribute("data-scale", valid);
  localStorage.setItem("hp_scale", valid);
  STATE.settings.font_scale = valid;
  document.querySelectorAll("#scale-picker .seg-btn").forEach((b) => b.classList.toggle("active", b.dataset.scale === valid));
}
function setFontScale(scale) {
  applyFontScale(scale);
  api("/api/settings", { method: "PUT", body: { font_scale: scale } }).catch(() => {});
}
function renderThemePicker() {
  const grid = document.getElementById("theme-picker-grid");
  if (!grid) return;
  const cur = document.documentElement.getAttribute("data-theme") || "ivory";
  grid.innerHTML = THEMES.map((t) => `
    <div class="theme-card ${cur === t.key ? "active" : ""}" onclick="selectTheme('${t.key}')">
      <div class="theme-swatch" style="background:${t.swatch}"></div>
      <div><div style="font-weight:700;font-size:13px">${t.label}</div><div style="font-size:11px;color:var(--text-muted)">${t.sub}</div></div>
    </div>`).join("");
}
function selectTheme(key) {
  applyTheme(key);
  api("/api/settings", { method: "PUT", body: { theme: key } }).catch(() => {});
}

// ---------------- Command Palette (Ctrl+K) ----------------
function openCommandPalette() {
  document.getElementById("cmd-backdrop").classList.add("open");
  const inp = document.getElementById("cmd-input");
  inp.value = "";
  inp.focus();
  renderCommandResults("");
}
function closeCommandPalette() { document.getElementById("cmd-backdrop").classList.remove("open"); }
document.getElementById("cmd-backdrop").addEventListener("click", (e) => { if (e.target.id === "cmd-backdrop") closeCommandPalette(); });

let cmdTimer = null;
document.getElementById("cmd-input").addEventListener("input", (e) => {
  clearTimeout(cmdTimer);
  const q = e.target.value.trim();
  cmdTimer = setTimeout(() => renderCommandResults(q), 140);
});

async function renderCommandResults(q) {
  const box = document.getElementById("cmd-results");
  if (!q) {
    const shortcuts = [
      ["فروش جدید در صندوق (POS)", "صندوق", "switchView('pos')"],
      ["تعریف کالای جدید", "کالاها", "switchView('products'); openProductModal()"],
      ["انبارگردانی و تعدیل موجودی", "انبار", "switchView('products'); openStocktakeModal()"],
      ["گزارش سود و زیان (P&L)", "مالی", "switchView('finance'); showFinanceTab('pnl')"],
      ["انتقال وجه بین حساب‌ها", "حساب‌ها", "switchView('finance'); showFinanceTab('accounts')"],
      ["تغییر تم و فونت برنامه", "ظاهر", "switchView('settings'); showSettingsTab('appearance')"],
      ["تعریف مشتری یا شرکت جدید", "اشخاص", "switchView('parties'); openPartyModal()"],
    ];
    box.innerHTML = `<div class="nav-group-label" style="padding-top:4px">دسترسی سریع</div>` +
      shortcuts.map(([lbl, tag, fn]) => `<div class="cmd-item" onclick="closeCommandPalette(); ${fn}"><span>${lbl}</span><span class="badge badge-muted">${tag}</span></div>`).join("");
    return;
  }
  const res = await api(`/api/search?q=${encodeURIComponent(q)}`);
  let html = "";
  if (res.products.length) {
    html += `<div class="nav-group-label">کالاها</div>` + res.products.map((p) =>
      `<div class="cmd-item" onclick="closeCommandPalette(); switchView('pos'); addToCartById(${p.id});">
        <span><strong>${esc(p.name)}</strong> ${p.barcode ? `<small dir="ltr" style="color:var(--text-muted)">(${esc(p.barcode)})</small>` : ""}</span>
        <span class="badge badge-primary num">${fmtMoney(p.sell_price)}</span>
      </div>`).join("");
  }
  if (res.parties.length) {
    html += `<div class="nav-group-label">اشخاص و شرکت‌ها</div>` + res.parties.map((p) =>
      `<div class="cmd-item" onclick="closeCommandPalette(); switchView('parties'); openPartyLedgerModal(${p.id});">
        <span><strong>${esc(p.name)}</strong> <small style="color:var(--text-muted)">${esc(p.phone || "")}</small></span>
        <span class="badge ${p.balance > 0 ? "badge-danger" : "badge-muted"} num">${fmtMoney(Math.abs(p.balance))}</span>
      </div>`).join("");
  }
  if (res.invoices.length) {
    html += `<div class="nav-group-label">فاکتورها</div>` + res.invoices.map((i) =>
      `<div class="cmd-item" onclick="closeCommandPalette(); printInvoiceAuto(${i.id});">
        <span><strong dir="ltr">${esc(i.invoice_no)}</strong> — ${esc(i.party_name || "گذری")}</span>
        <span class="badge badge-success num">${fmtMoney(i.total_amount)}</span>
      </div>`).join("");
  }
  box.innerHTML = html || `<div style="padding:24px;text-align:center;color:var(--text-muted)">نتیجه‌ای برای «${esc(q)}» یافت نشد.</div>`;
}

// ---------------- Bootstrap & Shell ----------------
async function initApp() {
  try {
    const data = await api("/api/bootstrap");
    STATE.user = data.user;
    STATE.settings = data.settings || {};
    STATE.profiles = data.profiles || [];
    STATE.license = data.license || {};
    STATE.accounts = data.accounts || [];
    STATE.categories = data.categories || [];
    STATE.openShift = data.open_shift;
    STATE.hardware = data.hardware || {};
    STATE.todayShamsi = data.today_shamsi || "";
    STATE.lanUrl = data.lan_url || "";

    applyTheme(STATE.settings.theme || localStorage.getItem("hp_theme") || "ivory");
    applyFontScale(STATE.settings.font_scale || localStorage.getItem("hp_scale") || "normal");
    applyShellState();
    restoreDraftCart();

    if (STATE.settings.onboarding_done !== "1") {
      openOnboardingModal();
    }
    await Promise.all([loadDashboard(), loadProducts(), loadParties()]);
  } catch (e) { console.error(e); }
}

function applyShellState() {
  const s = STATE.settings;
  document.getElementById("sidebar-store-name").textContent = s.store_name || "حساب‌پرو";
  const activeProf = STATE.profiles.find((p) => p.key === s.business_type);
  document.getElementById("sidebar-profile-label").textContent = activeProf ? activeProf.title : "سیستم حسابداری جامع";
  document.getElementById("topbar-date").textContent = STATE.todayShamsi;

  const fullName = STATE.user?.full_name || "مدیر";
  document.getElementById("sidebar-user-name").textContent = fullName;
  document.getElementById("sidebar-user-avatar").textContent = fullName.trim().charAt(0) || "م";
  document.getElementById("sidebar-user-role").textContent = STATE.user?.role === "admin" ? "مدیر کل" : "صندوقدار / کاربر";
  document.querySelectorAll(".cur-lbl").forEach((el) => (el.textContent = curLabel()));

  const hasTables = s.enable_tables === "1";
  const hasProd = s.enable_production === "1";
  const hasTiers = s.enable_wholesale_tiers === "1";
  const hasLog = s.enable_logistics === "1";
  const hasProforma = s.enable_proforma !== "0";

  document.getElementById("nav-tables").style.display = hasTables ? "flex" : "none";
  document.getElementById("nav-production").style.display = hasProd ? "flex" : "none";
  document.getElementById("pos-restaurant-controls").style.display = (hasTables || s.enable_kitchen_print === "1") ? "block" : "none";
  document.getElementById("btn-save-table").style.display = hasTables ? "inline-flex" : "none";
  document.getElementById("pos-extra-fee-wrap").style.display = (hasTables || s.enable_kitchen_print === "1") ? "block" : "none";
  document.getElementById("pos-tier-bar").style.display = hasTiers ? "flex" : "none";
  document.getElementById("pos-logistics-box").style.display = hasLog ? "block" : "none";
  document.getElementById("btn-save-proforma").style.display = hasProforma ? "inline-flex" : "none";

  const posCont = document.getElementById("pos-container");
  const touch = s.pos_layout === "touch";
  posCont.classList.toggle("pos-touch", touch);
  document.getElementById("pos-layout-btn").textContent = touch ? "نمای کیبوردی" : "نمای لمسی";

  const lic = STATE.license;
  const pill = document.getElementById("sidebar-license-pill");
  const ro = document.getElementById("readonly-banner");
  if (lic.status === "licensed") {
    pill.innerHTML = `<span class="badge badge-success" style="width:100%;justify-content:center">لایسنس فعال • ${esc(lic.customer)}</span>`;
    ro.style.display = "none";
  } else if (lic.status === "trial") {
    pill.innerHTML = `<span class="badge badge-primary" style="width:100%;justify-content:center">نسخه آزمایشی (${lic.days_left} روز)</span>`;
    ro.style.display = "none";
  } else {
    pill.innerHTML = `<span class="badge badge-danger" style="width:100%;justify-content:center">حالت فقط‌خواندنی</span>`;
    document.getElementById("readonly-msg").textContent = lic.message || "لطفاً لایسنس برنامه را فعال کنید.";
    ro.style.display = "flex";
  }

  const canBuy = STATE.user?.permissions?.can_see_buy_price ?? STATE.user?.role === "admin";
  document.getElementById("th-buy-price").style.display = canBuy ? "" : "none";
  document.getElementById("audit-card").style.display = STATE.user?.role === "admin" ? "block" : "none";
  populateAccountDropdowns();
}

function populateAccountDropdowns() {
  const opts = STATE.accounts.map((a) => `<option value="${a.id}">${esc(a.name)}</option>`).join("");
  ["tx-account", "tr-from", "tr-to"].forEach((id) => {
    const el = document.getElementById(id);
    if (el) el.innerHTML = opts;
  });
  const toEl = document.getElementById("tr-to");
  if (toEl && STATE.accounts.length > 1) toEl.selectedIndex = 1;
}

function switchView(view) {
  document.querySelectorAll(".view-section").forEach((s) => s.classList.remove("active"));
  document.querySelectorAll(".nav-item").forEach((b) => b.classList.remove("active"));
  const sec = document.getElementById(`view-${view}`);
  if (sec) sec.classList.add("active");
  const btn = document.querySelector(`.nav-item[data-view="${view}"]`);
  if (btn) {
    btn.classList.add("active");
    document.getElementById("topbar-title").textContent = btn.textContent.trim();
  }
  document.getElementById("sidebar").classList.remove("open");

  if (view === "dashboard") loadDashboard();
  if (view === "pos") { renderPosCatalog(); renderCart(); }
  if (view === "tables") loadTables();
  if (view === "production") loadProductionView();
  if (view === "products") loadProducts();
  if (view === "invoices") loadInvoices();
  if (view === "parties") loadParties();
  if (view === "cheques") loadChequesAndInstallments();
  if (view === "finance") { loadFinanceView(); loadPnlReport(); }
  if (view === "settings") populateSettingsView();
}
document.querySelectorAll(".nav-item").forEach((btn) => btn.addEventListener("click", () => switchView(btn.dataset.view)));
function toggleSidebar() { document.getElementById("sidebar").classList.toggle("open"); }

// ---------------- Clean Onboarding (Zero Sample Products!) ----------------
let selectedOnboardingProfile = "shop";
let selectedOnboardingTheme = "ivory";
function openOnboardingModal() {
  selectedOnboardingProfile = STATE.settings.business_type || "shop";
  selectedOnboardingTheme = STATE.settings.theme || "ivory";
  const cardsHtml = STATE.profiles.map((p) => `
    <div class="profile-card ${selectedOnboardingProfile === p.key ? "selected" : ""}" id="ob-${p.key}" onclick="pickOnboarding('${p.key}')">
      <div style="display:flex;align-items:center;gap:8px;color:var(--primary)">
        ${ICONS[p.icon] || ICONS.sliders}
        <strong style="color:var(--text);font-size:13.5px">${esc(p.title)}</strong>
      </div>
      <div style="font-size:11.5px;color:var(--text-muted);line-height:1.5">${esc(p.desc)}</div>
    </div>`).join("");
  openModal("راه‌اندازی اولیه کسب‌وکار", `
    <p style="color:var(--text-muted);margin-top:0;font-size:13px">نوع فعالیت خود را انتخاب کنید تا فقط ابزارها و ماژول‌های مرتبط با کار شما فعال شوند (سیستم کاملاً تمیز و بدون کالای آزمایشی آماده ثبت اطلاعات واقعی شماست):</p>
    <div class="profiles-grid">${cardsHtml}</div>
    <div class="form-row">
      <div class="field"><label>نام فروشگاه / شرکت / کارخانه</label><input class="input" id="ob-name" value="${esc(STATE.settings.store_name || "")}" placeholder="مثلاً فروشگاه مرکزی" /></div>
      <div class="field"><label>واحد پول نمایشی</label><select class="select" id="ob-currency"><option value="toman">تومان</option><option value="rial">ریال</option></select></div>
      <div class="field"><label>تم ظاهری</label>
        <select class="select" id="ob-theme" onchange="applyTheme(this.value)">
          ${THEMES.map((t) => `<option value="${t.key}" ${selectedOnboardingTheme === t.key ? "selected" : ""}>${t.label}</option>`).join("")}
        </select>
      </div>
    </div>
    <button class="btn btn-primary btn-lg" style="width:100%" onclick="submitOnboarding()">ذخیره و ورود به برنامه</button>
  `, true);
}
function pickOnboarding(type) {
  selectedOnboardingProfile = type;
  STATE.profiles.forEach((p) => { const el = document.getElementById(`ob-${p.key}`); if (el) el.classList.toggle("selected", p.key === type); });
}
async function submitOnboarding() {
  const store_name = document.getElementById("ob-name").value.trim() || "کسب‌وکار من";
  const currency_display = document.getElementById("ob-currency").value;
  const theme = document.getElementById("ob-theme").value;
  await api("/api/onboarding", { method: "POST", body: { business_type: selectedOnboardingProfile, store_name, currency_display, theme } });
  closeModal();
  toast("تنظیمات صنف با موفقیت ذخیره شد.", "success");
  await initApp();
}

// ---------------- Dashboard ----------------
async function loadDashboard() {
  const d = await api("/api/dashboard");
  const kpis = [
    { label: `فروش امروز (${d.today_sales_count} فاکتور)`, value: fmtMoney(d.today_sales_total), sub: `فروش ماه جاری: ${fmtMoney(d.month_sales_total)}`, icon: ICONS.trend, color: "var(--primary)" },
    { label: "دریافتی نقد و کارتخوان امروز", value: fmtMoney(d.today_cash + d.today_pos), sub: `نقد: ${fmtMoney(d.today_cash)} • کارتخوان: ${fmtMoney(d.today_pos)}`, icon: ICONS.wallet, color: "var(--success)" },
    { label: "سود واقعی امروز", value: d.today_profit === null ? "مخفی" : fmtMoney(d.today_profit), sub: d.month_profit === null ? "محدود" : `سود ماه جاری: ${fmtMoney(d.month_profit)}`, icon: ICONS.chart, color: "var(--primary)" },
    { label: "طلب از مشتریان و شرکت‌ها", value: fmtMoney(d.total_receivables), sub: `بدهی به تامین‌کنندگان: ${fmtMoney(d.total_payables)}`, icon: ICONS.users, color: "var(--warning)" },
  ];
  document.getElementById("dash-kpis").innerHTML = kpis.map((k) => `
    <div class="kpi-card">
      <div class="kpi-top"><span class="kpi-label">${k.label}</span><span class="kpi-icon" style="color:${k.color}">${k.icon}</span></div>
      <div class="kpi-value" style="color:${k.color}">${k.value}</div>
      <div class="kpi-sub">${k.sub}</div>
    </div>`).join("");

  const chartBox = document.getElementById("dash-hourly-chart");
  if (!d.hourly_sales.length) {
    chartBox.innerHTML = `<div class="empty-state" style="padding:28px"><div class="empty-icon">${ICONS.chart}</div><h4>هنوز فروشی ثبت نشده است</h4><p>پس از ثبت اولین فاکتور، نمودار ساعات پرفروش اینجا ترسیم می‌شود.</p></div>`;
  } else {
    const maxV = Math.max(...d.hourly_sales.map((h) => h.total), 1);
    const bars = d.hourly_sales.map((h, idx) => {
      const bh = Math.max(10, Math.round((h.total / maxV) * 120));
      const x = 18 + idx * 46;
      return `<g><rect x="${x}" y="${135 - bh}" width="28" height="${bh}" rx="7" fill="var(--primary)" opacity="0.9"/><text x="${x + 14}" y="154" text-anchor="middle" font-size="11" fill="var(--text-muted)">${h.hour}:00</text></g>`;
    }).join("");
    chartBox.innerHTML = `<svg viewBox="0 0 ${Math.max(320, 36 + d.hourly_sales.length * 46)} 166" style="width:100%;height:175px">${bars}</svg>`;
  }

  document.getElementById("dash-accounts").innerHTML = d.accounts.map((a) => `
    <div style="display:flex;justify-content:space-between;align-items:center;padding:10px 0;border-bottom:1px solid var(--border)">
      <span style="font-weight:600">${esc(a.name)}</span>
      <span class="num" style="font-weight:800;color:${a.current_balance >= 0 ? "var(--success)" : "var(--danger)"}">${fmtMoney(a.current_balance)}</span>
    </div>`).join("");

  document.getElementById("dash-low-stock").innerHTML = d.low_stock.length
    ? d.low_stock.map((p) => `<div style="display:flex;justify-content:space-between;padding:7px 0;border-bottom:1px solid var(--border)"><span>${esc(p.name)}</span><span class="badge badge-danger num">${p.stock_qty} ${esc(p.base_unit)}</span></div>`).join("")
    : `<p style="color:var(--text-muted);font-size:12.5px;margin:6px 0">کالایی با هشدار کمبود موجودی ندارید.</p>`;

  let alertsHtml = "";
  d.expiring_batches.forEach((b) => { alertsHtml += `<div style="display:flex;justify-content:space-between;padding:7px 0;border-bottom:1px solid var(--border)"><span>انقضای ${esc(b.name)} (${b.qty_remaining})</span><span class="badge badge-warning num">${b.expiry_str}</span></div>`; });
  d.due_cheques.forEach((c) => { alertsHtml += `<div style="display:flex;justify-content:space-between;padding:7px 0;border-bottom:1px solid var(--border)"><span>چک ${c.direction === "received" ? "دریافتی" : "پرداختی"} (${esc(c.party_name || c.bank_name)})</span><span class="badge badge-danger num">${c.due_date_str} • ${fmtMoney(c.amount)}</span></div>`; });
  document.getElementById("dash-alerts").innerHTML = alertsHtml || `<p style="color:var(--text-muted);font-size:12.5px;margin:6px 0">چک نزدیک به سررسید یا کالای در شرف انقضا وجود ندارد.</p>`;

  document.getElementById("dash-dead-stock").innerHTML = d.dead_stock.length
    ? d.dead_stock.map((p) => `<div style="display:flex;justify-content:space-between;padding:7px 0;border-bottom:1px solid var(--border)"><span>${esc(p.name)} (${p.stock_qty})</span><span class="badge badge-muted num">${fmtMoney(p.sell_price * p.stock_qty)}</span></div>`).join("")
    : `<p style="color:var(--text-muted);font-size:12.5px;margin:6px 0">کالای راکدی یافت نشد.</p>`;
}

// ---------------- Global Keyboard Shortcuts & Barcode Scanner ----------------
let scanBuf = "", lastKeyTs = 0;
document.addEventListener("keydown", (e) => {
  if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") {
    e.preventDefault(); openCommandPalette(); return;
  }
  if (e.key === "Escape") {
    if (document.getElementById("cmd-backdrop").classList.contains("open")) { closeCommandPalette(); return; }
    if (document.getElementById("modal-backdrop").classList.contains("open")) { closeModal(); return; }
  }

  const posActive = document.getElementById("view-pos").classList.contains("active");
  const modalOpen = document.getElementById("modal-backdrop").classList.contains("open") || document.getElementById("cmd-backdrop").classList.contains("open");
  if (!posActive || modalOpen) return;

  if (e.key === "F2") { e.preventDefault(); quickCheckout("cash"); return; }
  if (e.key === "F4") { e.preventDefault(); quickCheckout("pos"); return; }
  if (e.key === "F6") { e.preventDefault(); holdCurrentCart(); return; }
  if (e.key === "F8") { e.preventDefault(); document.getElementById("pos-discount").focus(); return; }
  if (e.key === "F9") { e.preventDefault(); if (STATE.lastPrintedInvoiceId) printInvoiceAuto(STATE.lastPrintedInvoiceId); return; }

  const tag = (document.activeElement?.tagName || "").toLowerCase();
  if (tag === "input" || tag === "textarea" || tag === "select") return;
  const now = Date.now();
  if (now - lastKeyTs > 90) scanBuf = "";
  lastKeyTs = now;
  if (e.key === "Enter" && scanBuf.length >= 4) {
    e.preventDefault(); const code = scanBuf; scanBuf = ""; handleBarcodeScan(code);
  } else if (e.key.length === 1) scanBuf += e.key;
});

document.getElementById("pos-search").addEventListener("keydown", (e) => {
  if (e.key === "Enter") { e.preventDefault(); const v = e.target.value.trim(); if (v) handleBarcodeScan(v, true); }
});
document.getElementById("pos-search").addEventListener("input", () => renderPosCatalog());

// ---------------- POS Engine ----------------
function setPriceTier(tier) {
  STATE.priceTier = tier;
  document.querySelectorAll(".tier-btn").forEach((b) => b.classList.toggle("active", b.dataset.tier === tier));
  STATE.cart.forEach((it) => {
    const p = STATE.products.find((x) => x.id === it.product_id);
    if (p && !it.unit_id && !it.variant_id) it.unit_price = getProductPriceForTier(p, tier);
  });
  saveDraftCart(); renderPosCatalog(); renderCart();
}

async function handleBarcodeScan(code, fallbackFirstMatch = false) {
  const res = await api(`/api/products/scan/${encodeURIComponent(code)}`);
  if (res.found) {
    addToCart(res.product, { qty: res.qty || 1, variant: res.variant || null, unit: res.unit || null });
    document.getElementById("pos-search").value = ""; renderPosCatalog(); return;
  }
  if (fallbackFirstMatch) {
    const match = filterPosProducts()[0];
    if (match) { clickProductInPos(match.id); document.getElementById("pos-search").value = ""; renderPosCatalog(); return; }
  }
  toast(res.message || "کالا یافت نشد", "warning");
}

function filterPosProducts() {
  const q = (document.getElementById("pos-search").value || "").trim().toLowerCase();
  return STATE.products.filter((p) => {
    if (p.product_type === "ingredient") return false;
    if (STATE.selectedPosCat && String(p.category_id) !== String(STATE.selectedPosCat)) return false;
    if (!q) return true;
    return (p.search_normalized || "").includes(q) || (p.name || "").toLowerCase().includes(q)
      || (p.barcode || "").toLowerCase().includes(q) || (p.part_number || "").toLowerCase().includes(q)
      || (p.compatibility_spec || "").toLowerCase().includes(q);
  });
}

function renderPosCatalog() {
  document.getElementById("pos-cat-pills").innerHTML =
    `<button class="btn btn-sm ${!STATE.selectedPosCat ? "btn-primary" : ""}" onclick="selectPosCat('')">همه</button>` +
    STATE.categories.map((c) => `<button class="btn btn-sm ${String(STATE.selectedPosCat) === String(c.id) ? "btn-primary" : ""}" onclick="selectPosCat('${c.id}')">${esc(c.name)}</button>`).join("");

  const list = filterPosProducts();
  const grid = document.getElementById("pos-catalog");
  if (!list.length) {
    grid.innerHTML = `<div class="empty-state" style="grid-column:1/-1">
      <div class="empty-icon">${ICONS.box}</div>
      <h4>هنوز کالایی ثبت نشده است</h4>
      <p>برای شروع فروش، اولین کالا یا خدمت خود را تعریف کنید یا لیست کالاها را از اکسل وارد نمایید.</p>
      <button class="btn btn-primary btn-sm" onclick="switchView('products'); openProductModal();">+ تعریف اولین کالا</button>
    </div>`;
    return;
  }
  grid.innerHTML = list.map((p) => {
    const price = getProductPriceForTier(p);
    return `<div class="pos-item-card" onclick="clickProductInPos(${p.id})">
      <div>
        <div class="pos-item-name">${esc(p.name)}</div>
        ${p.compatibility_spec ? `<div style="font-size:11px;color:var(--text-muted);margin-top:2px">${esc(p.compatibility_spec)}</div>` : ""}
      </div>
      <div>
        <div class="pos-item-price">${fmtMoney(price)}</div>
        <div class="pos-item-meta">
          <span>موجودی: ${p.product_type === "service" ? "خدمات" : p.stock_qty}</span>
          <span>${p.variants?.length ? p.variants.length + " مدل" : (p.units?.length ? "چندواحدی" : esc(p.base_unit))}</span>
        </div>
      </div>
    </div>`;
  }).join("");
}
function selectPosCat(cid) { STATE.selectedPosCat = cid; renderPosCatalog(); }
function togglePosLayout() {
  const next = STATE.settings.pos_layout === "touch" ? "keyboard" : "touch";
  STATE.settings.pos_layout = next; applyShellState();
  api("/api/settings", { method: "PUT", body: { pos_layout: next } }).catch(() => {});
}

function clickProductInPos(pid) {
  const p = STATE.products.find((x) => x.id === pid);
  if (!p) return;
  if (STATE.settings.enable_variants === "1" && p.variants?.length) {
    openModal(`انتخاب مدل / رنگ / سایز: ${p.name}`, p.variants.map((v) => `
      <button class="btn" style="width:100%;justify-content:space-between;margin-bottom:8px" onclick="addVariantFromModal(${p.id}, ${v.id})">
        <span>${esc(v.variant_name)}</span><span class="num">موجودی: ${v.stock_qty} | ${fmtMoney(v.sell_price_override || getProductPriceForTier(p))}</span>
      </button>`).join(""));
    return;
  }
  if (STATE.settings.enable_multi_unit === "1" && p.units?.length) {
    openModal(`انتخاب واحد فروش: ${p.name}`, `
      <button class="btn btn-primary" style="width:100%;justify-content:space-between;margin-bottom:8px" onclick="addToCartById(${p.id}); closeModal();">
        <span>${esc(p.base_unit)} (واحد پایه)</span><span class="num">${fmtMoney(getProductPriceForTier(p))}</span>
      </button>` + p.units.map((u) => `
      <button class="btn" style="width:100%;justify-content:space-between;margin-bottom:8px" onclick="addUnitFromModal(${p.id}, ${u.id})">
        <span>${esc(u.unit_name)} (×${u.conversion_factor})</span><span class="num">${fmtMoney(u.sell_price)}</span>
      </button>`).join(""));
    return;
  }
  addToCart(p);
}
function addToCartById(pid) { const p = STATE.products.find((x) => x.id === pid); if (p) addToCart(p); }
function addVariantFromModal(pid, vid) {
  const p = STATE.products.find((x) => x.id === pid), v = p?.variants?.find((x) => x.id === vid);
  if (p && v) addToCart(p, { variant: v, overridePrice: v.sell_price_override || getProductPriceForTier(p) });
  closeModal();
}
function addUnitFromModal(pid, uid) {
  const p = STATE.products.find((x) => x.id === pid), u = p?.units?.find((x) => x.id === uid);
  if (p && u) addToCart(p, { unit: u, overridePrice: u.sell_price });
  closeModal();
}

function addToCart(prod, opts = {}) {
  const vid = opts.variant?.id || null, uid = opts.unit?.id || null;
  const minOrd = (!uid && prod.min_order_qty > 0) ? Number(prod.min_order_qty) : 0;
  const qty = Number(opts.qty || (minOrd > 0 ? minOrd : 1));
  const unitPrice = Number(opts.overridePrice ?? getProductPriceForTier(prod));
  const existing = STATE.cart.find((i) => i.product_id === prod.id && i.variant_id === vid && i.unit_id === uid);
  if (existing) {
    existing.qty = Math.round((existing.qty + Number(opts.qty || 1)) * 1000) / 1000;
  } else {
    STATE.cart.push({
      product_id: prod.id, product_name: prod.name,
      variant_id: vid, variant_name: opts.variant?.variant_name || "",
      unit_id: uid, unit_name: opts.unit?.unit_name || prod.base_unit || "عدد",
      conversion_factor: opts.unit?.conversion_factor || 1,
      min_order_qty: minOrd, max_order_qty: Number(prod.max_order_qty || 0),
      qty, unit_price: unitPrice,
      cost_hint: Number(prod.last_buy_price || prod.avg_buy_price || 0) * (opts.unit?.conversion_factor || 1),
      discount_amount: 0, serial_number: "", item_note: "",
      kitchen_printer_group: prod.kitchen_printer_group || "kitchen",
    });
  }
  saveDraftCart(); renderCart();
}
function saveDraftCart() { try { localStorage.setItem("hp_draft_cart", JSON.stringify(STATE.cart)); } catch (_) {} }
function restoreDraftCart() { try { const raw = localStorage.getItem("hp_draft_cart"); if (raw) STATE.cart = JSON.parse(raw) || []; } catch (_) { STATE.cart = []; } }

function calcCartTotals() {
  const subtotal = STATE.cart.reduce((s, i) => s + Math.max(0, Math.round(i.qty * i.unit_price) - (i.discount_amount || 0)), 0);
  const discount = fromDisplay(document.getElementById("pos-discount")?.value || 0);
  const extraFee = fromDisplay(document.getElementById("pos-extra-fee")?.value || 0);
  const freight = STATE.settings.enable_logistics === "1" ? fromDisplay(document.getElementById("pos-freight")?.value || 0) : 0;
  const taxRate = Number(STATE.settings.tax_rate || 0);
  const taxable = Math.max(0, subtotal - discount);
  const tax = Math.round(taxable * (taxRate / 100));
  const total = Math.max(0, taxable + tax + extraFee + freight);
  return { subtotal, discount, tax, extraFee, freight, total };
}

function renderCart() {
  const list = document.getElementById("pos-cart-list");
  const tblBar = document.getElementById("pos-active-table-bar");
  if (STATE.activeTableId) {
    const t = STATE.tables.find((x) => x.id === STATE.activeTableId);
    tblBar.style.display = "block";
    tblBar.innerHTML = `<span class="badge badge-danger">سفارش روی ${esc(t?.table_number || "میز")}</span> <button class="btn btn-sm" onclick="STATE.activeTableId=null;STATE.activeInvoiceId=null;renderCart()">جدا کردن</button>`;
  } else tblBar.style.display = "none";

  if (!STATE.cart.length) {
    list.innerHTML = `<div style="padding:32px 12px;text-align:center;color:var(--text-muted);font-size:13px">سبد فروش خالی است؛ کالا انتخاب یا بارکد اسکن کنید.</div>`;
  } else {
    list.innerHTML = STATE.cart.map((it, idx) => {
      const lineTotal = Math.max(0, Math.round(it.qty * it.unit_price) - (it.discount_amount || 0));
      const belowCost = it.cost_hint > 0 && (lineTotal / Math.max(0.001, it.qty)) < it.cost_hint;
      const orderWarn = (it.min_order_qty > 0 && it.qty < it.min_order_qty) ? `حداقل سفارش ${it.min_order_qty}` : ((it.max_order_qty > 0 && it.qty > it.max_order_qty) ? `حداکثر ${it.max_order_qty}` : "");
      return `<div class="cart-row">
        <div style="flex:1;min-width:0">
          <div style="font-weight:700;font-size:13.5px">${esc(it.product_name)} ${it.variant_name ? `<span class="badge badge-muted">${esc(it.variant_name)}</span>` : ""}</div>
          <div style="font-size:12px;color:var(--text-muted)" class="num">
            ${fmtMoney(it.unit_price)} × ${it.qty} ${esc(it.unit_name)} = <strong style="color:var(--text)">${fmtMoney(lineTotal)}</strong>
            ${belowCost ? `<span class="badge badge-danger">زیر قیمت خرید</span>` : ""}
            ${orderWarn ? `<span class="badge badge-warning">${orderWarn}</span>` : ""}
          </div>
          ${it.serial_number ? `<div style="font-size:11px;color:var(--primary)" dir="ltr">SN: ${esc(it.serial_number)}</div>` : ""}
          ${it.item_note ? `<div style="font-size:11.5px;color:var(--warning)">${esc(it.item_note)}</div>` : ""}
        </div>
        <div class="qty-ctrl">
          <button class="btn btn-sm" onclick="changeCartQty(${idx}, 1)">+</button>
          <input class="input num" type="number" step="any" value="${it.qty}" onchange="setCartQty(${idx}, this.value)" />
          <button class="btn btn-sm" onclick="changeCartQty(${idx}, -1)">-</button>
          <button class="btn btn-ghost btn-sm" title="ویرایش قیمت / سریال / توضیح" onclick="editCartItemMeta(${idx})">ویرایش</button>
          <button class="btn btn-ghost btn-sm" style="color:var(--danger)" onclick="removeCartItem(${idx})">×</button>
        </div>
      </div>`;
    }).join("");
  }
  document.getElementById("pos-grand-total").textContent = fmtMoney(calcCartTotals().total);
}

function changeCartQty(idx, delta) {
  STATE.cart[idx].qty = Math.round((STATE.cart[idx].qty + delta) * 1000) / 1000;
  if (STATE.cart[idx].qty <= 0) STATE.cart.splice(idx, 1);
  saveDraftCart(); renderCart();
}
function setCartQty(idx, val) { const q = parseFloat(val); if (!q || q <= 0) STATE.cart.splice(idx, 1); else STATE.cart[idx].qty = q; saveDraftCart(); renderCart(); }
function removeCartItem(idx) { STATE.cart.splice(idx, 1); saveDraftCart(); renderCart(); }
function clearCart() {
  STATE.cart = []; STATE.activeInvoiceId = null; STATE.activeTableId = null;
  ["pos-discount", "pos-extra-fee", "pos-freight"].forEach((id) => { const el = document.getElementById(id); if (el) el.value = 0; });
  ["pos-weighbridge", "pos-driver", "pos-plate", "pos-project", "pos-vehicle"].forEach((id) => { const el = document.getElementById(id); if (el) el.value = ""; });
  saveDraftCart(); renderCart();
}
function editCartItemMeta(idx) {
  const it = STATE.cart[idx];
  openModal(`جزئیات ردیف: ${it.product_name}`, `
    <div class="form-row">
      <div class="field"><label>قیمت واحد (${curLabel()})</label><input class="input" type="number" id="cm-price" value="${toDisplay(it.unit_price)}" /></div>
      <div class="field"><label>تخفیف ردیف (${curLabel()})</label><input class="input" type="number" id="cm-disc" value="${toDisplay(it.discount_amount)}" /></div>
    </div>
    <div class="field"><label>شماره سریال / IMEI / کد شاسی</label><input class="input" id="cm-serial" dir="ltr" value="${esc(it.serial_number)}" /></div>
    <div class="field"><label>توضیح ردیف</label><input class="input" id="cm-note" value="${esc(it.item_note)}" /></div>
    <button class="btn btn-primary" onclick="saveCartItemMeta(${idx})">اعمال تغییرات</button>
  `);
}
function saveCartItemMeta(idx) {
  const it = STATE.cart[idx];
  it.unit_price = fromDisplay(document.getElementById("cm-price").value);
  it.discount_amount = fromDisplay(document.getElementById("cm-disc").value);
  it.serial_number = document.getElementById("cm-serial").value.trim();
  it.item_note = document.getElementById("cm-note").value.trim();
  saveDraftCart(); renderCart(); closeModal();
}

async function quickCheckout(method) {
  if (!STATE.cart.length) return toast("سبد فروش خالی است.", "warning");
  const totals = calcCartTotals();
  if (method === "pos" && STATE.hardware?.pos_terminal?.enabled) {
    toast("در حال ارسال مبلغ به کارتخوان...", "info");
    try { const pr = await api("/api/hardware/pos-pay", { method: "POST", body: { amount_rial: totals.total } }); toast(pr.message || "تایید شد", "success"); } catch (_) { return; }
  }
  const acc = STATE.accounts.find((a) => a.type === method) || STATE.accounts[0];
  await finalizeCartInvoice("finalized", [{ account_id: acc?.id || 1, method, amount: totals.total }]);
  if (method === "cash" && STATE.hardware?.receipt_printer?.open_drawer_on_cash) {
    api("/api/hardware/drawer-kick", { method: "POST" }).catch(() => {});
  }
}

function openSplitPaymentModal() {
  if (!STATE.cart.length) return toast("سبد فروش خالی است.", "warning");
  const t = calcCartTotals();
  openModal(`تسویه ترکیبی، نسیه یا اقساط (${fmtMoney(t.total)})`, `
    <div class="form-row">
      <div class="field"><label>نقدی (${curLabel()})</label><input class="input" type="number" id="sp-cash" value="0" min="0" /></div>
      <div class="field"><label>کارتخوان (${curLabel()})</label><input class="input" type="number" id="sp-pos" value="${toDisplay(t.total)}" min="0" /></div>
      <div class="field"><label>کارت به کارت / حواله (${curLabel()})</label><input class="input" type="number" id="sp-c2c" value="0" min="0" /></div>
    </div>
    <p style="font-size:12px;color:var(--text-muted)">مانده پرداخت‌نشده به حساب نسیه طرف حساب انتخاب‌شده اضافه می‌شود.</p>
    <div style="padding:12px;background:var(--surface-2);border-radius:10px;margin-bottom:14px">
      <label style="display:flex;align-items:center;gap:8px;cursor:pointer">
        <input type="checkbox" id="sp-use-inst" onchange="document.getElementById('sp-inst-fields').style.display=this.checked?'grid':'none'" />
        <strong>تقسیط خودکار مانده بدهی</strong>
      </label>
      <div class="form-row" id="sp-inst-fields" style="display:none;margin-top:10px">
        <div class="field"><label>تعداد قسط</label><input class="input" type="number" id="sp-inst-cnt" value="3" min="1" /></div>
        <div class="field"><label>فاصله (روز)</label><input class="input" type="number" id="sp-inst-days" value="30" min="7" /></div>
        <div class="field"><label>درصد سود (%)</label><input class="input" type="number" id="sp-inst-pct" value="0" min="0" /></div>
      </div>
    </div>
    <button class="btn btn-primary btn-lg" style="width:100%" onclick="submitSplitPayment()">ثبت نهایی و چاپ</button>
  `);
}
async function submitSplitPayment() {
  const cash = fromDisplay(document.getElementById("sp-cash").value);
  const pos = fromDisplay(document.getElementById("sp-pos").value);
  const c2c = fromDisplay(document.getElementById("sp-c2c").value);
  const accCash = STATE.accounts.find((a) => a.type === "cash")?.id || 1;
  const accPos = STATE.accounts.find((a) => a.type === "pos")?.id || 2;
  const accBank = STATE.accounts.find((a) => a.type === "bank")?.id || 3;
  const payments = [];
  if (cash > 0) payments.push({ account_id: accCash, method: "cash", amount: cash });
  if (pos > 0) payments.push({ account_id: accPos, method: "pos", amount: pos });
  if (c2c > 0) payments.push({ account_id: accBank, method: "card_to_card", amount: c2c });
  let inst = null;
  if (document.getElementById("sp-use-inst").checked) {
    inst = { count: Number(document.getElementById("sp-inst-cnt").value || 3), interval_days: Number(document.getElementById("sp-inst-days").value || 30), interest_percent: Number(document.getElementById("sp-inst-pct").value || 0) };
  }
  closeModal();
  await finalizeCartInvoice("finalized", payments, inst);
}
async function holdCurrentCart() {
  if (!STATE.cart.length) return toast("سبد فروش خالی است.", "warning");
  await finalizeCartInvoice("draft_hold", []);
  toast("فاکتور در لیست معلق ذخیره شد.", "success");
}
async function saveAsProforma() {
  if (!STATE.cart.length) return toast("سبد فروش خالی است.", "warning");
  const res = await finalizeCartInvoice("proforma", []);
  if (res?.invoice_id) {
    toast(`پیش‌فاکتور ${res.invoice_no} ثبت شد (بدون کسر از انبار).`, "success");
    printInvoiceA4(res.invoice_id);
  }
}
async function saveOpenTableOrder() {
  if (!STATE.cart.length) return toast("سبد خالی است.", "warning");
  if (!STATE.activeTableId) { toast("ابتدا از بخش سالن و میزها یک میز انتخاب کنید.", "warning"); switchView("tables"); return; }
  const res = await finalizeCartInvoice("open_table", []);
  if (res?.invoice_id) await printKitchenTickets(res.invoice_id);
}

async function finalizeCartInvoice(status, payments, installment_plan = null) {
  const totals = calcCartTotals();
  const res = await api("/api/invoices", {
    method: "POST",
    body: {
      type: "sale", status,
      existing_invoice_id: STATE.activeInvoiceId,
      party_id: Number(document.getElementById("pos-party").value) || null,
      table_id: STATE.activeTableId,
      order_channel: document.getElementById("pos-channel")?.value || "in_store",
      price_tier: STATE.priceTier,
      vehicle_type: document.getElementById("pos-vehicle")?.value || "",
      driver_name: document.getElementById("pos-driver")?.value || "",
      vehicle_plate: document.getElementById("pos-plate")?.value || "",
      freight_cost: totals.freight,
      weighbridge_weight: parseFloat(document.getElementById("pos-weighbridge")?.value || 0),
      project_or_contract: document.getElementById("pos-project")?.value || "",
      discount_amount: totals.discount,
      tax_amount: totals.tax,
      service_or_packaging_fee: totals.extraFee,
      items: STATE.cart, payments, installment_plan,
    },
  });
  STATE.lastPrintedInvoiceId = res.invoice_id;
  clearCart();
  await Promise.all([loadProducts(), loadDashboard()]);
  if (status === "finalized") {
    toast(`فاکتور ${res.invoice_no} ثبت شد (${fmtMoney(res.total_amount)})`, "success");
    await printInvoiceAuto(res.invoice_id);
  }
  return res;
}

async function openHeldInvoicesModal() {
  const rows = await api("/api/invoices?status=draft_hold");
  if (!rows.length) return openModal("فاکتورهای معلق", "<p style='color:var(--text-muted)'>فاکتور معلقی وجود ندارد.</p>");
  openModal("فاکتورهای معلق", rows.map((r) => `
    <div style="display:flex;justify-content:space-between;align-items:center;padding:10px 0;border-bottom:1px solid var(--border)">
      <div><strong dir="ltr">${esc(r.invoice_no)}</strong> • ${esc(r.party_name || "گذری")} • <span class="num">${fmtMoney(r.total_amount)}</span></div>
      <button class="btn btn-primary btn-sm" onclick="resumeInvoiceToPos(${r.id})">بازگردانی به صندوق</button>
    </div>`).join(""));
}
async function resumeInvoiceToPos(invId) {
  const inv = await api(`/api/invoices/${invId}`);
  STATE.activeInvoiceId = inv.id; STATE.activeTableId = inv.table_id;
  if (inv.party_id) document.getElementById("pos-party").value = String(inv.party_id);
  STATE.cart = inv.items.map((it) => ({
    product_id: it.product_id, product_name: it.product_name, variant_id: it.variant_id, variant_name: it.variant_name,
    unit_id: it.unit_id, unit_name: it.unit_name, conversion_factor: it.conversion_factor,
    qty: it.qty, unit_price: it.unit_price, cost_hint: it.cost_price_snapshot, discount_amount: it.discount_amount,
    serial_number: it.serial_number, item_note: it.item_note, kitchen_printer_group: it.kitchen_printer_group, kitchen_printed: it.kitchen_printed,
  }));
  closeModal(); switchView("pos"); renderCart();
  toast(`سند ${inv.invoice_no} به صندوق منتقل شد؛ آماده تسویه نهایی است.`, "info");
}

// ---------------- Print Engine & Messaging Text Copy ----------------
async function printInvoiceAuto(invId) {
  if (STATE.settings.default_print_format === "a4") return printInvoiceA4(invId);
  return printInvoiceReceipt(invId);
}

async function copyInvoiceText(invId) {
  const inv = await api(`/api/invoices/${invId}`);
  const header = inv.status === "proforma" ? "پیش‌فاکتور فروش" : "فاکتور فروش";
  const lines = inv.items.map((it, i) => `${i + 1}. ${it.product_name} (${it.qty} ${it.unit_name}) — ${fmtMoney(it.line_total)}`).join("\n");
  const msg = `${header} | ${inv.store.name}\nشماره: ${inv.invoice_no} | تاریخ: ${inv.shamsi_date_str}\nمشتری: ${inv.party_name || "نقدی"}\n------------------\n${lines}\n------------------\nمبلغ قابل پرداخت: ${fmtMoney(inv.total_amount)}\n${inv.store.phone ? `تلفن: ${inv.store.phone}` : ""}`;
  navigator.clipboard?.writeText(msg);
  toast("متن تمیز فاکتور کپی شد؛ آماده ارسال در پیام‌رسان‌هاست.", "success");
}

async function printInvoiceReceipt(invId) {
  const inv = await api(`/api/invoices/${invId}`);
  const widthMm = STATE.hardware?.receipt_printer?.paper_width_mm || 80;
  const rowsHtml = inv.items.map((it) => `<tr>
    <td style="padding:3px 0">${esc(it.product_name)} ${it.variant_name ? `(${esc(it.variant_name)})` : ""}${it.serial_number ? `<br><small>SN: ${esc(it.serial_number)}</small>` : ""}</td>
    <td style="text-align:center">${it.qty}</td>
    <td style="text-align:left">${fmtMoney(it.line_total, false)}</td>
  </tr>`).join("");
  document.getElementById("print-zone").innerHTML = `
    <div style="width:${widthMm - 6}mm;margin:0 auto;font-family:Vazirmatn,tahoma,sans-serif;font-size:12px;color:#000">
      <div style="text-align:center;border-bottom:1px dashed #000;padding-bottom:6px;margin-bottom:6px">
        <div style="font-size:16px;font-weight:bold">${esc(inv.store.name)}</div>
        ${inv.store.phone ? `<div>تلفن: ${esc(inv.store.phone)}</div>` : ""}
        ${inv.store.address ? `<div>${esc(inv.store.address)}</div>` : ""}
      </div>
      <div style="display:flex;justify-content:space-between;font-size:11px;margin-bottom:4px"><span>شماره: ${esc(inv.invoice_no)}</span><span>تاریخ: ${inv.shamsi_date_str}</span></div>
      <div style="font-size:11px;margin-bottom:6px">مشتری: ${esc(inv.party_name || "گذری")} ${inv.table_number ? `| ${esc(inv.table_number)}` : ""} ${inv.project_or_contract ? `| ${esc(inv.project_or_contract)}` : ""}</div>
      <table style="width:100%;border-collapse:collapse;border-top:1px dashed #000;border-bottom:1px dashed #000">
        <thead><tr><th style="text-align:right">شرح</th><th>تعداد</th><th style="text-align:left">مبلغ (${curLabel()})</th></tr></thead>
        <tbody>${rowsHtml}</tbody>
      </table>
      <div style="margin-top:6px;font-size:12px">
        ${inv.freight_cost ? `<div style="display:flex;justify-content:space-between"><span>کرایه حمل (${esc(inv.vehicle_type)}):</span><span>${fmtMoney(inv.freight_cost)}</span></div>` : ""}
        ${inv.discount_amount ? `<div style="display:flex;justify-content:space-between"><span>تخفیف:</span><span>${fmtMoney(inv.discount_amount)}</span></div>` : ""}
        ${inv.tax_amount ? `<div style="display:flex;justify-content:space-between"><span>مالیات:</span><span>${fmtMoney(inv.tax_amount)}</span></div>` : ""}
        ${inv.service_or_packaging_fee ? `<div style="display:flex;justify-content:space-between"><span>سرویس/بسته‌بندی:</span><span>${fmtMoney(inv.service_or_packaging_fee)}</span></div>` : ""}
        <div style="display:flex;justify-content:space-between;font-weight:bold;font-size:14px;margin-top:4px;border-top:1px solid #000;padding-top:4px">
          <span>قابل پرداخت:</span><span>${fmtMoney(inv.total_amount)}</span>
        </div>
      </div>
      <div style="text-align:center;margin-top:10px;border-top:1px dashed #000;padding-top:6px;font-size:11px">${esc(inv.store.footer)}</div>
    </div>`;
  window.print();
}

async function printInvoiceA4(invId) {
  const inv = await api(`/api/invoices/${invId}`);
  const docTitle = inv.status === "proforma" ? "پیش‌فاکتور فروش (استعلام قیمت)" : "فاکتور فروش / حواله تحویل";
  const rowsHtml = inv.items.map((it, idx) => `<tr>
    <td style="border:1px solid #333;padding:6px;text-align:center">${idx + 1}</td>
    <td style="border:1px solid #333;padding:6px"><strong>${esc(it.product_name)}</strong> ${it.variant_name ? `(${esc(it.variant_name)})` : ""} ${it.serial_number ? `<br><small dir="ltr">SN: ${esc(it.serial_number)}</small>` : ""} ${it.item_note ? `<br><small>${esc(it.item_note)}</small>` : ""}</td>
    <td style="border:1px solid #333;padding:6px;text-align:center">${it.qty} ${esc(it.unit_name)}</td>
    <td style="border:1px solid #333;padding:6px;text-align:left">${fmtMoney(it.unit_price, false)}</td>
    <td style="border:1px solid #333;padding:6px;text-align:left">${fmtMoney(it.discount_amount, false)}</td>
    <td style="border:1px solid #333;padding:6px;text-align:left;font-weight:bold">${fmtMoney(it.line_total, false)}</td>
  </tr>`).join("");
  const hasLog = inv.vehicle_type || inv.driver_name || inv.weighbridge_weight || inv.project_or_contract;
  document.getElementById("print-zone").innerHTML = `
    <div style="width:190mm;margin:0 auto;font-family:Vazirmatn,tahoma,sans-serif;font-size:12.5px;color:#000">
      <div style="display:flex;justify-content:space-between;align-items:center;border:2px solid #000;border-radius:8px;padding:12px;margin-bottom:12px">
        <div>
          <div style="font-size:19px;font-weight:900">${esc(inv.store.name)}</div>
          <div>تلفن: ${esc(inv.store.phone || "-")} | آدرس: ${esc(inv.store.address || "-")}</div>
          ${inv.store.national_id ? `<div>شناسه ملی / کد اقتصادی: ${esc(inv.store.national_id)}</div>` : ""}
        </div>
        <div style="text-align:left;line-height:1.9">
          <div style="font-size:14.5px;font-weight:bold">${docTitle}</div>
          <div>شماره سند: <strong dir="ltr">${esc(inv.invoice_no)}</strong></div>
          <div>تاریخ: <strong>${inv.shamsi_date_str}</strong></div>
        </div>
      </div>
      <div style="border:1px solid #333;border-radius:6px;padding:8px 12px;margin-bottom:10px;display:grid;grid-template-columns:1fr 1fr;gap:6px">
        <div>خریدار / شرکت: <strong>${esc(inv.party_name || "مشتری نقدی")}</strong></div>
        <div>تلفن: <span dir="ltr">${esc(inv.party_phone || "-")}</span></div>
        <div style="grid-column:1/-1">نشانی تحویل: ${esc(inv.party_address || "-")}</div>
        ${hasLog ? `<div style="grid-column:1/-1;border-top:1px dashed #666;padding-top:6px;margin-top:4px">
          ${inv.vehicle_type ? `ماشین حمل: <strong>${esc(inv.vehicle_type)}</strong> | ` : ""}
          ${inv.driver_name ? `راننده: ${esc(inv.driver_name)} | ` : ""}
          ${inv.vehicle_plate ? `پلاک: ${esc(inv.vehicle_plate)} | ` : ""}
          ${inv.weighbridge_weight ? `وزن باسکول: <strong>${inv.weighbridge_weight}</strong> | ` : ""}
          ${inv.project_or_contract ? `پروژه/قرارداد: <strong>${esc(inv.project_or_contract)}</strong>` : ""}
        </div>` : ""}
      </div>
      <table style="width:100%;border-collapse:collapse;margin-bottom:12px">
        <thead><tr style="background:#f1f5f9"><th style="border:1px solid #333;padding:7px">ردیف</th><th style="border:1px solid #333;padding:7px">شرح</th><th style="border:1px solid #333;padding:7px">مقدار</th><th style="border:1px solid #333;padding:7px">فی (${curLabel()})</th><th style="border:1px solid #333;padding:7px">تخفیف</th><th style="border:1px solid #333;padding:7px">جمع (${curLabel()})</th></tr></thead>
        <tbody>${rowsHtml}</tbody>
      </table>
      <div style="display:flex;justify-content:flex-end;margin-bottom:18px">
        <div style="width:310px;border:1px solid #333;border-radius:6px;padding:10px;line-height:1.9">
          <div style="display:flex;justify-content:space-between"><span>جمع اقلام:</span><span>${fmtMoney(inv.subtotal)}</span></div>
          ${inv.freight_cost ? `<div style="display:flex;justify-content:space-between"><span>کرایه حمل:</span><span>${fmtMoney(inv.freight_cost)}</span></div>` : ""}
          ${inv.discount_amount ? `<div style="display:flex;justify-content:space-between"><span>تخفیف کل:</span><span>${fmtMoney(inv.discount_amount)}</span></div>` : ""}
          ${inv.tax_amount ? `<div style="display:flex;justify-content:space-between"><span>مالیات:</span><span>${fmtMoney(inv.tax_amount)}</span></div>` : ""}
          <div style="display:flex;justify-content:space-between;font-weight:900;font-size:14.5px;border-top:2px solid #000;padding-top:4px;margin-top:4px"><span>مبلغ قابل پرداخت:</span><span>${fmtMoney(inv.total_amount)}</span></div>
        </div>
      </div>
      <div style="display:flex;justify-content:space-between;padding:18px 24px 6px;border-top:1px dashed #333">
        <div>مهر و امضای فروشنده</div><div>امضای راننده / تحویل‌دهنده</div><div>مهر و امضای خریدار</div>
      </div>
      <div style="text-align:center;margin-top:10px;font-size:11px">${esc(inv.store.footer)}</div>
    </div>`;
  window.print();
}

async function printKitchenTickets(invId) {
  const inv = await api(`/api/invoices/${invId}`);
  const unprinted = inv.items.filter((i) => !i.kitchen_printed);
  if (!unprinted.length) return toast("همه اقلام قبلاً چاپ شده‌اند.", "info");
  const groups = {};
  unprinted.forEach((it) => { const g = it.kitchen_printer_group || "kitchen"; if (g !== "none") (groups[g] = groups[g] || []).push(it); });
  const titles = { kitchen: "فیش آشپزخانه", bar: "فیش بار و نوشیدنی", grill: "فیش گریل" };
  let html = "";
  Object.entries(groups).forEach(([grp, items]) => {
    html += `<div style="width:74mm;margin:0 auto 14px;border:2px solid #000;padding:8px;page-break-after:always;font-family:Vazirmatn,tahoma">
      <div style="text-align:center;font-weight:bold;font-size:15px">${titles[grp] || grp}</div>
      <div style="text-align:center;margin:4px 0">میز: <strong>${esc(inv.table_number || inv.order_channel)}</strong> | ${esc(inv.invoice_no)}</div><hr/>
      ${items.map((i) => `<div style="font-size:14px;padding:4px 0"><strong>${i.qty} × ${esc(i.product_name)}</strong>${i.item_note ? `<div style="font-size:12px">← ${esc(i.item_note)}</div>` : ""}</div>`).join("")}
    </div>`;
  });
  if (html) { document.getElementById("print-zone").innerHTML = html; window.print(); await api(`/api/invoices/${invId}/mark-kitchen-printed`, { method: "POST" }); }
}

// ---------------- Products, Profit Margin Calc & Stocktaking ----------------
function setProductStockFilter(val, btn) {
  STATE.productStockFilter = val;
  document.querySelectorAll("#prod-stock-filters .seg-btn").forEach((b) => b.classList.remove("active"));
  if (btn) btn.classList.add("active");
  loadProducts();
}

async function loadProducts() {
  const q = document.getElementById("prod-search")?.value || "";
  STATE.products = await api(`/api/products?q=${encodeURIComponent(q)}&stock_filter=${STATE.productStockFilter}`);
  const canBuy = STATE.user?.permissions?.can_see_buy_price ?? STATE.user?.role === "admin";
  const tbody = document.getElementById("products-tbody");
  if (!STATE.products.length) {
    tbody.innerHTML = `<tr><td colspan="9"><div class="empty-state">
      <div class="empty-icon">${ICONS.box}</div>
      <h4>فهرست کالاها خالی است</h4>
      <p>اولین کالا یا خدمت واقعی خود را ثبت کنید یا فایل اکسل کالاها را بارگذاری نمایید.</p>
      <button class="btn btn-primary btn-sm" onclick="openProductModal()">+ تعریف اولین کالا</button>
    </div></td></tr>`;
    if (document.getElementById("view-pos").classList.contains("active")) renderPosCatalog();
    return;
  }
  tbody.innerHTML = STATE.products.map((p) => {
    const badges = [];
    if (p.variants?.length) badges.push(`<span class="badge badge-primary">${p.variants.length} متغیر</span>`);
    if (p.units?.length) badges.push(`<span class="badge badge-success">${p.units.length} واحد</span>`);
    if (p.batches?.length) badges.push(`<span class="badge badge-warning">${p.batches.length} انقضا</span>`);
    if (p.recipe?.length) badges.push(`<span class="badge badge-danger">BOM (${p.recipe.length})</span>`);
    return `<tr>
      <td><strong>${esc(p.name)}</strong>${p.compatibility_spec ? `<div style="font-size:11.5px;color:var(--text-muted)">${esc(p.compatibility_spec)}</div>` : ""}</td>
      <td>${esc(p.category_name || "-")}</td>
      <td dir="ltr">${esc(p.barcode || "-")}${p.part_number ? `<br><small style="color:var(--primary)">${esc(p.part_number)}</small>` : ""}</td>
      <td>${esc(p.base_unit)}</td>
      ${canBuy ? `<td class="num">${fmtMoney(p.last_buy_price)}</td>` : ""}
      <td class="num"><strong>${fmtMoney(p.sell_price)}</strong>${p.wholesale_price && p.wholesale_price !== p.sell_price ? `<div style="font-size:11px;color:var(--success)">عمده: ${fmtMoney(p.wholesale_price)}</div>` : ""}</td>
      <td><span class="badge ${p.stock_qty <= p.min_stock_alert ? "badge-danger" : "badge-success"} num">${p.stock_qty}</span></td>
      <td>${badges.join(" ") || "-"}</td>
      <td style="white-space:nowrap">
        <button class="btn btn-sm" onclick="openProductModal(${p.id})">ویرایش</button>
        <button class="btn btn-sm" onclick="openProductExtrasModal(${p.id})">تنظیمات</button>
        <button class="btn btn-sm" onclick="openLabelPrintModal(${p.id})">لیبل</button>
      </td>
    </tr>`;
  }).join("");
  if (document.getElementById("view-pos").classList.contains("active")) renderPosCatalog();
}

function updateMarginFromPercent() {
  const buy = parseFloat(document.getElementById("pm-buy").value || 0);
  const pct = parseFloat(document.getElementById("pm-margin-pct").value || 0);
  if (buy > 0) document.getElementById("pm-sell").value = Math.round(buy * (1 + pct / 100));
}
function updatePercentFromSell() {
  const buy = parseFloat(document.getElementById("pm-buy").value || 0);
  const sell = parseFloat(document.getElementById("pm-sell").value || 0);
  if (buy > 0 && sell >= 0) document.getElementById("pm-margin-pct").value = (((sell - buy) / buy) * 100).toFixed(1);
}

function openProductModal(pid = null) {
  const p = pid ? STATE.products.find((x) => x.id === pid) : null;
  const catOpts = `<option value="">بدون دسته‌بندی</option>` + STATE.categories.map((c) => `<option value="${c.id}" ${p?.category_id === c.id ? "selected" : ""}>${esc(c.name)}</option>`).join("");
  const buyD = toDisplay(p?.last_buy_price || 0), sellD = toDisplay(p?.sell_price || 0);
  const initMargin = buyD > 0 ? (((sellD - buyD) / buyD) * 100).toFixed(1) : "";
  openModal(p ? `ویرایش: ${p.name}` : "تعریف کالا یا خدمت جدید", `
    <div class="form-row">
      <div class="field"><label>نام کالا / محصول / خدمت *</label><input class="input" id="pm-name" value="${esc(p?.name || "")}" /></div>
      <div class="field"><label>بارکد (یا کد PLU ترازو)</label><input class="input" id="pm-bc" dir="ltr" value="${esc(p?.barcode || "")}" /></div>
      <div class="field"><label>دسته‌بندی</label><select class="select" id="pm-cat">${catOpts}</select></div>
    </div>
    <div class="form-row">
      <div class="field"><label>کد فنی / OEM / گرید</label><input class="input" id="pm-part" dir="ltr" value="${esc(p?.part_number || "")}" /></div>
      <div class="field"><label>مشخصات / سازگاری خودرو / ابعاد</label><input class="input" id="pm-spec" value="${esc(p?.compatibility_spec || "")}" /></div>
    </div>
    <div class="form-row">
      <div class="field"><label>نوع</label>
        <select class="select" id="pm-type">
          <option value="goods" ${p?.product_type === "goods" ? "selected" : ""}>کالای انباردار</option>
          <option value="recipe" ${p?.product_type === "recipe" ? "selected" : ""}>محصول تولیدی / غذای دارای BOM</option>
          <option value="ingredient" ${p?.product_type === "ingredient" ? "selected" : ""}>ماده اولیه</option>
          <option value="service" ${p?.product_type === "service" ? "selected" : ""}>اجرت و خدمات (بدون انبار)</option>
        </select>
      </div>
      <div class="field"><label>واحد شمارش</label><input class="input" id="pm-unit" value="${esc(p?.base_unit || "عدد")}" /></div>
      <div class="field"><label>گروه چاپ رستوران</label>
        <select class="select" id="pm-kgrp">
          <option value="kitchen" ${p?.kitchen_printer_group === "kitchen" ? "selected" : ""}>آشپزخانه</option>
          <option value="bar" ${p?.kitchen_printer_group === "bar" ? "selected" : ""}>بار و نوشیدنی</option>
          <option value="grill" ${p?.kitchen_printer_group === "grill" ? "selected" : ""}>گریل</option>
          <option value="none" ${p?.kitchen_printer_group === "none" ? "selected" : ""}>بدون چاپ</option>
        </select>
      </div>
    </div>
    <div class="form-row">
      <div class="field"><label>قیمت خرید (${curLabel()})</label><input class="input num" type="number" id="pm-buy" value="${buyD}" oninput="updatePercentFromSell()" /></div>
      <div class="field"><label>درصد سود دلخواه (%)</label><input class="input num" type="number" step="0.5" id="pm-margin-pct" value="${initMargin}" placeholder="مثلاً 25" oninput="updateMarginFromPercent()" /></div>
      <div class="field"><label>قیمت فروش تکی (${curLabel()})</label><input class="input num" type="number" id="pm-sell" value="${sellD}" oninput="updatePercentFromSell()" /></div>
    </div>
    <div class="form-row">
      <div class="field"><label>قیمت عمده / همکاری (${curLabel()})</label><input class="input num" type="number" id="pm-ws" value="${toDisplay(p?.wholesale_price || p?.sell_price || 0)}" /></div>
      <div class="field"><label>قیمت شرکتی / VIP (${curLabel()})</label><input class="input num" type="number" id="pm-vip" value="${toDisplay(p?.vip_price || p?.wholesale_price || p?.sell_price || 0)}" /></div>
      <div class="field"><label>موجودی فعلی</label><input class="input num" type="number" step="any" id="pm-stock" value="${p?.stock_qty ?? 0}" /></div>
      <div class="field"><label>نقطه هشدار اتمام</label><input class="input num" type="number" step="any" id="pm-min" value="${p?.min_stock_alert ?? 5}" /></div>
    </div>
    <div class="form-row">
      <div class="field"><label>حداقل سفارش</label><input class="input num" type="number" step="any" id="pm-minord" value="${p?.min_order_qty ?? 0}" /></div>
      <div class="field"><label>حداکثر سفارش</label><input class="input num" type="number" step="any" id="pm-maxord" value="${p?.max_order_qty ?? 0}" /></div>
      <div class="field"><label>گارانتی (ماه)</label><input class="input num" type="number" id="pm-war" value="${p?.warranty_months || 0}" /></div>
      ${!p ? `<div class="field"><label>تاریخ انقضا (شمسی)</label><input class="input" id="pm-exp" dir="ltr" placeholder="1406/05/01" /></div>` : ""}
    </div>
    <label style="display:flex;align-items:center;gap:8px;margin-bottom:14px;cursor:pointer">
      <input type="checkbox" id="pm-quick" ${p?.is_quick_item ? "checked" : ""} />
      <span>نمایش در اولویت بالای صندوق فروش</span>
    </label>
    <button class="btn btn-primary" onclick="saveProduct(${pid || "null"})">ذخیره کالا</button>
  `, true);
}
async function saveProduct(pid) {
  const payload = {
    name: document.getElementById("pm-name").value.trim(),
    barcode: document.getElementById("pm-bc").value.trim(),
    category_id: document.getElementById("pm-cat").value || null,
    part_number: document.getElementById("pm-part").value.trim(),
    compatibility_spec: document.getElementById("pm-spec").value.trim(),
    product_type: document.getElementById("pm-type").value,
    base_unit: document.getElementById("pm-unit").value.trim(),
    kitchen_printer_group: document.getElementById("pm-kgrp").value,
    buy_price: fromDisplay(document.getElementById("pm-buy").value),
    sell_price: fromDisplay(document.getElementById("pm-sell").value),
    wholesale_price: fromDisplay(document.getElementById("pm-ws").value),
    vip_price: fromDisplay(document.getElementById("pm-vip").value),
    stock_qty: parseFloat(document.getElementById("pm-stock").value || 0),
    min_stock_alert: parseFloat(document.getElementById("pm-min").value || 5),
    min_order_qty: parseFloat(document.getElementById("pm-minord").value || 0),
    max_order_qty: parseFloat(document.getElementById("pm-maxord").value || 0),
    warranty_months: parseInt(document.getElementById("pm-war").value || 0, 10),
    is_quick_item: document.getElementById("pm-quick").checked,
    expiry_date: document.getElementById("pm-exp")?.value || "",
  };
  if (pid) await api(`/api/products/${pid}`, { method: "PUT", body: payload });
  else await api("/api/products", { method: "POST", body: payload });
  closeModal(); toast("کالا ذخیره شد.", "success"); loadProducts();
}

function openStocktakeModal() {
  const items = STATE.products.filter((p) => p.product_type !== "service");
  if (!items.length) return toast("کالایی برای انبارگردانی ثبت نشده است.", "warning");
  openModal("انبارگردانی و تطبیق موجودی فیزیکی", `
    <p style="font-size:12.5px;color:var(--text-muted);margin-top:0">موجودی واقعی شمارش‌شده را وارد کنید؛ اختلاف‌ها به‌صورت خودکار محاسبه و در گزارش تغییرات ثبت می‌شوند.</p>
    <div class="field"><label>شرح انبارگردانی</label><input class="input" id="st-note" value="انبارگردانی دوره‌ای ${STATE.todayShamsi}" /></div>
    <div class="table-wrap" style="max-height:360px;overflow-y:auto;margin-bottom:14px">
      <table class="data-table">
        <thead><tr><th>کالا</th><th>موجودی سیستم</th><th>شمارش واقعی</th><th>اختلاف</th></tr></thead>
        <tbody>${items.map((p) => `<tr>
          <td><strong>${esc(p.name)}</strong></td>
          <td class="num">${p.stock_qty} ${esc(p.base_unit)}</td>
          <td><input class="input num st-qty-inp" data-pid="${p.id}" data-old="${p.stock_qty}" type="number" step="any" value="${p.stock_qty}" style="width:95px" oninput="updateStocktakeDiff(this)" /></td>
          <td class="st-diff-cell num">0</td>
        </tr>`).join("")}</tbody>
      </table>
    </div>
    <button class="btn btn-primary" onclick="submitStocktake()">ثبت نهایی و تعدیل انبار</button>
  `, true);
}
function updateStocktakeDiff(inp) {
  const diff = Math.round((parseFloat(inp.value || 0) - parseFloat(inp.dataset.old || 0)) * 1000) / 1000;
  const cell = inp.closest("tr").querySelector(".st-diff-cell");
  cell.innerHTML = diff === 0 ? "0" : `<span class="badge ${diff > 0 ? "badge-success" : "badge-danger"}">${diff > 0 ? "+" : ""}${diff}</span>`;
}
async function submitStocktake() {
  const items = [];
  document.querySelectorAll(".st-qty-inp").forEach((inp) => items.push({ product_id: Number(inp.dataset.pid), counted_qty: parseFloat(inp.value || 0) }));
  const res = await api("/api/inventory/stocktake", { method: "POST", body: { note: document.getElementById("st-note").value, items } });
  closeModal();
  toast(res.adjusted_count ? `موجودی ${res.adjusted_count} کالا با موفقیت تعدیل شد.` : "هیچ اختلافی برای تعدیل وجود نداشت.", "success");
  loadProducts();
}

function openProductExtrasModal(pid) {
  const p = STATE.products.find((x) => x.id === pid);
  if (!p) return;
  const ingOpts = STATE.products.filter((x) => x.id !== pid).map((x) => `<option value="${x.id}">${esc(x.name)} (${esc(x.base_unit)})</option>`).join("");
  openModal(`ویژگی‌های پیشرفته: ${p.name}`, `
    <div class="card" style="background:var(--surface-2);box-shadow:none">
      <h4 style="margin-top:0">۱. متغیرها (رنگ، سایز، حافظه، مدل)</h4>
      <div>${(p.variants || []).map((v) => `<span class="badge badge-primary" style="margin:2px">${esc(v.variant_name)} (${v.stock_qty})</span>`).join("") || "<span style='color:var(--text-muted)'>تعریف نشده</span>"}</div>
      <div class="form-row" style="margin-top:8px">
        <input class="input" id="ex-vname" placeholder="مثلاً مشکی - XL" />
        <input class="input" id="ex-vbc" placeholder="بارکد متغیر" dir="ltr" />
        <input class="input" type="number" id="ex-vqty" value="5" />
        <button class="btn btn-primary btn-sm" onclick="addProductVariant(${pid})">+ افزودن</button>
      </div>
    </div>
    <div class="card" style="background:var(--surface-2);box-shadow:none">
      <h4 style="margin-top:0">۲. چندواحدی (کارتن، تن، بشکه، باکس)</h4>
      <div>${(p.units || []).map((u) => `<span class="badge badge-success" style="margin:2px">${esc(u.unit_name)} ×${u.conversion_factor} = ${fmtMoney(u.sell_price)}</span>`).join("") || "<span style='color:var(--text-muted)'>تعریف نشده</span>"}</div>
      <div class="form-row" style="margin-top:8px">
        <input class="input" id="ex-uname" placeholder="مثلاً تن (۲۰ کیسه)" />
        <input class="input" type="number" id="ex-ufact" value="20" />
        <input class="input" type="number" id="ex-uprice" placeholder="قیمت (${curLabel()})" />
        <input class="input" id="ex-ubc" placeholder="بارکد واحد" dir="ltr" />
        <button class="btn btn-primary btn-sm" onclick="addProductUnit(${pid})">+ افزودن</button>
      </div>
    </div>
    <div class="card" style="background:var(--surface-2);box-shadow:none">
      <h4 style="margin-top:0">۳. تاریخ انقضا و سری ساخت (FIFO)</h4>
      <div>${(p.batches || []).map((b) => `<span class="badge badge-warning" style="margin:2px">${esc(b.batch_or_serial)} • انقضا: ${b.expiry_date_shamsi || "-"} • مانده: ${b.qty_remaining}</span>`).join("") || "<span style='color:var(--text-muted)'>تعریف نشده</span>"}</div>
      <div class="form-row" style="margin-top:8px">
        <input class="input" id="ex-bcode" placeholder="کد بچ / سریال" />
        <input class="input" id="ex-bexp" placeholder="1406/05/20" dir="ltr" />
        <input class="input" type="number" step="any" id="ex-bqty" value="10" />
        <button class="btn btn-primary btn-sm" onclick="addProductBatch(${pid})">+ ثبت</button>
      </div>
    </div>
    <div class="card" style="background:var(--surface-2);box-shadow:none">
      <h4 style="margin-top:0">۴. فرمول تولید / رسپی (BOM)</h4>
      <div>${(p.recipe || []).map((r) => `<span class="badge badge-danger" style="margin:2px">${esc(r.ingredient_name)}: ${r.qty_required} ${esc(r.ingredient_unit)}</span>`).join("") || "<span style='color:var(--text-muted)'>تعریف نشده</span>"}</div>
      <div class="form-row" style="margin-top:8px">
        <select class="select" id="ex-ring">${ingOpts || "<option value=''>ابتدا ماده اولیه تعریف کنید</option>"}</select>
        <input class="input" type="number" step="any" id="ex-rqty" value="1" />
        <button class="btn btn-primary btn-sm" onclick="addRecipeItem(${pid})">+ افزودن ماده</button>
      </div>
    </div>
  `, true);
}
async function addProductVariant(pid) { await api(`/api/products/${pid}/variants`, { method: "POST", body: { variant_name: document.getElementById("ex-vname").value, barcode: document.getElementById("ex-vbc").value, stock_qty: Number(document.getElementById("ex-vqty").value) } }); await loadProducts(); openProductExtrasModal(pid); }
async function addProductUnit(pid) { await api(`/api/products/${pid}/units`, { method: "POST", body: { unit_name: document.getElementById("ex-uname").value, conversion_factor: Number(document.getElementById("ex-ufact").value), sell_price: fromDisplay(document.getElementById("ex-uprice").value), barcode: document.getElementById("ex-ubc").value } }); await loadProducts(); openProductExtrasModal(pid); }
async function addProductBatch(pid) { await api(`/api/products/${pid}/batches`, { method: "POST", body: { batch_or_serial: document.getElementById("ex-bcode").value, expiry_date: document.getElementById("ex-bexp").value, qty: Number(document.getElementById("ex-bqty").value), add_to_stock: true } }); await loadProducts(); openProductExtrasModal(pid); }
async function addRecipeItem(pid) {
  const ingId = Number(document.getElementById("ex-ring").value);
  if (!ingId) return toast("ابتدا ماده اولیه تعریف کنید.", "warning");
  const p = STATE.products.find((x) => x.id === pid);
  const existing = (p.recipe || []).map((r) => ({ ingredient_product_id: r.ingredient_product_id, qty_required: r.qty_required }));
  existing.push({ ingredient_product_id: ingId, qty_required: parseFloat(document.getElementById("ex-rqty").value) });
  await api(`/api/products/${pid}/recipe`, { method: "POST", body: { ingredients: existing } });
  toast("فرمول تولید ذخیره شد.", "success"); await loadProducts(); openProductExtrasModal(pid);
}

function openLabelPrintModal(pid) {
  const p = STATE.products.find((x) => x.id === pid); if (!p) return;
  const bc = p.barcode || `HP${String(p.id).padStart(6, "0")}`;
  const svg = renderCode128SVG(bc, 46);
  const wMm = STATE.hardware?.label_printer?.width_mm || 50, hMm = STATE.hardware?.label_printer?.height_mm || 30;
  openModal(`چاپ لیبل بارکد: ${p.name}`, `
    <div style="border:1px dashed var(--border-strong);padding:14px;border-radius:12px;background:#fff;color:#000;max-width:260px;margin:0 auto 14px;text-align:center">
      <div style="font-size:11px;font-weight:bold">${esc(STATE.settings.store_name || "")}</div>
      <div style="font-size:13px;font-weight:800;margin:2px 0">${esc(p.name)}</div>
      ${p.part_number ? `<div style="font-size:10px" dir="ltr">${esc(p.part_number)}</div>` : ""}
      ${svg}
      <div style="font-size:14px;font-weight:900;margin-top:2px">${fmtMoney(p.sell_price)}</div>
    </div>
    <div class="form-row">
      <div class="field"><label>تعداد چاپ</label><input class="input" type="number" id="lbl-copies" value="1" min="1" max="100" /></div>
      <div class="field"><label>ابعاد لیبل</label><input class="input" readonly value="${wMm} × ${hMm} mm" dir="ltr" /></div>
    </div>
    <div style="display:flex;gap:8px;flex-wrap:wrap">
      <button class="btn btn-primary" onclick="printSvgLabels(${p.id}, '${esc(bc)}')">چاپ لیبل فارسی (SVG)</button>
      <button class="btn" onclick="sendRawLabelCmd(${p.id}, '${esc(bc)}')">ارسال دستور خام TSPL/ZPL</button>
    </div>
  `);
}
function printSvgLabels(pid, bc) {
  const p = STATE.products.find((x) => x.id === pid);
  const copies = Math.max(1, parseInt(document.getElementById("lbl-copies").value || 1, 10));
  const wMm = STATE.hardware?.label_printer?.width_mm || 50, hMm = STATE.hardware?.label_printer?.height_mm || 30;
  const svg = renderCode128SVG(bc, 40);
  let html = "";
  for (let i = 0; i < copies; i++) {
    html += `<div style="width:${wMm}mm;height:${hMm}mm;padding:2mm;box-sizing:border-box;text-align:center;page-break-after:always;font-family:Vazirmatn,tahoma;overflow:hidden">
      <div style="font-size:9px;font-weight:bold">${esc(STATE.settings.store_name || "")}</div>
      <div style="font-size:11px;font-weight:bold;white-space:nowrap;overflow:hidden">${esc(p.name)}</div>
      <div style="margin:1px 0">${svg}</div>
      <div style="font-size:12px;font-weight:bold">${fmtMoney(p.sell_price)}</div>
    </div>`;
  }
  document.getElementById("print-zone").innerHTML = html; window.print();
}
async function sendRawLabelCmd(pid, bc) {
  const p = STATE.products.find((x) => x.id === pid);
  const res = await api("/api/hardware/print-label", { method: "POST", body: { product_name: p.name, barcode: bc, price_text: `${toDisplay(p.sell_price).toLocaleString("en-US")} T`, copies: parseInt(document.getElementById("lbl-copies").value || 1, 10) } });
  toast(res.message || "ارسال شد", "success");
}

function openCategoryModal() { openModal("دسته‌بندی جدید", `<div class="field"><label>نام دسته‌بندی</label><input class="input" id="nc-name" /></div><button class="btn btn-primary" onclick="submitCategory()">ثبت</button>`); }
async function submitCategory() { await api("/api/categories", { method: "POST", body: { name: document.getElementById("nc-name").value } }); STATE.categories = await api("/api/categories"); closeModal(); toast("دسته‌بندی اضافه شد.", "success"); }
function openBulkPriceModal() {
  const catOpts = `<option value="">همه کالاها</option>` + STATE.categories.map((c) => `<option value="${c.id}">${esc(c.name)}</option>`).join("");
  openModal("تغییر قیمت گروهی (%)", `
    <div class="field"><label>دسته‌بندی هدف</label><select class="select" id="bp-cat">${catOpts}</select></div>
    <div class="field"><label>درصد تغییر (مثبت برای افزایش، منفی برای تخفیف)</label><input class="input" type="number" id="bp-pct" value="10" /></div>
    <div class="field"><label>رُند کردن قیمت‌ها به:</label><select class="select" id="bp-round"><option value="5000">۵۰۰ تومان</option><option value="10000" selected>۱,۰۰۰ تومان</option><option value="50000">۵,۰۰۰ تومان</option></select></div>
    <button class="btn btn-primary" onclick="submitBulkPrice()">اعمال تغییرات</button>
  `);
}
async function submitBulkPrice() {
  const res = await api("/api/products/bulk-price", { method: "POST", body: { category_id: document.getElementById("bp-cat").value || null, percent: parseFloat(document.getElementById("bp-pct").value || 0), round_step_rial: parseInt(document.getElementById("bp-round").value, 10) } });
  closeModal(); toast(`قیمت ${res.updated_count} کالا به‌روز شد.`, "success"); loadProducts();
}
async function importProductsExcel(input) {
  if (!input.files?.length) return;
  const fd = new FormData(); fd.append("file", input.files[0]);
  const res = await api(`/api/products/import-excel?price_unit=${isToman() ? "toman" : "rial"}`, { method: "POST", body: fd });
  toast(`ورود اکسل: ${res.imported} جدید و ${res.updated} به‌روزرسانی`, "success"); input.value = ""; loadProducts();
}

// ---------------- Invoices & Proforma Conversion ----------------
async function loadInvoices() {
  const t = document.getElementById("inv-filter-type").value;
  const st = document.getElementById("inv-filter-status").value;
  const q = document.getElementById("inv-search")?.value || "";
  const rows = await api(`/api/invoices?inv_type=${t}&status=${st}&q=${encodeURIComponent(q)}`);
  const typeLbl = { sale: "فروش", purchase: "خرید", sale_return: "مرجوعی", waste: "ضایعات" };
  const stLbl = { finalized: "نهایی‌شده", proforma: "پیش‌فاکتور", draft_hold: "معلق", open_table: "میز باز", void: "ابطال‌شده" };
  const stBadge = { finalized: "badge-success", proforma: "badge-primary", draft_hold: "badge-warning", open_table: "badge-primary", void: "badge-danger" };
  const tbody = document.getElementById("invoices-tbody");
  if (!rows.length) {
    tbody.innerHTML = `<tr><td colspan="8"><div class="empty-state"><h4>سندی ثبت نشده است</h4><p>فاکتورهای فروش، خرید و پیش‌فاکتورها در این بخش نمایش داده می‌شوند.</p></div></td></tr>`;
    return;
  }
  tbody.innerHTML = rows.map((r) => `<tr>
    <td dir="ltr"><strong>${esc(r.invoice_no)}</strong></td>
    <td class="num">${r.shamsi_date_str}</td>
    <td>${typeLbl[r.type] || r.type}</td>
    <td>${esc(r.party_name || "گذری")}${r.vehicle_type || r.project_or_contract ? `<div style="font-size:11px;color:var(--text-muted)">${esc([r.vehicle_type, r.project_or_contract].filter(Boolean).join(" • "))}</div>` : ""}</td>
    <td class="num"><strong>${fmtMoney(r.total_amount)}</strong></td>
    <td class="num">${fmtMoney(r.paid_amount)}</td>
    <td><span class="badge ${stBadge[r.status] || "badge-muted"}">${stLbl[r.status] || r.status}</span></td>
    <td style="white-space:nowrap">
      ${r.status === "proforma" ? `<button class="btn btn-sm btn-primary" onclick="resumeInvoiceToPos(${r.id})">تبدیل به فروش</button>` : ""}
      <button class="btn btn-sm" onclick="printInvoiceReceipt(${r.id})">فیش</button>
      <button class="btn btn-sm" onclick="printInvoiceA4(${r.id})">A4</button>
      <button class="btn btn-ghost btn-sm" onclick="copyInvoiceText(${r.id})">کپی متن</button>
      ${r.status !== "void" ? `<button class="btn btn-ghost btn-sm" style="color:var(--danger)" onclick="voidInvoicePrompt(${r.id})">ابطال</button>` : ""}
    </td>
  </tr>`).join("");
}

function openPurchaseModal(invType) {
  const titles = { purchase: "ثبت فاکتور خرید", sale_return: "ثبت مرجوعی فروش", waste: "ثبت ضایعات انبار" };
  if (!STATE.products.length) return toast("ابتدا حداقل یک کالا در بخش کالاها تعریف کنید.", "warning");
  const pOpts = STATE.products.map((p) => `<option value="${p.id}">${esc(p.name)} (موجودی: ${p.stock_qty} ${esc(p.base_unit)})</option>`).join("");
  const partyOpts = `<option value="">بدون طرف حساب</option>` + STATE.parties.map((p) => `<option value="${p.id}">${esc(p.name)}</option>`).join("");
  openModal(titles[invType], `
    <div class="form-row">
      <div class="field"><label>کالا / ماده اولیه</label><select class="select" id="pu-prod">${pOpts}</select></div>
      <div class="field"><label>طرف حساب</label><select class="select" id="pu-party">${partyOpts}</select></div>
    </div>
    <div class="form-row">
      <div class="field"><label>مقدار / تعداد</label><input class="input" type="number" step="any" id="pu-qty" value="1" /></div>
      <div class="field"><label>قیمت واحد (${curLabel()})</label><input class="input" type="number" id="pu-price" value="0" /></div>
      ${invType === "purchase" ? `<div class="field"><label>قیمت فروش جدید (اختیاری)</label><input class="input" type="number" id="pu-newsell" /></div>` : ""}
    </div>
    ${invType === "purchase" ? `<div class="form-row">
      <div class="field"><label>مبلغ پرداخت‌شده (${curLabel()})</label><input class="input" type="number" id="pu-paid" value="0" /></div>
      <div class="field"><label>تاریخ انقضا (شمسی)</label><input class="input" id="pu-exp" dir="ltr" placeholder="1406/05/01" /></div>
    </div>` : ""}
    <div class="field"><label>توضیحات</label><input class="input" id="pu-note" /></div>
    <button class="btn btn-primary" onclick="submitSimpleDoc('${invType}')">ثبت سند</button>
  `, true);
}
async function submitSimpleDoc(invType) {
  const pid = Number(document.getElementById("pu-prod").value);
  const prod = STATE.products.find((x) => x.id === pid);
  const qty = parseFloat(document.getElementById("pu-qty").value || 1);
  const unitPrice = fromDisplay(document.getElementById("pu-price").value);
  const newSellRaw = document.getElementById("pu-newsell")?.value;
  const paid = invType === "purchase" ? fromDisplay(document.getElementById("pu-paid")?.value || 0) : Math.round(qty * unitPrice);
  const payments = paid > 0 ? [{ account_id: STATE.accounts[0]?.id || 1, method: "cash", amount: paid }] : [];
  await api("/api/invoices", {
    method: "POST",
    body: {
      type: invType, status: "finalized", party_id: Number(document.getElementById("pu-party").value) || null,
      notes: document.getElementById("pu-note").value, payments,
      items: [{ product_id: pid, product_name: prod?.name || "", qty, unit_price: unitPrice, new_sell_price: newSellRaw ? fromDisplay(newSellRaw) : null, expiry_date: document.getElementById("pu-exp")?.value || "" }],
    },
  });
  closeModal(); toast("سند با موفقیت ثبت شد.", "success"); await Promise.all([loadInvoices(), loadProducts(), loadDashboard()]);
}
async function voidInvoicePrompt(invId) {
  const reason = prompt("دلیل ابطال سند را وارد کنید:", "اصلاح فاکتور"); if (!reason) return;
  await api(`/api/invoices/${invId}/void`, { method: "POST", body: { reason } });
  toast("سند ابطال شد.", "success"); await Promise.all([loadInvoices(), loadProducts(), loadDashboard()]);
}

// ---------------- Production & Tables ----------------
async function loadProductionView() {
  const [orders] = await Promise.all([api("/api/production-orders"), loadProducts()]);
  const manuf = STATE.products.filter((p) => (p.recipe && p.recipe.length) || p.product_type === "recipe");
  const sel = document.getElementById("prd-product");
  sel.innerHTML = manuf.length
    ? manuf.map((p) => `<option value="${p.id}">${esc(p.name)} (موجودی: ${p.stock_qty} ${esc(p.base_unit)})</option>`).join("")
    : `<option value="">محصولی با فرمول BOM تعریف نشده است</option>`;
  previewProductionBom();
  document.getElementById("production-tbody").innerHTML = orders.map((o) => `<tr>
    <td dir="ltr"><strong>${esc(o.batch_no)}</strong></td><td class="num">${o.shamsi_date_str}</td>
    <td>${esc(o.finished_product_name)}</td><td class="num"><strong>${o.qty_produced}</strong></td><td class="num">${fmtMoney(o.total_unit_cost)}</td>
  </tr>`).join("") || `<tr><td colspan="5" style="text-align:center;color:var(--text-muted);padding:20px">بچ تولیدی ثبت نشده است.</td></tr>`;
}
function previewProductionBom() {
  const pid = Number(document.getElementById("prd-product")?.value);
  const qty = parseFloat(document.getElementById("prd-qty")?.value || 0);
  const overhead = fromDisplay(document.getElementById("prd-overhead")?.value || 0);
  const box = document.getElementById("prd-bom-preview");
  const p = STATE.products.find((x) => x.id === pid);
  if (!p || !p.recipe?.length) { box.innerHTML = `<span class="badge badge-muted">ابتدا در بخش کالاها، فرمول BOM محصول را تعریف کنید.</span>`; return; }
  let rawCost = 0;
  const rows = p.recipe.map((r) => {
    const need = Math.round(r.qty_required * qty * 1000) / 1000;
    const ok = (r.ingredient_stock || 0) >= need;
    rawCost += Math.round(need * (r.ingredient_cost || 0));
    return `<div style="display:flex;justify-content:space-between;padding:4px 0;border-bottom:1px solid var(--border);font-size:12.5px"><span>${esc(r.ingredient_name)}: ${need} ${esc(r.ingredient_unit)}</span><span class="badge ${ok ? "badge-success" : "badge-danger"}">انبار: ${r.ingredient_stock}</span></div>`;
  }).join("");
  const unitCost = qty > 0 ? Math.round((rawCost + overhead) / qty) : 0;
  box.innerHTML = `<div style="padding:10px;background:var(--surface-2);border-radius:10px">${rows}<div style="margin-top:8px;font-weight:800;color:var(--primary)">بهای تمام‌شده هر ${esc(p.base_unit)}: ${fmtMoney(unitCost)}</div></div>`;
}
async function submitProductionOrder() {
  const pid = Number(document.getElementById("prd-product").value), qty = parseFloat(document.getElementById("prd-qty").value || 0);
  if (!pid || qty <= 0) return toast("محصول و تعداد معتبر وارد کنید.", "warning");
  const res = await api("/api/production-orders", { method: "POST", body: { finished_product_id: pid, qty_produced: qty, overhead_cost: fromDisplay(document.getElementById("prd-overhead").value || 0), notes: document.getElementById("prd-notes").value } });
  toast(`تولید بچ ${res.order.batch_no} ثبت شد.`, "success"); loadProductionView();
}

async function loadTables() {
  STATE.tables = await api("/api/tables");
  const grid = document.getElementById("tables-grid");
  if (!STATE.tables.length) {
    grid.innerHTML = `<div class="empty-state" style="grid-column:1/-1"><h4>میزی تعریف نشده است</h4><p>میزهای سالن یا تراس خود را اضافه کنید.</p><button class="btn btn-primary btn-sm" onclick="openAddTableModal()">+ تعریف اولین میز</button></div>`;
    return;
  }
  grid.innerHTML = STATE.tables.map((t) => `
    <div class="table-tile ${t.status}">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px">
        <strong style="font-size:15px">${esc(t.table_number)}</strong>
        <span class="badge ${t.status === "occupied" ? "badge-danger" : "badge-success"}">${t.status === "occupied" ? "اشغال" : "آزاد"}</span>
      </div>
      <div style="font-size:12px;color:var(--text-muted);margin-bottom:10px">${esc(t.hall_name)} • ${t.capacity} نفر</div>
      ${t.status === "occupied" ? `<div class="num" style="font-weight:800;margin-bottom:10px">${fmtMoney(t.current_total)}</div>` : ""}
      <div style="display:flex;gap:6px">
        <button class="btn btn-primary btn-sm" style="flex:1" onclick="openTableInPos(${t.id}, ${t.current_invoice_id || "null"})">${t.status === "occupied" ? "ادامه / تسویه" : "سفارش جدید"}</button>
        ${t.status === "occupied" ? `<button class="btn btn-sm" onclick="openTransferTableModal(${t.id})">انتقال</button>` : ""}
      </div>
    </div>`).join("");
}
async function openTableInPos(tableId, invId) { STATE.activeTableId = tableId; if (invId) await resumeInvoiceToPos(invId); else { STATE.activeInvoiceId = null; STATE.cart = []; switchView("pos"); renderCart(); } }
function openAddTableModal() { openModal("تعریف میز جدید", `<div class="field"><label>سالن</label><input class="input" id="nt-hall" value="سالن اصلی" /></div><div class="field"><label>نام / شماره میز</label><input class="input" id="nt-num" placeholder="میز ۱" /></div><div class="field"><label>ظرفیت</label><input class="input" type="number" id="nt-cap" value="4" /></div><button class="btn btn-primary" onclick="submitNewTable()">ذخیره</button>`); }
async function submitNewTable() { await api("/api/tables", { method: "POST", body: { hall_name: document.getElementById("nt-hall").value, table_number: document.getElementById("nt-num").value, capacity: Number(document.getElementById("nt-cap").value) } }); closeModal(); loadTables(); }
function openTransferTableModal(srcId) {
  const opts = STATE.tables.filter((t) => t.id !== srcId).map((t) => `<option value="${t.id}">${esc(t.table_number)} (${t.status === "occupied" ? "ادغام" : "انتقال"})</option>`).join("");
  openModal("انتقال یا ادغام میز", `<div class="field"><label>میز مقصد:</label><select class="select" id="tr-dst">${opts}</select></div><button class="btn btn-primary" onclick="submitTransferTable(${srcId})">انجام</button>`);
}
async function submitTransferTable(srcId) { await api(`/api/tables/${srcId}/transfer`, { method: "POST", body: { target_table_id: Number(document.getElementById("tr-dst").value) } }); closeModal(); toast("انجام شد.", "success"); loadTables(); }

// ---------------- Parties ----------------
async function loadParties() {
  const q = document.getElementById("party-search")?.value || "";
  STATE.parties = await api(`/api/parties?q=${encodeURIComponent(q)}`);
  const posSel = document.getElementById("pos-party");
  if (posSel) posSel.innerHTML = STATE.parties.map((p) => `<option value="${p.id}">${esc(p.name)} ${p.phone ? `(${esc(p.phone)})` : ""}</option>`).join("");
  const roleMap = { customer: "مشتری", company: "شرکت / پروژه", supplier: "تامین‌کننده", both: "همکار", courier: "راننده / پیک" };
  document.getElementById("parties-tbody").innerHTML = STATE.parties.map((p) => {
    let balHtml = `<span class="badge badge-muted">تسویه</span>`;
    if (p.balance > 0) balHtml = `<span class="badge badge-danger num">بدهی به شما: ${fmtMoney(p.balance)}</span>`;
    else if (p.balance < 0) balHtml = `<span class="badge badge-success num">طلب از شما: ${fmtMoney(-p.balance)}</span>`;
    return `<tr>
      <td><strong>${esc(p.name)}</strong>${p.address ? `<div style="font-size:11.5px;color:var(--text-muted)">${esc(p.address)}</div>` : ""}</td>
      <td>${roleMap[p.type] || p.type}</td><td dir="ltr">${esc(p.phone || "-")}</td><td>${balHtml}</td><td class="num">${p.loyalty_points || 0}</td>
      <td style="white-space:nowrap">
        <button class="btn btn-sm btn-primary" onclick="openSettlePartyModal(${p.id})">تسویه</button>
        <button class="btn btn-sm" onclick="openPartyLedgerModal(${p.id})">کاردکس</button>
        ${p.balance > 0 ? `<button class="btn btn-ghost btn-sm" onclick="copyPoliteReminder(${p.id})">یادآوری</button>` : ""}
      </td>
    </tr>`;
  }).join("");
}
function openPartyModal() {
  openModal("تعریف شخص یا شرکت جدید", `
    <div class="form-row">
      <div class="field"><label>نام و نام خانوادگی / نام شرکت *</label><input class="input" id="np-name" /></div>
      <div class="field"><label>نقش</label><select class="select" id="np-type"><option value="customer">مشتری</option><option value="company">شرکت / پروژه</option><option value="supplier">تامین‌کننده</option><option value="both">همکار</option><option value="courier">راننده / پیک</option></select></div>
    </div>
    <div class="form-row">
      <div class="field"><label>شماره تماس</label><input class="input" id="np-phone" dir="ltr" /></div>
      <div class="field"><label>کد اشتراک / شناسه ملی</label><input class="input" id="np-sub" dir="ltr" /></div>
    </div>
    <div class="field"><label>آدرس</label><input class="input" id="np-addr" /></div>
    <button class="btn btn-primary" onclick="submitParty()">ذخیره</button>
  `);
}
async function submitParty() {
  await api("/api/parties", { method: "POST", body: { name: document.getElementById("np-name").value, type: document.getElementById("np-type").value, phone: document.getElementById("np-phone").value, subscription_code: document.getElementById("np-sub").value, address: document.getElementById("np-addr").value } });
  closeModal(); toast("ثبت شد.", "success"); loadParties();
}
function openSettlePartyModal(pid) {
  const p = STATE.parties.find((x) => x.id === pid);
  const accOpts = STATE.accounts.map((a) => `<option value="${a.id}">${esc(a.name)}</option>`).join("");
  openModal(`تسویه حساب: ${p.name}`, `
    <div class="form-row">
      <div class="field"><label>جهت</label><select class="select" id="st-dir"><option value="in" ${p.balance >= 0 ? "selected" : ""}>دریافت از مشتری/شرکت</option><option value="out" ${p.balance < 0 ? "selected" : ""}>پرداخت به تامین‌کننده</option></select></div>
      <div class="field"><label>مبلغ (${curLabel()})</label><input class="input" type="number" id="st-amt" value="${toDisplay(Math.abs(p.balance))}" /></div>
      <div class="field"><label>حساب</label><select class="select" id="st-acc">${accOpts}</select></div>
    </div>
    <div class="field"><label>توضیحات</label><input class="input" id="st-note" value="تسویه حساب" /></div>
    <button class="btn btn-primary" onclick="submitSettleParty(${pid})">ثبت تسویه</button>
  `);
}
async function submitSettleParty(pid) { await api(`/api/parties/${pid}/settle`, { method: "POST", body: { direction: document.getElementById("st-dir").value, amount: fromDisplay(document.getElementById("st-amt").value), account_id: Number(document.getElementById("st-acc").value), note: document.getElementById("st-note").value } }); closeModal(); toast("تسویه ثبت شد.", "success"); await Promise.all([loadParties(), loadDashboard()]); }
async function openPartyLedgerModal(pid) {
  const data = await api(`/api/parties/${pid}/ledger`);
  const rows = [...data.invoices.map((i) => `<tr><td class="num">${i.shamsi_date_str}</td><td>فاکتور ${esc(i.invoice_no)}</td><td class="num">${fmtMoney(i.total_amount)}</td><td class="num">پرداختی: ${fmtMoney(i.paid_amount)}</td></tr>`), ...data.transactions.map((t) => `<tr><td class="num">${t.shamsi_date_str}</td><td>${esc(t.category)}</td><td class="num">${fmtMoney(t.amount)}</td><td>${esc(t.note)}</td></tr>`)].join("");
  openModal(`کاردکس حساب: ${data.party.name}`, `<div class="table-wrap"><table class="data-table"><thead><tr><th>تاریخ</th><th>شرح</th><th>مبلغ</th><th>جزئیات</th></tr></thead><tbody>${rows || "<tr><td colspan='4' style='text-align:center'>گردشی ثبت نشده</td></tr>"}</tbody></table></div>`, true);
}
function copyPoliteReminder(pid) {
  const p = STATE.parties.find((x) => x.id === pid);
  navigator.clipboard?.writeText(`سلام ${p.name} گرامی، وقت بخیر\nجهت یادآوری محترمانه، مانده حساب شما نزد «${STATE.settings.store_name || "مجموعه"}» مبلغ ${fmtMoney(p.balance)} می‌باشد.\nبا سپاس از همراهی شما.`);
  toast("متن یادآوری کپی شد.", "success");
}

// ---------------- Cheques & Installments ----------------
async function loadChequesAndInstallments() {
  const [cheques, insts] = await Promise.all([api("/api/cheques"), api("/api/installments")]);
  document.getElementById("cheques-tbody").innerHTML = cheques.map((c) => `<tr>
    <td><span class="badge ${c.direction === "received" ? "badge-success" : "badge-warning"}">${c.direction === "received" ? "دریافتی" : "پرداختی"}</span></td>
    <td>${esc(c.party_name || "-")}</td><td>${esc(c.bank_name)} ${c.sayadi_id ? `<br><small dir="ltr">${esc(c.sayadi_id)}</small>` : ""}</td>
    <td class="num"><strong>${fmtMoney(c.amount)}</strong></td><td class="num">${c.due_date_str}</td>
    <td>${c.status === "pending" ? `<button class="btn btn-sm btn-success" onclick="updateCheque(${c.id},'passed')">پاس</button> <button class="btn btn-ghost btn-sm" style="color:var(--danger)" onclick="updateCheque(${c.id},'bounced')">برگشت</button>` : `<span class="badge badge-muted">${c.status}</span>`}</td>
  </tr>`).join("") || `<tr><td colspan="6" style="text-align:center;color:var(--text-muted);padding:20px">چکی ثبت نشده است.</td></tr>`;
  document.getElementById("installments-tbody").innerHTML = insts.map((i) => `<tr>
    <td><strong>${esc(i.party_name)}</strong><div style="font-size:11px;color:var(--text-muted)">${esc(i.note)}</div></td>
    <td class="num">${i.due_date_str}</td><td class="num">${fmtMoney(i.amount)}</td>
    <td><span class="badge ${i.status === "paid" ? "badge-success" : "badge-warning"}">${i.status === "paid" ? "تسویه" : "در انتظار"}</span></td>
    <td>${i.status !== "paid" ? `<button class="btn btn-sm btn-primary" onclick="payInstallment(${i.id}, ${i.amount - i.paid_amount})">دریافت</button>` : "تکمیل"}</td>
  </tr>`).join("") || `<tr><td colspan="5" style="text-align:center;color:var(--text-muted);padding:20px">قسطی ثبت نشده است.</td></tr>`;
}
function openChequeModal() {
  const partyOpts = `<option value="">انتخاب شخص</option>` + STATE.parties.map((p) => `<option value="${p.id}">${esc(p.name)}</option>`).join("");
  openModal("ثبت چک صیادی", `
    <div class="form-row"><div class="field"><label>نوع</label><select class="select" id="ch-dir"><option value="received">دریافتی</option><option value="paid">پرداختی</option></select></div><div class="field"><label>طرف حساب</label><select class="select" id="ch-party">${partyOpts}</select></div></div>
    <div class="form-row"><div class="field"><label>بانک</label><input class="input" id="ch-bank" /></div><div class="field"><label>شناسه صیادی</label><input class="input" id="ch-sayadi" dir="ltr" /></div></div>
    <div class="form-row"><div class="field"><label>مبلغ (${curLabel()})</label><input class="input" type="number" id="ch-amt" /></div><div class="field"><label>سررسید شمسی</label><input class="input" id="ch-due" dir="ltr" value="${STATE.todayShamsi}" /></div></div>
    <button class="btn btn-primary" onclick="submitCheque()">ثبت چک</button>
  `);
}
async function submitCheque() { await api("/api/cheques", { method: "POST", body: { direction: document.getElementById("ch-dir").value, party_id: Number(document.getElementById("ch-party").value) || null, bank_name: document.getElementById("ch-bank").value, sayadi_id: document.getElementById("ch-sayadi").value, amount: fromDisplay(document.getElementById("ch-amt").value), due_date: document.getElementById("ch-due").value } }); closeModal(); loadChequesAndInstallments(); }
async function updateCheque(cid, status) { await api(`/api/cheques/${cid}/status`, { method: "PUT", body: { status } }); loadChequesAndInstallments(); }
async function payInstallment(iid, remRial) { const late = fromDisplay(prompt(`جریمه دیرکرد (${curLabel()}):`, "0") || 0); await api(`/api/installments/${iid}/pay`, { method: "POST", body: { amount: remRial + late, late_fee: late } }); loadChequesAndInstallments(); }

// ---------------- Finance Tabs, P&L Statement, Accounts & Transfers ----------------
function showFinanceTab(tab) {
  document.querySelectorAll(".finance-pane").forEach((p) => (p.style.display = "none"));
  document.querySelectorAll("#view-finance .seg-btn").forEach((b) => b.classList.remove("active"));
  document.getElementById(`fpane-${tab}`).style.display = "block";
  document.getElementById(`ftab-${tab}`).classList.add("active");
  if (tab === "pnl") loadPnlReport();
  if (tab === "accounts" || tab === "expenses" || tab === "shifts") loadFinanceView();
}

async function loadPnlReport() {
  const box = document.getElementById("pnl-body");
  try {
    const f = document.getElementById("pnl-from")?.value || "";
    const t = document.getElementById("pnl-to")?.value || "";
    const r = await api(`/api/reports/pnl?from_date=${encodeURIComponent(f)}&to_date=${encodeURIComponent(t)}`);
    const maxExp = Math.max(...r.expenses_by_category.map((e) => e.total), 1);
    const expBars = r.expenses_by_category.length
      ? r.expenses_by_category.map((e) => `<div class="bar-row"><div class="bar-meta"><span>${esc(e.category)}</span><strong class="num">${fmtMoney(e.total)}</strong></div><div class="bar-track"><div class="bar-fill" style="width:${Math.round((e.total / maxExp) * 100)}%;background:var(--danger)"></div></div></div>`).join("")
      : `<p style="color:var(--text-muted);font-size:12.5px">هزینه جاری در این بازه ثبت نشده است.</p>`;
    const methodNames = { cash: "نقدی", pos: "کارتخوان (POS)", card_to_card: "کارت به کارت", cheque: "چک" };
    const payHtml = r.payment_methods.length
      ? r.payment_methods.map((m) => `<div style="display:flex;justify-content:space-between;padding:7px 0;border-bottom:1px solid var(--border)"><span>${methodNames[m.method] || m.method}</span><strong class="num">${fmtMoney(m.total)}</strong></div>`).join("")
      : `<p style="color:var(--text-muted);font-size:12.5px">دریافتی ثبت نشده است.</p>`;
    box.innerHTML = `
      <div class="grid grid-4" style="margin-bottom:16px">
        <div class="kpi-card"><span class="kpi-label">فروش خالص (${r.invoice_count} فاکتور)</span><div class="kpi-value" style="color:var(--primary)">${fmtMoney(r.net_sales)}</div><span class="kpi-sub">بازه ${r.from_date_str} تا ${r.to_date_str}</span></div>
        <div class="kpi-card"><span class="kpi-label">بهای تمام‌شده کالا (COGS)</span><div class="kpi-value">${fmtMoney(r.cogs)}</div><span class="kpi-sub">سود ناخالص: ${fmtMoney(r.gross_profit)}</span></div>
        <div class="kpi-card"><span class="kpi-label">هزینه‌های عملیاتی و ضایعات</span><div class="kpi-value" style="color:var(--danger)">${fmtMoney(r.operating_expenses + r.waste_cost)}</div><span class="kpi-sub">تخفیف کل: ${fmtMoney(r.discounts)}</span></div>
        <div class="kpi-card"><span class="kpi-label">سود خالص واقعی</span><div class="kpi-value" style="color:${r.net_profit >= 0 ? "var(--success)" : "var(--danger)"}">${fmtMoney(r.net_profit)}</div><span class="kpi-sub">حاشیه سود خالص: ${r.net_margin_percent}%</span></div>
      </div>
      <div class="grid grid-2">
        <div class="card" style="background:var(--surface-2);box-shadow:none;margin-bottom:0"><h4 style="margin-top:0">تفکیک هزینه‌های عملیاتی</h4>${expBars}</div>
        <div class="card" style="background:var(--surface-2);box-shadow:none;margin-bottom:0"><h4 style="margin-top:0">تفکیک روش‌های دریافت پول</h4>${payHtml}</div>
      </div>`;
  } catch (_) {
    box.innerHTML = `<p style="color:var(--text-muted)">دسترسی به گزارش سود و زیان فقط برای مدیر مجاز است.</p>`;
  }
}

async function loadFinanceView() {
  const [accs, txs, shifts] = await Promise.all([api("/api/accounts"), api("/api/transactions"), api("/api/shifts")]);
  STATE.accounts = accs; populateAccountDropdowns();
  const typeLbl = { cash: "صندوق نقدی", pos: "کارتخوان POS", bank: "حساب بانکی" };
  document.getElementById("finance-accounts-list").innerHTML = accs.map((a) => `
    <div style="display:flex;justify-content:space-between;align-items:center;padding:11px 0;border-bottom:1px solid var(--border)">
      <div><strong>${esc(a.name)}</strong><div style="font-size:11.5px;color:var(--text-muted)">${typeLbl[a.type] || a.type}</div></div>
      <strong class="num" style="font-size:15px;color:${a.current_balance >= 0 ? "var(--success)" : "var(--danger)"}">${fmtMoney(a.current_balance)}</strong>
    </div>`).join("");

  document.getElementById("tx-tbody").innerHTML = txs.map((t) => `<tr><td class="num">${t.shamsi_date_str}</td><td><span class="badge ${t.direction === "in" ? "badge-success" : "badge-danger"}">${t.direction === "in" ? "واریز" : "برداشت"}</span></td><td>${esc(t.category)}</td><td>${esc(t.account_name || "-")}</td><td class="num"><strong>${fmtMoney(t.amount)}</strong></td><td>${esc(t.note)}</td></tr>`).join("") || `<tr><td colspan="6" style="text-align:center;color:var(--text-muted);padding:20px">تراکنشی ثبت نشده است.</td></tr>`;

  const openSh = shifts.find((s) => s.status === "open"); STATE.openShift = openSh || null;
  document.getElementById("shift-action-btns").innerHTML = openSh ? `<button class="btn btn-danger btn-sm" onclick="closeShiftPrompt()">بستن شیفت و مغایرت‌گیری</button>` : `<button class="btn btn-primary btn-sm" onclick="openShiftPrompt()">شروع شیفت جدید</button>`;
  document.getElementById("shift-status-box").innerHTML = openSh ? `<span class="badge badge-success">شیفت فعال توسط ${esc(openSh.username)} (نقدی اولیه: ${fmtMoney(openSh.opening_cash)})</span>` : `<span class="badge badge-muted">شیفت بازی وجود ندارد.</span>`;
  document.getElementById("shifts-tbody").innerHTML = shifts.map((s) => `<tr><td class="num">${s.shamsi_date_str}</td><td>${esc(s.username)}</td><td class="num">${fmtMoney(s.expected_cash)}</td><td class="num">${s.actual_cash === null ? "باز" : fmtMoney(s.actual_cash)}</td><td><span class="badge ${s.discrepancy === 0 ? "badge-success" : "badge-danger"} num">${fmtMoney(s.discrepancy)}</span></td><td class="num">${fmtMoney(s.pos_total)}</td></tr>`).join("") || `<tr><td colspan="6" style="text-align:center;color:var(--text-muted);padding:20px">شیفتی ثبت نشده است.</td></tr>`;

  if (STATE.user?.role === "admin") {
    const logs = await api("/api/audit-logs");
    document.getElementById("audit-tbody").innerHTML = logs.map((l) => `<tr><td class="num">${l.shamsi_date_str}</td><td>${esc(l.username)}</td><td><code>${esc(l.action)}</code></td><td>${esc(l.summary)}</td></tr>`).join("");
  }
}

function openAddAccountModal() {
  openModal("تعریف صندوق یا حساب بانکی جدید", `
    <div class="field"><label>نام حساب (مثلاً بانک ملت - حساب جاری)</label><input class="input" id="na-name" /></div>
    <div class="form-row">
      <div class="field"><label>نوع</label><select class="select" id="na-type"><option value="bank">حساب بانکی</option><option value="cash">صندوق نقدی</option><option value="pos">دستگاه کارتخوان</option></select></div>
      <div class="field"><label>موجودی اولیه (${curLabel()})</label><input class="input" type="number" id="na-bal" value="0" /></div>
    </div>
    <button class="btn btn-primary" onclick="submitNewAccount()">ذخیره حساب</button>
  `);
}
async function submitNewAccount() {
  await api("/api/accounts", { method: "POST", body: { name: document.getElementById("na-name").value, type: document.getElementById("na-type").value, current_balance: fromDisplay(document.getElementById("na-bal").value) } });
  closeModal(); toast("حساب جدید اضافه شد.", "success"); loadFinanceView();
}
async function submitAccountTransfer() {
  const amt = fromDisplay(document.getElementById("tr-amt").value);
  if (!amt) return toast("مبلغ انتقال را وارد کنید.", "warning");
  await api("/api/accounts/transfer", { method: "POST", body: { from_account_id: Number(document.getElementById("tr-from").value), to_account_id: Number(document.getElementById("tr-to").value), amount: amt, note: document.getElementById("tr-note").value } });
  document.getElementById("tr-amt").value = ""; toast("انتقال وجه با موفقیت ثبت شد.", "success"); loadFinanceView();
}
async function submitTransaction() {
  const amt = fromDisplay(document.getElementById("tx-amount").value); if (!amt) return toast("مبلغ را وارد کنید", "warning");
  await api("/api/transactions", { method: "POST", body: { direction: document.getElementById("tx-dir").value, category: document.getElementById("tx-cat").value, amount: amt, account_id: Number(document.getElementById("tx-account").value), note: document.getElementById("tx-note").value } });
  document.getElementById("tx-amount").value = ""; toast("سند مالی ثبت شد.", "success"); loadFinanceView();
}
async function openShiftPrompt() { await api("/api/shifts/open", { method: "POST", body: { opening_cash: fromDisplay(prompt(`نقدی داخل کشو در ابتدای شیفت (${curLabel()}):`, "0") || 0) } }); loadFinanceView(); }
async function closeShiftPrompt() { const res = await api("/api/shifts/close", { method: "POST", body: { actual_cash: fromDisplay(prompt(`نقدی شمارش‌شده کشو (${curLabel()}):`, "0") || 0) } }); toast(`مغایرت صندوق: ${fmtMoney(res.discrepancy)}`, res.discrepancy === 0 ? "success" : "warning"); loadFinanceView(); }

// ---------------- Settings, Hardware, Backups, Users & License ----------------
function showSettingsTab(tab) {
  document.querySelectorAll(".settings-pane").forEach((p) => (p.style.display = "none"));
  document.querySelectorAll("#view-settings .seg-btn").forEach((b) => b.classList.remove("active"));
  document.getElementById(`pane-${tab}`).style.display = "block";
  document.getElementById(`stab-${tab}`).classList.add("active");
  if (tab === "appearance") renderThemePicker();
  if (tab === "backup") loadBackups();
  if (tab === "users") loadUsers();
  if (tab === "license") renderLicensePane();
}
function populateSettingsView() {
  const s = STATE.settings;
  document.getElementById("set-store-name").value = s.store_name || "";
  document.getElementById("set-store-phone").value = s.store_phone || "";
  document.getElementById("set-national-id").value = s.store_national_id || "";
  document.getElementById("set-store-ig").value = s.store_instagram || "";
  document.getElementById("set-store-addr").value = s.store_address || "";
  document.getElementById("set-footer").value = s.receipt_footer || "";
  document.getElementById("set-currency").value = s.currency_display || "toman";
  document.getElementById("set-print-fmt").value = s.default_print_format || "thermal";
  document.getElementById("set-tax").value = s.tax_rate || "0";
  document.getElementById("lan-url-display").textContent = STATE.lanUrl;

  const flags = [
    ["enable_proforma", "پیش‌فاکتور (استعلام قیمت و تبدیل به فروش)"],
    ["enable_wholesale_tiers", "قیمت‌گذاری ۳ سطحی (خرده / عمده / شرکتی)"],
    ["enable_logistics", "حمل‌ونقل، نوع ماشین، کرایه، باسکول و پروژه"],
    ["enable_production", "خط تولید و دستور تولید کارخانه / کارگاه"],
    ["enable_specs", "کد فنی OEM، سازگاری خودرو و گرید"],
    ["enable_variants", "متغیرهای رنگ، سایز و مدل"],
    ["enable_serials", "شماره سریال / IMEI و گارانتی"],
    ["enable_multi_unit", "چندواحدی (کارتن، تن، بشکه، بسته)"],
    ["enable_expiry", "تاریخ انقضا و مصرف FIFO"],
    ["enable_weighted_barcode", "بارکد وزنی ترازو (پروتئینی، بستنی، هایپر)"],
    ["enable_recipes", "رسپی و کسر خودکار مواد اولیه (BOM)"],
    ["enable_tables", "نقشه سالن و میزها (رستوران و کافه)"],
    ["enable_kitchen_print", "تفکیک چاپ آشپزخانه و بار"],
    ["enable_a4_invoice", "فاکتور رسمی A4 و بارنامه تحویل"],
  ];
  document.getElementById("feature-flags-grid").innerHTML = flags.map(([k, lbl]) => `
    <label style="display:flex;align-items:center;gap:7px;cursor:pointer;font-size:13px">
      <input type="checkbox" class="ff-chk" data-key="${k}" ${s[k] === "1" ? "checked" : ""} /><span>${lbl}</span>
    </label>`).join("");

  const hw = STATE.hardware;
  document.getElementById("hw-rcp-mode").value = hw.receipt_printer?.mode || "html_print";
  document.getElementById("hw-rcp-win").value = hw.receipt_printer?.windows_printer_name || "";
  document.getElementById("hw-rcp-ip").value = hw.receipt_printer?.ip || "192.168.1.200";
  document.getElementById("hw-rcp-port").value = hw.receipt_printer?.port || 9100;
  document.getElementById("hw-lbl-mode").value = hw.label_printer?.mode || "html_svg";
  document.getElementById("hw-lbl-w").value = hw.label_printer?.width_mm || 50;
  document.getElementById("hw-lbl-h").value = hw.label_printer?.height_mm || 30;
  document.getElementById("hw-lbl-ip").value = hw.label_printer?.ip || "192.168.1.205";
  document.getElementById("hw-pos-mode").value = hw.pos_terminal?.mode || "simulation";
  document.getElementById("hw-pos-proto").value = hw.pos_terminal?.protocol || "json_pcpos";
  document.getElementById("hw-pos-ip").value = hw.pos_terminal?.ip || "192.168.1.150";
  document.getElementById("hw-pos-port").value = hw.pos_terminal?.port || 1362;
  document.getElementById("hw-pos-com").value = hw.pos_terminal?.com_port || "COM3";
  document.getElementById("hw-kitch-ip").value = hw.kitchen_printer?.ip || "192.168.1.201";
  document.getElementById("hw-bar-ip").value = hw.bar_printer?.ip || "192.168.1.202";
  renderThemePicker();
  renderLicensePane();
}
async function saveGeneralSettings() {
  const payload = {
    store_name: document.getElementById("set-store-name").value,
    store_phone: document.getElementById("set-store-phone").value,
    store_national_id: document.getElementById("set-national-id").value,
    store_instagram: document.getElementById("set-store-ig").value,
    store_address: document.getElementById("set-store-addr").value,
    receipt_footer: document.getElementById("set-footer").value,
    currency_display: document.getElementById("set-currency").value,
    default_print_format: document.getElementById("set-print-fmt").value,
    tax_rate: document.getElementById("set-tax").value,
  };
  document.querySelectorAll(".ff-chk").forEach((c) => (payload[c.dataset.key] = c.checked ? "1" : "0"));
  const res = await api("/api/settings", { method: "PUT", body: payload });
  STATE.settings = res.settings; applyShellState(); toast("تنظیمات ذخیره شد.", "success");
}
async function discoverHardware() {
  const d = await api("/api/hardware/discover");
  document.getElementById("hw-discovered").innerHTML = `<div style="padding:12px;background:var(--primary-soft);border-radius:11px;font-size:12.5px">
    <strong>پرینترهای سیستم:</strong> ${d.printers.length ? d.printers.map(esc).join(" ، ") : "یافت نشد"}<br/>
    <strong>پورت‌های COM:</strong> ${d.serial_ports.length ? d.serial_ports.join(" ، ") : "یافت نشد"}<br/>
    <strong>آی‌پی شبکه (LAN):</strong> <code dir="ltr">${esc(d.lan_ip)}</code></div>`;
}
async function saveHardwareSettings() {
  const cfg = {
    receipt_printer: { mode: document.getElementById("hw-rcp-mode").value, windows_printer_name: document.getElementById("hw-rcp-win").value, ip: document.getElementById("hw-rcp-ip").value, port: parseInt(document.getElementById("hw-rcp-port").value || 9100, 10) },
    label_printer: { mode: document.getElementById("hw-lbl-mode").value, width_mm: parseInt(document.getElementById("hw-lbl-w").value || 50, 10), height_mm: parseInt(document.getElementById("hw-lbl-h").value || 30, 10), ip: document.getElementById("hw-lbl-ip").value },
    pos_terminal: { enabled: document.getElementById("hw-pos-mode").value !== "simulation", mode: document.getElementById("hw-pos-mode").value, protocol: document.getElementById("hw-pos-proto").value, ip: document.getElementById("hw-pos-ip").value, port: parseInt(document.getElementById("hw-pos-port").value || 1362, 10), com_port: document.getElementById("hw-pos-com").value },
    kitchen_printer: { ip: document.getElementById("hw-kitch-ip").value }, bar_printer: { ip: document.getElementById("hw-bar-ip").value },
  };
  const res = await api("/api/hardware/config", { method: "PUT", body: cfg });
  STATE.hardware = res.config; toast("تنظیمات سخت‌افزار ذخیره شد.", "success");
}
async function testCashDrawer() { const res = await api("/api/hardware/drawer-kick", { method: "POST" }); toast(res.message, res.ok ? "success" : "warning"); }
async function testPosTerminal() { const res = await api("/api/hardware/pos-pay", { method: "POST", body: { amount_rial: 10000, invoice_no: "TEST" } }); toast(res.message, "success"); }

async function loadBackups() {
  const list = await api("/api/backup/list");
  document.getElementById("backup-list").innerHTML = list.length ? list.map((b) => `<div style="display:flex;justify-content:space-between;align-items:center;padding:9px 0;border-bottom:1px solid var(--border)"><span dir="ltr">${esc(b.filename)} (${b.size_kb} KB)</span><a class="btn btn-sm" href="/api/backup/download/${encodeURIComponent(b.filename)}">دانلود</a></div>`).join("") : `<p style="color:var(--text-muted)">بکاپی ذخیره نشده است.</p>`;
}
async function createBackupNow() { const res = await api("/api/backup/create", { method: "POST" }); toast(`بکاپ ${res.filename} ایجاد شد.`, "success"); loadBackups(); }
async function restoreBackupFile(input) {
  if (!input.files?.length || !confirm("دیتابیس فعلی با بکاپ جایگزین می‌شود. ادامه می‌دهید؟")) return;
  const fd = new FormData(); fd.append("file", input.files[0]);
  const res = await api("/api/backup/restore", { method: "POST", body: fd }); toast(res.message, "success"); setTimeout(() => location.reload(), 1200);
}
async function loadUsers() {
  if (STATE.user?.role !== "admin") return;
  const users = await api("/api/users");
  document.getElementById("users-tbody").innerHTML = users.map((u) => `<tr><td dir="ltr">${esc(u.username)}</td><td>${esc(u.full_name)}</td><td>${esc(u.role)}</td><td>${u.permissions?.can_see_profit ? "بله" : "مخفی"}</td><td>${u.permissions?.can_void_invoice ? "بله" : "ممنوع"}</td></tr>`).join("");
}
function openAddUserModal() {
  openModal("کاربر جدید", `
    <div class="form-row"><div class="field"><label>نام کاربری</label><input class="input" id="nu-user" dir="ltr" /></div><div class="field"><label>نام کامل</label><input class="input" id="nu-name" /></div><div class="field"><label>رمز عبور</label><input class="input" type="password" id="nu-pass" dir="ltr" /></div><div class="field"><label>نقش</label><select class="select" id="nu-role"><option value="cashier">صندوقدار</option><option value="waiter">گارسون / انباردار</option><option value="admin">مدیر</option></select></div></div>
    <label style="display:flex;gap:8px;margin-bottom:6px"><input type="checkbox" id="nu-profit" /> اجازه مشاهده سود و قیمت خرید</label>
    <label style="display:flex;gap:8px;margin-bottom:14px"><input type="checkbox" id="nu-void" /> اجازه ابطال فاکتور</label>
    <button class="btn btn-primary" onclick="submitNewUser()">ساخت کاربر</button>
  `);
}
async function submitNewUser() {
  await api("/api/users", { method: "POST", body: { username: document.getElementById("nu-user").value, full_name: document.getElementById("nu-name").value, password: document.getElementById("nu-pass").value, role: document.getElementById("nu-role").value, permissions: { can_see_profit: document.getElementById("nu-profit").checked, can_see_buy_price: document.getElementById("nu-profit").checked, can_void_invoice: document.getElementById("nu-void").checked } } });
  closeModal(); loadUsers();
}
function openLoginModal() {
  openModal("تغییر کاربر", `
    <p style="font-size:12.5px;color:var(--text-muted);margin-top:0">ورود پیش‌فرض: مدیر (<code>admin / 1234</code>) یا صندوقدار (<code>cashier / 1234</code>)</p>
    <div class="field"><label>نام کاربری</label><input class="input" id="lg-u" dir="ltr" value="admin" /></div>
    <div class="field"><label>رمز عبور</label><input class="input" type="password" id="lg-p" dir="ltr" value="1234" /></div>
    <button class="btn btn-primary" onclick="submitLogin()">ورود به حساب</button>
  `);
}
async function submitLogin() {
  const res = await api("/api/auth/login", { method: "POST", body: { username: document.getElementById("lg-u").value, password: document.getElementById("lg-p").value } });
  STATE.token = res.token; localStorage.setItem("hp_token", res.token); closeModal(); toast(`خوش آمدید، ${res.user.full_name}`, "success"); await initApp();
}

function renderLicensePane() {
  const lic = STATE.license;
  document.getElementById("lic-hwid").value = lic.hwid || "";
  document.getElementById("license-detail-box").innerHTML = `<div class="grid grid-3">
    <div class="kpi-card"><span class="kpi-label">وضعیت</span><div class="kpi-value" style="font-size:16px">${esc(lic.status)}</div><span class="kpi-sub">${esc(lic.message || "")}</span></div>
    <div class="kpi-card"><span class="kpi-label">دارنده</span><div class="kpi-value" style="font-size:16px">${esc(lic.customer || "-")}</div><span class="kpi-sub">نوع: ${esc(lic.license_type || "-")}</span></div>
    <div class="kpi-card"><span class="kpi-label">پشتیبانی تا</span><div class="kpi-value" style="font-size:16px">${esc(lic.support_until || "-")}</div><span class="kpi-sub">ماژول‌ها: ${(lic.modules || []).length}</span></div>
  </div>`;
}
function copyHwid() { navigator.clipboard?.writeText(document.getElementById("lic-hwid").value); toast("کد HWID کپی شد.", "success"); }
function loadLicFile(input) { if (!input.files?.length) return; const r = new FileReader(); r.onload = () => { document.getElementById("lic-input").value = r.result; }; r.readAsText(input.files[0]); }
async function activateLicense() {
  const text = document.getElementById("lic-input").value.trim(); if (!text) return toast("کد لایسنس خالی است.", "warning");
  const res = await api("/api/license/activate", { method: "POST", body: { license_text: text } });
  STATE.license = res.license; applyShellState(); renderLicensePane(); toast("لایسنس با موفقیت فعال شد.", "success");
}
function openCallerIdTest() {
  openModal("جستجوی تماس ورودی (کالرآیدی)", `<div style="display:flex;gap:8px;margin-bottom:12px"><input class="input" id="cid-phone" dir="ltr" placeholder="09123456789" /><button class="btn btn-primary" onclick="lookupCallerId()">جستجو</button></div><div id="cid-result"></div>`);
}
async function lookupCallerId() {
  const r = await api(`/api/hardware/caller-id/lookup?phone=${encodeURIComponent(document.getElementById("cid-phone").value.trim())}`);
  document.getElementById("cid-result").innerHTML = r.found
    ? `<div class="card" style="background:var(--success-soft);box-shadow:none"><strong>${esc(r.party.name)}</strong> (${esc(r.party.phone)})<br/>آدرس: ${esc(r.party.address || "-")}<br/>مانده حساب: ${fmtMoney(r.party.balance)}<div style="margin-top:8px"><button class="btn btn-primary btn-sm" onclick="document.getElementById('pos-party').value='${r.party.id}';closeModal();switchView('pos');">ثبت فاکتور</button></div></div>`
    : `<p style="color:var(--warning)">مشتری با این شماره ثبت نشده است.</p>`;
}

initApp();
