"use strict";

/* =======================
   MIXCODDER — Tek Script
   - Token Guard + 3dk Uyarı + Auto-Logout
   - API Helper (Bearer ekler)
   - UI Helpers (Tabs/Admin dropdown/Stats/Stock filter/Product filters/Active nav)
   ======================= */
(function () {
  /* ==== Ayarlar / Sabitler */
  const LS_TOKEN = "mixcodder_token";
  const LS_EMAIL = "mixcodder_email";
  const LS_USER  = "mixcodder_username";
  const WARNING_MS = 3 * 60 * 1000; // 3 dk kala uyar

  /* ---- URL'leri body data-* veya fallback'ten al */
  function getUrl(name, fallback) {
    try {
      const d = document.body?.dataset || {};
      if (name === "login")  return d.urlLogin  || fallback;   // ör: data-url-login="/giris"
      if (name === "logout") return d.urlLogout || fallback;   // ör: data-url-logout="/cikis"
    } catch {}
    return fallback;
  }
  const LOGIN_URL  = getUrl("login",  "/giris");
  const LOGOUT_URL = getUrl("logout", "/cikis");

  /* ---- JWT utils */
  function decodeJwtPayload(token) {
    if (!token) return null;
    const part = token.split(".")[1];
    if (!part) return null;
    const b64 = part.replace(/-/g, "+").replace(/_/g, "/");
    const pad = "=".repeat((4 - (b64.length % 4)) % 4);
    try { return JSON.parse(atob(b64 + pad)); } catch { return null; }
  }
  function tokenExpMs(token) {
    const p = decodeJwtPayload(token);
    return p?.exp ? p.exp * 1000 : null;
  }

  /* ---- Logout (local + Django session) */
  async function logoutUser({ silent = false } = {}) {
    try {
      localStorage.removeItem(LS_TOKEN);
      localStorage.removeItem(LS_EMAIL);
      localStorage.removeItem(LS_USER);
      await fetch(LOGOUT_URL, { method: "GET", credentials: "same-origin" }).catch(() => {});
    } finally {
      if (!silent) {
        // İstersen burada toast gösterebilirsin
        // alert("Çıkış yapıldı 👋");
      }
      window.location.assign(LOGIN_URL);
    }
  }

  /* ---- 3 dk kala uyarı + otomatik logout planlayıcı */
  let warnShown = false;
  let warnTimer = null;
  let expireTimer = null;
  let pollInterval = null;

  function clearTimers() {
    if (warnTimer)   { clearTimeout(warnTimer); warnTimer = null; }
    if (expireTimer) { clearTimeout(expireTimer); expireTimer = null; }
    if (pollInterval){ clearInterval(pollInterval); pollInterval = null; }
  }

  async function showSessionWarning(minutesLeft) {
    const ok = window.confirm(`Oturumunuz ${minutesLeft} dakika içinde sona erecek.\nDevam etmek ister misiniz?`);
    if (ok) {
      // Refresh endpoint yoksa kullanıcıyı login sayfasına alıp tekrar giriş iste.
      window.location.assign(LOGIN_URL);
    } else {
      await logoutUser({ silent: true });
    }
  }

  function scheduleTokenChecks(token) {
    clearTimers();
    const exp = tokenExpMs(token);
    if (!exp) { logoutUser({ silent: true }); return; }

    const now = Date.now();
    const remain = exp - now;

    // Süresi geçmişse
    if (remain <= 0) { logoutUser({ silent: true }); return; }

    // Uyarı planı
    const warnIn = remain - WARNING_MS;
    if (warnIn <= 0 && !warnShown) {
      warnShown = true;
      const mins = Math.max(1, Math.round(remain / 60000));
      showSessionWarning(mins);
    } else if (warnIn > 0) {
      warnTimer = setTimeout(() => {
        if (!warnShown) {
          warnShown = true;
          const left = (tokenExpMs(localStorage.getItem(LS_TOKEN)) || Date.now()) - Date.now();
          const mins = Math.max(1, Math.round(left / 60000));
          showSessionWarning(mins);
        }
      }, warnIn);
    }

    // Kesin bitişte logout (1 sn tampon)
    expireTimer = setTimeout(() => logoutUser({ silent: true }), remain + 1000);

    // Uzun açık sayfalar için her dakikada bir kontrol
    pollInterval = setInterval(checkTokenExpiration, 60 * 1000);
  }

  function checkTokenExpiration() {
    const token = localStorage.getItem(LS_TOKEN);
    if (!token) return; // public sayfadaysa problem değil
    const exp = tokenExpMs(token);
    if (!exp) { logoutUser({ silent: true }); return; }
    const remain = exp - Date.now();

    if (remain <= 0) {
      alert("Oturum süresi doldu. Lütfen yeniden giriş yapın ⏳");
      logoutUser({ silent: true });
      return;
    }
    if (remain < WARNING_MS && !warnShown) {
      warnShown = true;
      const mins = Math.max(1, Math.round(remain / 60000));
      showSessionWarning(mins);
    }
    // Timer’lar kurulu değilse kur
    if (!warnTimer && !expireTimer) scheduleTokenChecks(token);
  }

  /* ---- Sayfa guard (login dışı sayfalarda) */
  function isLoginPage() {
    return !!document.querySelector("form.login-form") ||
           window.location.pathname.replace(/\/+$/,"") === LOGIN_URL.replace(/\/+$/,"");
  }
  function hasSessionCookie() {
    return document.cookie.split(";").some(c => c.trim().startsWith("sessionid="));
  }
  function guardPage() {
    if (isLoginPage()) return;
    const hasToken = !!localStorage.getItem(LS_TOKEN);
    const hasSess  = hasSessionCookie();
    if (!hasToken && !hasSess) {
      window.location.replace(LOGIN_URL);
      return;
    }
    if (hasToken) scheduleTokenChecks(localStorage.getItem(LS_TOKEN));
  }

  /* ---- Logout link bağla (tek kez) — GÜÇLENDİRİLMİŞ */
  function wireLogoutLink() {
    const link =
      document.querySelector('#logout, [data-logout="true"]') ||
      document.querySelector(`a[href="${LOGOUT_URL}"]`) ||
      document.querySelector('a[href$="/cikis"]');
    if (!link || link.__bound) return;
    link.__bound = true;

    // capture:true ile en erken safhada yakala + çakışmaları kes
    link.addEventListener("click", (e) => {
      e.preventDefault();
      e.stopPropagation();
      if (e.stopImmediatePropagation) e.stopImmediatePropagation();

      // Menü açıksa kapat (UI temizliği)
      try {
        const adminMenu   = document.getElementById("adminMenu");
        const adminToggle = document.getElementById("adminToggle");
        if (adminMenu && adminToggle) {
          adminMenu.classList.add("hidden");
          adminMenu.setAttribute("aria-hidden","true");
          adminToggle.setAttribute("aria-expanded","false");
        }
      } catch {}

      logoutUser();
    }, true);
  }

  /* ---- API helper (Bearer ekler, 401'de logout) */
  async function apiFetch(input, options = {}) {
    const token = localStorage.getItem(LS_TOKEN);
    const headers = new Headers(options.headers || {});
    if (token && !headers.has("Authorization")) headers.set("Authorization", "Bearer " + token);

    let body = options.body;
    if (body && typeof body === "object" && !(body instanceof FormData)) {
      if (!headers.has("Content-Type")) headers.set("Content-Type", "application/json");
      body = JSON.stringify(body);
    }
    const resp = await fetch(input, { ...options, headers, body, credentials: options.credentials || "same-origin" });
    if (resp.status === 401) {
      await logoutUser({ silent: true });
      throw new Error("Yetkisiz (401) — otomatik çıkış yapıldı");
    }
    return resp;
  }

  /* =======================
     UI: Tabs / Admin dropdown / Stats / Stock filter / Product filters / Active nav
     ======================= */
  function initTabs() {
    const icerikKutusu = document.getElementById("icerikKutusu");
    const tabs = document.querySelectorAll(".tab-row .tab");
    const icerikler = {
      "İstatistik": { baslik:"İstatistik İçeriği", alt:"İstatistik", aciklama:"Bu bölüm istatistik verilerini içerir. Grafikler, tablolar ve analizler burada gösterilir." },
      "Hareketler": { baslik:"Hareketler İçeriği", alt:"Hareketler", aciklama:"Son işlemler, stok giriş-çıkışları ve işlem logları burada yer alır." },
      "Stok":       { baslik:"Stok Durumu",       alt:"Stok",       aciklama:"Depo düzeyleri, ürün stok miktarları ve kritik eşikler burada gösterilir." },
      "Ürünler":    { baslik:"Ürün Yönetimi",     alt:"Ürünler",    aciklama:"Ürün ekleme, düzenleme ve kategori yönetimi bu alanda yapılır." },
      "Arena":      { baslik:"Senaryo Alanı",     alt:"Arena",      aciklama:"Simülasyonlar, test senaryoları ve özel işlemler burada yer alır." },
    };
    function renderForTabName(secilen) {
      const v = icerikler[secilen];
      if (!icerikKutusu) return;
      icerikKutusu.innerHTML = v
        ? `<div><div class="icerik-baslik">${v.baslik}</div><h2>${v.alt}</h2><p>${v.aciklama}</p></div>`
        : `<div><p>İçerik bulunamadı.</p></div>`;
    }
    if (icerikKutusu && tabs.length) {
      tabs.forEach(btn => {
        btn.addEventListener("click", () => {
          tabs.forEach(b => b.classList.remove("active"));
          btn.classList.add("active");
          renderForTabName(btn.textContent.trim());
        });
      });
      const initial = Array.from(tabs).find(t => t.classList.contains("active")) || tabs[0];
      if (initial) { initial.classList.add("active"); renderForTabName(initial.textContent.trim()); }
    }
  }

 (function adminDropdownModule(){
  const dropdown   = document.querySelector('.admin-dropdown');
  const adminToggle= document.getElementById('adminToggle');
  const adminMenu  = document.getElementById('adminMenu');
  if (!dropdown || !adminToggle || !adminMenu) return;

  let isOpen = false;

  const openMenu = () => {
    isOpen = true;
    adminMenu.classList.remove('hidden');
    adminMenu.setAttribute('aria-hidden','false');
    adminToggle.setAttribute('aria-expanded','true');
  };
  const closeMenu = () => {
    isOpen = false;
    adminMenu.classList.add('hidden');
    adminMenu.setAttribute('aria-hidden','true');
    adminToggle.setAttribute('aria-expanded','false');
  };

  // Toggle
  adminToggle.addEventListener('click', (e) => {
    e.preventDefault();
    e.stopPropagation();
    isOpen ? closeMenu() : openMenu();
  });

  // Menü içindeki etkileşimler: dışarı tıklama handler'ına kabarcıklanmasın
  const stopInside = (e) => { e.stopPropagation(); };
  adminMenu.addEventListener('pointerdown', stopInside, true);
  adminMenu.addEventListener('click',       stopInside, true);

  // Dışarı tıklayınca kapat (pointerdown: diğer click handler'larıyla çakışmaz)
  document.addEventListener('pointerdown', (e) => {
    if (!isOpen) return;

    // Dropdown içinde ise kapatma
    if (dropdown.contains(e.target)) return;

    // Chat widget'ına tıklanıyorsa menüyü kapatma (çakışmayı engeller)
    if (e.target.closest('.chat-widget-container')) return;

    closeMenu();
  });

  // ESC ile kapat
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && isOpen) closeMenu();
  });

  // Menü içi linkler — logout'u bu blokta ele alma; ayrı handler var
  adminMenu.addEventListener('click', (e) => {
    const link = e.target.closest('a');
    if (!link) return;

    e.stopPropagation();

    // Logout linkini geç (alttaki özel handler çalışacak)
    if (link.matches('#logout, [data-logout="true"], a[href$="/cikis"]')) {
      return;
    }

    // Diğer linkler doğal gitsin (istersen garanti yönlendirme aç):
    // e.preventDefault();
    // window.location.href = link.href;
  });

  // Logout linki — en erken safhada yakala ve çakışmaları kes
  const logoutLink = adminMenu.querySelector('#logout, [data-logout="true"], a[href$="/cikis"]');
  if (logoutLink) {
    logoutLink.addEventListener('click', (e) => {
      e.preventDefault();
      e.stopPropagation();
      if (e.stopImmediatePropagation) e.stopImmediatePropagation();

      closeMenu();

      if (typeof logoutUser === 'function') {
        logoutUser(); // projendeki mevcut çıkış akışı
      } else if (logoutLink.href) {
        window.location.href = logoutLink.href;
      } else {
        window.location.href = '/cikis';
      }
    }, true); // capture: önce biz çalışalım
  }
})();

  // *** EKLENDİ: initAdminDropdown için no-op shim (IIFE zaten çalıştırıyor) ***
  function initAdminDropdown(){ /* IIFE adminDropdownModule zaten init ediyor */ }

  function initStatsClicks() {
    const statsContainer = document.querySelector(".stats");
    const chartPlaceholder = document.querySelector(".chart-placeholder");
    if (!(statsContainer && chartPlaceholder)) return;

    statsContainer.addEventListener("click", (e) => {
      const card = e.target.closest(".stat");
      if (!card) return;
      document.querySelectorAll(".stat").forEach(s => s.classList.remove("active"));
      card.classList.add("active");
      const key = card.getAttribute("data-stat") || card.querySelector(".k")?.textContent.trim();
      chartPlaceholder.textContent = `Grafik: ${key} (veri yükleniyor...)`;
      setTimeout(() => { chartPlaceholder.textContent = `Grafik: ${key} — örnek veri görüntüleniyor`; }, 600);
    });
    document.querySelectorAll(".stat").forEach(s => {
      s.setAttribute("tabindex","0");
      s.addEventListener("keydown", (e) => {
        if (e.key === "Enter" || e.key === " ") { e.preventDefault(); s.click(); }
      });
    });
  }

  function initStockFilter() {
    const table = document.querySelector(".card table.table-reset");
    if (!table) return;
    const bar = document.createElement("div");
    bar.style.margin = "8px 0 12px";
    bar.innerHTML = `<button class="btn-filter" data-filter="all">Tümü</button>
                     <button class="btn-filter" data-filter="kritik">Kritik</button>
                     <button class="btn-filter" data-filter="tukendi">Tükendi</button>`;
    table.parentNode.insertBefore(bar, table);
    bar.addEventListener("click", (e) => {
      const btn = e.target.closest(".btn-filter"); if (!btn) return;
      const f = btn.getAttribute("data-filter");
      const rows = table.querySelectorAll("tbody tr");
      rows.forEach(r => r.style.display = "");
      if (f === "kritik")  rows.forEach(r => { if (!r.querySelector(".status-critical")) r.style.display = "none"; });
      if (f === "tukendi") rows.forEach(r => { if (!r.querySelector(".status-empty"))    r.style.display = "none"; });
    });
  }

  function initProductFilters() {
    const searchInput   = document.getElementById("searchInput");
    const brandSelect   = document.getElementById("brandSelect");
    const categorySelect= document.getElementById("categorySelect");
    const sortSelect    = document.getElementById("sortSelect");
    const applyFilter   = document.getElementById("applyFilter");
    const clearFilter   = document.getElementById("clearFilter");
    const productGrid   = document.querySelector(".product-grid");
    if (!productGrid) return;
    let productCards = Array.from(document.querySelectorAll(".product-card"));

    const getName = c => c.querySelector(".product-name")?.textContent || "";
    const getBarcode = c => c.querySelector(".barcode")?.textContent || "";
    const getPrice = c => {
      const el = Array.from(c.querySelectorAll(".product-info .value")).find(x => x.textContent.includes("₺"));
      const txt = el ? el.textContent : "";
      const clean = txt.replace(/[^0-9,.-]/g,"").replace(/,/g,"");
      return parseFloat(clean) || 0;
    };

    function applyFilters() {
      const q = (searchInput?.value || "").toLowerCase().trim();
      const brand = (brandSelect?.value || "").toLowerCase();
      const category = (categorySelect?.value || "").toLowerCase();

      productCards.forEach(card => {
        const name = getName(card).toLowerCase();
        const barcode = getBarcode(card).toLowerCase();
        const blob = (name + " " + barcode);
        const okQ = !q || blob.includes(q) || name.includes(q);
        const okB = !brand || blob.includes(brand);
        const okC = !category || blob.includes(category);
        card.style.display = (okQ && okB && okC) ? "" : "none";
      });

      const sort = sortSelect?.value;
      if (sort) {
        const visible = productCards.filter(c => c.style.display !== "none");
        let sorted = visible.slice();
        if (sort === "name-asc" || sort === "name-desc") {
          sorted.sort((a,b) => getName(a).localeCompare(getName(b), "tr", { sensitivity:"base" }));
          if (sort === "name-desc") sorted.reverse();
        } else if (sort === "price-asc" || sort === "price-desc") {
          sorted.sort((a,b) => getPrice(a) - getPrice(b));
          if (sort === "price-desc") sorted.reverse();
        }
        sorted.forEach(c => productGrid.appendChild(c));
      }
    }

    applyFilter?.addEventListener("click", e => { e.preventDefault(); applyFilters(); });
    clearFilter?.addEventListener("click", e => {
      e.preventDefault();
      if (searchInput) searchInput.value = "";
      if (brandSelect) brandSelect.value = "";
      if (categorySelect) categorySelect.value = "";
      if (sortSelect) sortSelect.value = "";
      productCards.forEach(c => { c.style.display = ""; });
      productCards.forEach(c => productGrid.appendChild(c)); // orijinal sırayı geri koy
    });
    searchInput?.addEventListener("input", applyFilters);
  }

  function highlightActiveNav() {
    try {
      const path = window.location.pathname;
      document.querySelectorAll(".sidebar a").forEach(a => {
        const href = a.getAttribute("href");
        if (!href) return;
        // Tam eşleşme ya da aynı rota
        if (href === path || (href !== "/" && path.startsWith(href))) {
          a.classList.add("active");
        }
      });
    } catch {}
  }

 
  function toText(v){
  if (v == null) return "";
  if (typeof v === "string") return v;
  try { return JSON.stringify(v, null, 2); } catch { return String(v); }
}
// basit kaçış (liste render'ında kullanıyoruz)
function escapeHtml(s){
  return String(s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
}
  document.addEventListener("DOMContentLoaded", () => {
    // Güvenlik
    guardPage();
    wireLogoutLink();
    checkTokenExpiration(); // anlık kontrol

    // UI
    initTabs();
    initAdminDropdown();   // no-op shim (IIFE zaten init ediyor)
    initStatsClicks();
    initStockFilter();
    initProductFilters();
    highlightActiveNav();
  });

  // Global dışa aç (isteğe bağlı kullanım için)
  window.MixcodderAuth = { logoutUser, apiFetch, decodeJwtPayload, tokenExpMs };
  window.apiFetch = apiFetch;
})();
// script.js dosyanın içinde, "DOMContentLoaded" bloğunun içine ekle

document.addEventListener("DOMContentLoaded", () => {
  // ... senin dosyadaki diğer kodların burada olabilir ...

  

  // 1. Gerekli HTML elementlerini seçiyoruz
  const notificationContainer = document.getElementById("custom-notification-container");
  const notificationBox = document.getElementById("custom-notification");
  const notificationContent = document.getElementById("notification-content");
  const notificationCloseBtn = document.getElementById("notification-close-btn");
  let notificationTimer = null; // Bildirimi otomatik kapatmak için zamanlayıcı
  let lastNotificationId = null;

  function showNotification(message, id) {
  if (!notificationBox || !message) return;
  if (notificationTimer) clearTimeout(notificationTimer);

  lastNotificationId = id || null;                // <<< id’yi sakla
  notificationContent.textContent = message;
  notificationBox.classList.add("show");
  notificationTimer = setTimeout(hideNotification, 7000);
}

async function hideNotification() {
  notificationBox.classList.remove("show");
  // okundu bildir (varsa)
  if (lastNotificationId != null) {
    try { await apiFetch(`/api/Notification/${lastNotificationId}/read`, { method: 'PUT' }); } catch {}
    lastNotificationId = null;
  }
}

  // 4. API'den YENİ bildirimleri çekmek için fonksiyon
  // (Bu artık sadece sayfa açıkken yeni bir şey var mı diye kontrol etmek için var)
  async function fetchNewNotifications() {
  try {
    const response = await apiFetch("/api/Notification");
    if (!response.ok) return;
    const data = await response.json();

    // >>> ASP.NET listesine göre: ilk okunmamışı bul
    const arr = Array.isArray(data) ? data : (data?.items || []);
    const unread = arr.find(x => x && (x.okunduMu === false || x.okunduMu === 0));
    if (unread) {
      const text = [unread.baslik, unread.icerik].filter(Boolean).join(' — ') || 'Yeni bildirimin var.';
      showNotification(text, unread.id);
    }
  } catch (error) {
    console.error("Periyodik bildirim kontrolü sırasında hata oluştu:", error);
  }
}

  // 5. Kapatma butonuna tıklama olayını bağlıyoruz
  if (notificationCloseBtn) {
    notificationCloseBtn.addEventListener("click", hideNotification);
  }

  // 6. ANA MANTIK: Sayfa ilk yüklendiğinde ne olacağını belirliyoruz
  // Önce Django'nun HTML'e gömdüğü bir mesaj var mı diye kontrol et
  if (notificationContainer && notificationContainer.dataset.initialMessage) {
    const initialMessage = notificationContainer.dataset.initialMessage;
    // Eğer mesaj varsa, anında göster. API'ye sormaya gerek yok.
    showNotification(initialMessage);
  }


  // Bu satırı aktif edersen, kullanıcı sayfada beklerken her 1 dakikada bir

   setInterval(fetchNewNotifications, 60000);


});

document.addEventListener('click', (ev) => {
  const a = ev.target.closest('.admin-menu a');
  if (!a) return;

  // Logout özel akışla yönetiliyor; burada dokunma
  if (a.matches('#logout, [data-logout="true"], a[href$="/cikis"]')) return;

  // Başka bir script preventDefault yaptıysa, mikro iş kuyruğunda zorla git
  queueMicrotask(() => {
    if (ev.defaultPrevented) {
      window.location.href = a.href;
    }
  });
}, true);

(function NotificationsDropdownModule(){
  const dropdown = document.querySelector('.notif-dropdown');
  if (!dropdown) return;

  const btn     = document.getElementById('notifToggle');
  const menu    = document.getElementById('notifMenu');
  const listEl  = document.getElementById('notifList');
  const emptyEl = document.getElementById('notifEmpty');
  const badgeEl = document.getElementById('notifBadge');
  const refresh = document.getElementById('notifRefresh');

  // Django proxy endpointleri
  const ENDPOINT_NOTIF = '/api/Notification'; // ASP.NET Notification list (id, baslik, icerik, olusturmaTarihi, okunduMu)
  const ENDPOINT_LOGS  = '/api/ActionLog';    // (opsiyonel) loglar
  // (opsiyonel) backend'te varsa okundu işaretleyeceğimiz bir endpoint
  const ENDPOINT_MARK_READ = '/api/Notification/mark-read';

  // local state
  const LAST_OPEN_KEY = 'mc_notif_last_open';
  let isOpen = false;
  let loadedOnce = false;
  let itemsCache = [];               // render için son veri
  const unreadIds = new Set();       // okunmamış bildirim id'leri (sadece Notification)

  // helpers ---------------------------------------------------
  function escapeHtml(s){ return String(s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c])); }
  function formatTs(ms){
    try { return new Date(ms).toLocaleString('tr-TR',{year:'numeric',month:'short',day:'2-digit',hour:'2-digit',minute:'2-digit'}); }
    catch { return ''; }
  }
  function displayMsg(v){
    if (v == null) return '';
    if (typeof v === 'string') return v;
    if (v && typeof v === 'object'){
      const s = [v.baslik, v.icerik].filter(Boolean).join(' — ');
      if (s) return s;
      try { return JSON.stringify(v, null, 2); } catch { /*noop*/ }
    }
    return String(v);
  }

  // normalizer'lar -------------------------------------------
  function normalizeNotificationList(raw){
    const arr = Array.isArray(raw) ? raw : (raw?.items || raw?.results || (raw ? [raw] : []));
    return (arr || []).map(x => {
      const msg = (x && typeof x === 'object')
        ? [x.baslik, x.icerik].filter(Boolean).join(' — ') || x
        : (x ?? '');
      const ts   = x?.olusturmaTarihi ? Date.parse(String(x.olusturmaTarihi)) : Date.now();
      const user = x?.kullaniciEmail || 'Sistem';
      return {
        id: x?.id,                       // kritik: id tut
        msg, user, ts,
        type: 'notif',
        okundu: !!x?.okunduMu            // true/false
      };
    }).filter(i => i.msg !== '');
  }
  function normalizeActionLogs(raw){
    const arr = Array.isArray(raw) ? raw : (raw?.items || raw?.results || []);
    return (arr || []).map(x => {
      const msg  = x.eylem ? (x.eylem + (x.detay ? ` — ${x.detay}` : '')) : (x.detay || x.message || x.text || '');
      const t    = x.tarih || x.timestamp || x.created_at || x.createdAt || x.date;
      const ts   = t ? Date.parse(String(t)) : Date.now();
      const user = x.kullaniciEmail || x.user || 'Sistem';
      return { id: undefined, msg, user, ts, type: (x.eylem || 'log').toString().toLowerCase(), okundu: true };
    }).filter(i => i.msg);
  }

  // badge / unread -------------------------------------------
  function computeUnread(notificationItems){
    unreadIds.clear();
    notificationItems.forEach(it => {
      if (it.id != null && !it.okundu) unreadIds.add(String(it.id));
    });
    updateBadge(unreadIds.size);
  }
  function updateBadge(count){
    if (!badgeEl) return;
    if (count > 0){
      badgeEl.textContent = count > 9 ? '9+' : String(count);
      badgeEl.hidden = false;
    } else {
      badgeEl.hidden = true;
      badgeEl.textContent = '';
    }
  }
  function clearBadgeAndRememberOpen(){
    localStorage.setItem(LAST_OPEN_KEY, String(Date.now()));
    updateBadge(0);
  }

  // open/close ------------------------------------------------
  const openMenu = async () => {
    isOpen = true;
    menu.classList.remove('hidden');
    menu.setAttribute('aria-hidden','false');
    btn.setAttribute('aria-expanded','true');

    // rozet hemen sıfırlansın
    clearBadgeAndRememberOpen();

    if (!loadedOnce) { await loadHistory(); loadedOnce = true; }
  };
  const closeMenu = () => {
    isOpen = false;
    menu.classList.add('hidden');
    menu.setAttribute('aria-hidden','true');
    btn.setAttribute('aria-expanded','false');
  };
  const toggle = () => isOpen ? closeMenu() : openMenu();

  btn.addEventListener('click', (e)=>{ e.preventDefault(); e.stopPropagation(); toggle(); });
  menu.addEventListener('pointerdown', e => e.stopPropagation(), true);
  menu.addEventListener('click',       e => e.stopPropagation(), true);
  document.addEventListener('pointerdown', (e) => {
    if (!isOpen) return;
    if (dropdown.contains(e.target)) return;
    if (e.target.closest('.admin-dropdown')) return;
    if (e.target.closest('.chat-widget-container')) return;
    closeMenu();
  });
  document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && isOpen) closeMenu(); });

  refresh.addEventListener('click', async (e) => { e.preventDefault(); e.stopPropagation(); await loadHistory(true); });

  // listeyi yükle --------------------------------------------
  // listeyi yükle --------------------------------------------
  async function loadHistory(){
    renderSkeleton();

    let notifs=[];
    try{
      // DEĞİŞİKLİK: Artık sadece Notification'ı çağırıyoruz.
      const r = await apiFetch(ENDPOINT_NOTIF, { credentials: "same-origin" }).catch(()=>null);
      
      if (r && r.ok) notifs = await r.json();

    }catch(err){ console.error('Bildirim yüklenemedi:', err); }

    const notifItems = normalizeNotificationList(notifs);
    // const logItems... satırı kaldırıldı.

    // okunmamış setini hesapla → rozeti güncelle
    computeUnread(notifItems);

    // DEĞİŞİKLİK: itemsCache artık sadece notifItems'ı içeriyor
    itemsCache = [...notifItems].sort((a,b) => b.ts - a.ts);
    renderList(itemsCache);
  }

  // render ----------------------------------------------------
  function renderSkeleton(){
    listEl.innerHTML = `
      <div class="notif-item" role="listitem" aria-busy="true">
        <div class="i">⏳</div>
        <div class="t">
          <div class="msg" style="background:#f1f5f9;height:12px;border-radius:6px;width:80%;"></div>
          <div class="meta" style="background:#f8fafc;height:10px;border-radius:6px;width:40%;margin-top:8px;"></div>
        </div>
      </div>`;
    emptyEl.style.display = 'none';
  }

  function renderList(items){
    if (!items.length){
      listEl.innerHTML = '';
      emptyEl.style.display = 'block';
      return;
    }
    emptyEl.style.display = 'none';

    listEl.innerHTML = items.map(it => {
      const unreadClass = (it.id != null && unreadIds.has(String(it.id))) ? 'unread' : '';
      const badgeClass = it.type?.includes('cikis') ? 'badge-cikis'
                        : it.type?.includes('giris') ? 'badge-giris'
                        : (it.type === 'notif' && unreadClass ? 'badge-unread' : '');
      const badgeHtml = badgeClass ? `<span class="${badgeClass}">${badgeClass==='badge-unread'?'YENİ':it.type.toUpperCase()}</span>` : '';

      const text = displayMsg(it.msg);
      return `
        <div class="notif-item ${unreadClass}" role="listitem" data-id="${it.id ?? ''}">
          <div class="i">🔔</div>
          <div class="t">
            <div class="msg">${escapeHtml(text)}</div>
            <div class="meta">
              ${badgeHtml}
              <span>${escapeHtml(it.user || 'Sistem')}</span>
              <span>${formatTs(it.ts)}</span>
            </div>
          </div>
        </div>`;
    }).join('');
  }

  // item tıklanınca “okundu” işaretle + rozeti güncelle --------
  listEl.addEventListener('click', async (e) => {
    const row = e.target.closest('.notif-item');
    if (!row) return;
    const id = row.dataset.id;
    if (!id) return;                 // log satırı olabilir

    // UI'da okundu yap
    row.classList.remove('unread');
    unreadIds.delete(String(id));
    updateBadge(unreadIds.size);

    // (opsiyonel) backend'e bildir — varsa POST /api/Notification/mark-read
    try{
      if (ENDPOINT_MARK_READ){
        await apiFetch(ENDPOINT_MARK_READ, {
          method: 'POST',
          headers: {'Content-Type':'application/json'},
          body: JSON.stringify({ ids: [Number(id)] }),
          credentials: 'same-origin'
        });
      }
    }catch(err){ /* backend yoksa sessiz geç */ }
  });

  // periyodik ping: yeni bildirim var mı → rozeti sayı ile güncelle
  async function pingNotification(){
    try{
      const r = await apiFetch(ENDPOINT_NOTIF, { credentials: "same-origin" });
      if (!r.ok) return;
      const data = await r.json();
      const notifItems = normalizeNotificationList(data);
      computeUnread(notifItems); // unreadIds + rozet güncellenir
    }catch{}
  }

  // başlangıç
  setTimeout(() => { loadHistory().catch(()=>{}); }, 350);
  setInterval(pingNotification, 60000);
})();