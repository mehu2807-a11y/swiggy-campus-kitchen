/* ==========================================================================
   Swiggy Campus Kitchen (Mess++) — Multi-College Pincode Application Logic
   One Swiggy Store per College · Mapped by 6-digit Pincode
   Pure vanilla JavaScript | LocalStorage persistence | 3 Role Portals
   ========================================================================== */

(function () {
  "use strict";

  const STORAGE_KEY = "swiggy_campus_kitchen_state_v5";
  const SESSION_KEY = "swiggy_campus_kitchen_session_v5";
  const CART_KEY = "swiggy_campus_kitchen_cart_v5";
  const PIN_KEY = "swiggy_campus_kitchen_pincode_v5";

  const STATUS_FLOW = ["Reserved", "Confirmed", "Preparing", "Ready", "Collected", "Cancelled"];

  let state = loadState();
  let session = loadSession();
  let cart = loadCart();

  const initialPin = localStorage.getItem(PIN_KEY) || state.settings.defaultPincode || "382355";
  const initialStore = findStoreByPincode(initialPin);

  let ui = {
    view: "customer", // "customer" | "restaurant" | "admin"
    activePincode: initialPin,
    activeAddress: "",
    activeStoreId: initialStore ? initialStore.id : null,
    activeFilter: "all",
    searchQuery: "",
    sortBy: "popular",
    selectedPickupId: initialStore?.pickupPoints?.[0]?.id || "",
    activeAuthTab: "customer",
    custAuthMode: "login",
    restAuthMode: "login",
    restTab: "production",
    adminTab: "orders",
    adminStoreFilter: "all",
    adminMessStoreId: state.stores[0]?.id || "iitgn-382355",
    appliedCoupon: null,
    selectedPayMethod: "UPI (GPay / PhonePe)",
    lastTicketId: null,
    sim: {
      portions: 60,
      price: 59,
      payout: 47,
      tripCap: 60,
      tripCost: 180,
      staffCost: 120,
      varCost: 3,
      displaced: 0
    }
  };

  /* ------------------------------------------------------------------------
     Storage & Store-Mapping Helpers
     ------------------------------------------------------------------------ */
  function clone(obj) {
    return JSON.parse(JSON.stringify(obj));
  }

  function loadState() {
    try {
      const saved = localStorage.getItem(STORAGE_KEY);
      if (saved) {
        const parsed = JSON.parse(saved);
        if (parsed && Array.isArray(parsed.stores) && Array.isArray(parsed.menuItems) && Array.isArray(parsed.orders)) {
          return parsed;
        }
      }
    } catch (e) {
      console.warn("Could not load state:", e);
    }
    return clone(window.CAMPUS_SEED);
  }

  function saveState() {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
    } catch (e) {
      console.warn("Could not save state:", e);
    }
  }

  function loadSession() {
    try {
      const raw = localStorage.getItem(SESSION_KEY);
      return raw ? JSON.parse(raw) : null;
    } catch {
      return null;
    }
  }

  function saveSession(val) {
    session = val;
    if (val) localStorage.setItem(SESSION_KEY, JSON.stringify(val));
    else localStorage.removeItem(SESSION_KEY);
  }

  function loadCart() {
    try {
      const raw = localStorage.getItem(CART_KEY);
      return raw ? JSON.parse(raw) : {};
    } catch {
      return {};
    }
  }

  function saveCart() {
    localStorage.setItem(CART_KEY, JSON.stringify(cart));
  }

  function findStoreByPincode(pin) {
    const clean = String(pin || "").replace(/\D/g, "");
    if (clean.length !== 6) return null;
    return state.stores.find(s => s.status === "Active" && Array.isArray(s.pincodes) && s.pincodes.includes(clean)) || null;
  }

  function getStoreById(id) {
    return state.stores.find(s => s.id === id) || null;
  }

  function getActiveStore() {
    return ui.activeStoreId ? getStoreById(ui.activeStoreId) : null;
  }

  function isCheckoutWindowOpen(store = getActiveStore()) {
    if (!store) return false;
    return store.checkoutWindowOpen !== false;
  }

  function getPartnerStore() {
    if (session?.storeId) {
      const st = getStoreById(session.storeId);
      if (st) return st;
    }
    return getActiveStore() || state.stores[0];
  }

  /* Returns ONLY dishes available at the given college store, with store-scoped batch counts */
  function getStoreMenuItems(store) {
    if (!store) return [];
    const allowed = new Set(store.availableItemIds || []);
    return state.menuItems
      .filter(m => allowed.has(m.id))
      .map(m => ({
        ...m,
        batchBooked: Number((store.batchCounts && store.batchCounts[m.id]) ?? 0),
        batchMin: store.batchMin || m.batchMin || 30,
        batchCap: store.batchTripCap || m.batchCap || 60
      }));
  }

  function getSelectedPickup() {
    const store = getActiveStore();
    if (!store || !store.pickupPoints?.length) return null;
    return store.pickupPoints.find(p => p.id === ui.selectedPickupId) || store.pickupPoints[0];
  }

  function applyPincode(rawPin, addressOpt = "") {
    const pin = String(rawPin || "").replace(/\D/g, "");
    if (pin.length !== 6) {
      showToast("Please enter a valid 6-digit Indian pincode.", "error");
      return null;
    }
    ui.activePincode = pin;
    localStorage.setItem(PIN_KEY, pin);
    if (addressOpt !== undefined && addressOpt !== "") ui.activeAddress = addressOpt;

    const matched = findStoreByPincode(pin);
    if (matched) {
      const changedStore = ui.activeStoreId !== matched.id;
      ui.activeStoreId = matched.id;
      ui.selectedPickupId = matched.pickupPoints[0]?.id || "";

      // Enforce store-scoped catalog in cart (remove items unavailable at new pincode)
      const allowedIds = new Set(matched.availableItemIds || []);
      let removedCount = 0;
      Object.keys(cart).forEach(itemId => {
        if (!allowedIds.has(itemId)) {
          delete cart[itemId];
          removedCount++;
        }
      });
      if (removedCount > 0) {
        saveCart();
        showToast(`Switched to ${matched.shortName} — removed ${removedCount} item${removedCount > 1 ? "s" : ""} unavailable at ${pin}.`, "info");
      } else if (changedStore) {
        showToast(`Mapped to ${matched.collegeName} (${pin})`, "success");
      } else {
        showToast(`Confirmed store: ${matched.collegeName}`, "success");
      }
    } else {
      ui.activeStoreId = null;
      ui.selectedPickupId = "";
      if (Object.keys(cart).length > 0) {
        cart = {};
        saveCart();
      }
      showToast(`No Campus Kitchen store mapped to ${pin} yet.`, "error");
    }

    const topInp = $("#topPincodeInput");
    if (topInp) topInp.value = pin;
    const modInp = $("#modalPincodeInput");
    if (modInp) modInp.value = pin;
    renderAll();
    return matched;
  }

  /* ------------------------------------------------------------------------
     Utility Helpers
     ------------------------------------------------------------------------ */
  const $ = (sel, root = document) => root.querySelector(sel);
  const $$ = (sel, root = document) => Array.from(root.querySelectorAll(sel));

  function esc(str) {
    return String(str ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function fmtINR(n) {
    return "₹" + Number(n || 0).toLocaleString("en-IN");
  }

  function showToast(msg, type = "info") {
    const stack = $("#toastStack");
    stack.innerHTML = "";
    const el = document.createElement("div");
    el.className = `toast ${type}`;
    el.textContent = msg;
    stack.appendChild(el);
    setTimeout(() => {
      el.style.opacity = "0";
      el.style.transform = "translateY(-8px)";
      el.style.transition = "all 0.2s ease";
      setTimeout(() => el.remove(), 220);
    }, 3200);
  }

  function getStatusClass(st) {
    return "st-" + String(st || "reserved").toLowerCase();
  }

  function getCartCount() {
    return Object.values(cart).reduce((sum, q) => sum + Number(q || 0), 0);
  }

  function getCartSubtotal() {
    return Object.entries(cart).reduce((sum, [id, qty]) => {
      const item = state.menuItems.find(m => m.id === id);
      return sum + (item ? item.price * qty : 0);
    }, 0);
  }

  function generatePickupCode() {
    let code;
    do {
      code = "CK-" + Math.floor(1000 + Math.random() * 9000);
    } while (state.orders.some(o => o.id === code));
    return code;
  }

  function buildQrSvg(code) {
    const size = 11;
    let seed = 0;
    for (let i = 0; i < code.length; i++) seed = (seed * 31 + code.charCodeAt(i)) >>> 0;
    const cells = [];
    for (let r = 0; r < size; r++) {
      for (let c = 0; c < size; c++) {
        const isFinder = (r < 3 && c < 3) || (r < 3 && c >= size - 3) || (r >= size - 3 && c < 3);
        let fill = false;
        if (isFinder) {
          const lr = r < 3 ? r : r - (size - 3);
          const lc = c < 3 ? c : c - (size - 3);
          fill = lr === 0 || lr === 2 || lc === 0 || lc === 2 || (lr === 1 && lc === 1);
        } else {
          seed = (seed * 1664525 + 1013904223) >>> 0;
          fill = (seed & 0x7) < 4;
        }
        if (fill) {
          cells.push(`<rect x="${c * 10 + 5}" y="${r * 10 + 5}" width="9" height="9" rx="1.8" fill="#1F2433"/>`);
        }
      }
    }
    return `<svg viewBox="0 0 120 120" width="112" height="112" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Pickup code ${esc(code)}">${cells.join("")}</svg>`;
  }

  function getTodayLabel() {
    return new Date().toLocaleDateString("en-IN", { weekday: "short", day: "numeric", month: "short" }).toUpperCase();
  }

  /* ------------------------------------------------------------------------
     Countdown Timer
     ------------------------------------------------------------------------ */
  const cutoffTarget = Date.now() + (state.settings.cutoffHoursFromNow || 2.25) * 3600 * 1000;
  function updateCountdown() {
    const store = getActiveStore();
    const open = isCheckoutWindowOpen(store);
    const diff = Math.max(0, cutoffTarget - Date.now());
    const h = String(Math.floor(diff / 3600000)).padStart(2, "0");
    const m = String(Math.floor((diff % 3600000) / 60000)).padStart(2, "0");
    const s = String(Math.floor((diff % 60000) / 1000)).padStart(2, "0");
    const el = $("#cutoffCountdown");
    const cardTimer = $("#winCardCountdown");
    if (!open) {
      if (el) el.textContent = "Checkout Window Closed";
      if (cardTimer) cardTimer.textContent = `Opens ${store?.orderOpenTime || "11:00 AM"}`;
      return;
    }
    const text = diff > 0 ? `Closes in ${h}:${m}:${s}` : "Cutoff reached · Batch locked";
    if (el) el.textContent = text;
    if (cardTimer) cardTimer.textContent = text;
  }

  /* ------------------------------------------------------------------------
     View Switching & Header + Top Pincode Bar Rendering
     ------------------------------------------------------------------------ */
  function setView(viewName) {
    if (viewName === "admin" && (!session || session.role !== "admin")) {
      openAuthModal("admin");
      return;
    }
    if (viewName === "restaurant" && (!session || (session.role !== "restaurant" && session.role !== "admin"))) {
      openAuthModal("restaurant");
      return;
    }
    ui.view = viewName;
    $("#customerView").classList.toggle("hidden", viewName !== "customer");
    $("#restaurantView").classList.toggle("hidden", viewName !== "restaurant");
    $("#adminView").classList.toggle("hidden", viewName !== "admin");
    $("#pincodeBar").classList.toggle("hidden", viewName !== "customer");
    renderAll();
    window.scrollTo({ top: 0, behavior: "smooth" });
  }

  function renderHeader() {
    const store = getActiveStore();
    const winOpen = isCheckoutWindowOpen(store);
    const openLabel = store?.orderOpenTime || state.settings.orderOpenTime || "11:00 AM";
    const cutoffLabel = store ? store.cutoffTime : state.settings.cutoffTimeLabel;
    const pickupStart = store ? store.pickupWindow.split("–")[0].trim() : state.settings.pickupWindowLabel.split("–")[0].trim();

    $("#topOpenTimeText").textContent = openLabel;
    $("#topCutoffText").textContent = cutoffLabel;
    $("#topPickupText").textContent = pickupStart;
    $("#topWindowBadge").textContent = winOpen ? "Checkout Window Open:" : "Checkout Window Closed:";
    const topDot = $("#topWindowDot");
    if (topDot) topDot.style.background = winOpen ? "#34D399" : "#F87171";

    $("#selectedPincodeLabel").textContent = store ? `PIN ${ui.activePincode} · STORE` : `PIN ${ui.activePincode} · UNMAPPED`;
    $("#selectedPickupName").textContent = store ? store.collegeName : "Select campus";
    $("#topPincodeInput").value = ui.activePincode;

    const pinDot = $("#pinStatusDot");
    if (store) {
      const storeItems = getStoreMenuItems(store).filter(i => i.available);
      pinDot.classList.remove("unmapped");
      $("#pinStoreStatus").textContent = "ACTIVE COLLEGE STORE";
      $("#pinStoreTitle").textContent = `${store.collegeName} (${ui.activePincode})`;
      $("#pinStoreMeta").textContent = `· ${storeItems.length} item${storeItems.length === 1 ? "" : "s"} available · Partner: ${store.kitchenName}`;
      $("#activeKitchenName").textContent = `${store.kitchenName} (${store.shortName})`;
    } else {
      pinDot.classList.add("unmapped");
      $("#pinStoreStatus").textContent = "NOT SERVICEABLE YET";
      $("#pinStoreTitle").textContent = `Pincode ${ui.activePincode}`;
      $("#pinStoreMeta").textContent = "· No college store mapped to this pincode";
    }

    // Auth button & role banner
    const authLabel = $("#authBtnLabel");
    const banner = $("#roleBanner");
    if (!session) {
      authLabel.textContent = "Sign In";
      banner.classList.add("hidden");
    } else if (session.role === "customer") {
      authLabel.textContent = session.name.split(" ")[0];
      banner.classList.add("hidden");
    } else if (session.role === "restaurant") {
      const ps = getPartnerStore();
      authLabel.textContent = "Partner";
      banner.classList.remove("hidden");
      $("#roleBannerBadge").textContent = "RESTAURANT";
      $("#roleBannerText").textContent = `Signed in as ${session.name} · ${ps.shortName} (${ps.pincodes[0]})`;
      $("#roleSwitchViewBtn").textContent = ui.view === "restaurant" ? "View Student Store" : "Open Partner Portal";
    } else if (session.role === "admin") {
      authLabel.textContent = "Admin";
      banner.classList.remove("hidden");
      $("#roleBannerBadge").textContent = "ADMIN";
      $("#roleBannerText").textContent = `Signed in as ${session.name} (${session.phone})`;
      $("#roleSwitchViewBtn").textContent = ui.view === "admin" ? "View Student Store" : "Open Admin Console";
    }

    // Cart badges
    const count = getCartCount();
    const subtotal = getCartSubtotal();
    $("#cartCountBadge").textContent = count;
    $("#cartTotalLabel").textContent = count > 0 ? fmtINR(subtotal) : "Cart";

    const mBar = $("#mobileCartBar");
    if (count > 0 && ui.view === "customer" && store) {
      mBar.classList.remove("hidden");
      document.body.classList.add("has-cart");
      $("#mobileCartCount").textContent = `${count} item${count > 1 ? "s" : ""}`;
      $("#mobileCartTotal").textContent = fmtINR(subtotal);
    } else {
      mBar.classList.add("hidden");
      document.body.classList.remove("has-cart");
    }
  }

  /* ------------------------------------------------------------------------
     Customer View Rendering (Strictly Scoped to Active Pincode Store)
     ------------------------------------------------------------------------ */
  function renderHeroAndMess() {
    const store = getActiveStore();
    const unserv = $("#unserviceableSection");
    const serv = $("#serviceableContent");

    if (!store) {
      unserv.classList.remove("hidden");
      serv.classList.add("hidden");
      $("#unservTitle").textContent = `We aren't delivering to pincode ${ui.activePincode} yet`;
      $("#unservCampusChips").innerHTML = state.stores.filter(s => s.status === "Active").map(s =>
        `<button type="button" class="chip" data-switch-pin="${esc(s.pincodes[0])}">${esc(s.shortName)} (${esc(s.pincodes[0])})</button>`
      ).join("");
      return;
    }

    unserv.classList.add("hidden");
    serv.classList.remove("hidden");

    // Live Checkout / Ordering Time Window Card
    const winOpen = isCheckoutWindowOpen(store);
    const openTime = store.orderOpenTime || state.settings.orderOpenTime || "11:00 AM";
    const closeTime = store.cutoffTime || state.settings.cutoffTimeLabel || "3:00 PM";
    const cardEl = $("#checkoutWindowCard");
    if (cardEl) {
      cardEl.classList.toggle("closed", !winOpen);
      const pill = $("#winStatusPill");
      pill.className = `window-status-pill ${winOpen ? "open" : "closed"}`;
      $("#winStatusText").textContent = winOpen ? "CHECKOUT WINDOW OPEN" : "CHECKOUT WINDOW CLOSED";
      $("#winOrderRange").textContent = `${openTime} – ${closeTime}`;
      $("#winCutoffSingle").textContent = `${closeTime} Lock`;
      $("#winPickupRange").textContent = store.pickupWindow;
      $("#winNoteText").innerHTML = winOpen
        ? `Place your order &amp; check out before <strong>${esc(closeTime)}</strong> to join tonight's shared batch. Missed minimums auto-cancel &amp; reverse.`
        : `Ordering is currently locked for batch cooking. Next checkout window opens at <strong>${esc(openTime)}</strong>.`;
    }
    const closedBanner = $("#windowClosedBanner");
    if (closedBanner) {
      closedBanner.classList.toggle("hidden", winOpen);
      $("#windowClosedSub").textContent = `Ordering locked for tonight's ${store.pickupWindow} pickup batch. Next checkout window opens at ${openTime}.`;
    }
    updateCountdown();

    $("#messDateLabel").textContent = `${store.shortName.toUpperCase()} · ${getTodayLabel()}`;
    const chips = (store.messMenu || []).map(item =>
      item.keep
        ? `<span class="mess-chip">✓ ${esc(item.name)}</span>`
        : `<span class="mess-chip replace">✕ ${esc(item.name)}</span>`
    );
    const storeItems = getStoreMenuItems(store);
    const cheapest = storeItems.length ? Math.min(...storeItems.map(i => i.price)) : 59;
    chips.push(`<a href="#menuSection" class="mess-chip upgrade-pill">+ Upgrade from ${fmtINR(cheapest)}</a>`);
    $("#heroMessChips").innerHTML = chips.join("");

    // Live batch progress anchored to flagship dish available at this college store
    const heroItem = storeItems[0];
    const booked = heroItem ? heroItem.batchBooked : 0;
    const cap = store.batchTripCap || 60;
    const min = store.batchMin || 30;
    const pct = Math.min(100, Math.round((booked / cap) * 100));
    const minPct = Math.min(95, Math.round((min / cap) * 100));

    $("#heroBatchCount").textContent = `${booked} / ${cap}`;
    $("#heroBatchBar").style.width = `${pct}%`;
    const marker = $(".batch-min-marker");
    if (marker) marker.style.left = `${minPct}%`;
    $("#heroBatchStatus").textContent = booked >= min
      ? "✓ Minimum met — cooking guaranteed"
      : `${min - booked} more needed to confirm batch`;
    $("#heroBatchStatus").className = booked >= min ? "text-success" : "text-orange";
    $("#heroSpotsLeft").textContent = booked >= cap ? "Trip 2 open" : `${cap - booked} spots left`;
    $("#ribbonPortions").textContent = storeItems.reduce((s, i) => s + i.batchBooked, 0);

    // Reorder strip (only if that past item is available at this store!)
    const allowed = new Set(store.availableItemIds || []);
    const lastOrder = state.orders.find(o => o.storeId === store.id && o.status !== "Cancelled");
    const reorderSec = $("#reorderSection");
    if (lastOrder && lastOrder.items?.[0] && allowed.has(lastOrder.items[0].id)) {
      const first = lastOrder.items[0];
      reorderSec.classList.remove("hidden");
      $("#reorderTitle").textContent = `Popular at ${store.shortName}: ${first.name} (${first.qty}×)`;
      $("#reorderMeta").textContent = `${lastOrder.pickupName} · ${fmtINR(first.price * first.qty)}`;
      $("#reorderBtn").onclick = () => {
        updateCartQty(first.id, 1);
        openCart();
      };
    } else {
      reorderSec.classList.add("hidden");
    }
  }

  function getFilteredDishes() {
    const store = getActiveStore();
    if (!store) return [];
    let list = getStoreMenuItems(store);
    if (ui.activeFilter !== "all") {
      list = list.filter(d => Array.isArray(d.category) && d.category.includes(ui.activeFilter));
    }
    if (ui.searchQuery.trim()) {
      const q = ui.searchQuery.trim().toLowerCase();
      list = list.filter(d =>
        d.name.toLowerCase().includes(q) ||
        d.desc.toLowerCase().includes(q) ||
        d.ingredients.toLowerCase().includes(q)
      );
    }
    switch (ui.sortBy) {
      case "price-asc": list.sort((a, b) => a.price - b.price); break;
      case "price-desc": list.sort((a, b) => b.price - a.price); break;
      case "rating": list.sort((a, b) => b.rating - a.rating); break;
      default: list.sort((a, b) => b.batchBooked - a.batchBooked);
    }
    return list;
  }

  function renderMenuGrid() {
    const grid = $("#menuGrid");
    const empty = $("#menuEmptyState");
    const dishes = getFilteredDishes();

    if (!dishes.length) {
      grid.innerHTML = "";
      empty.classList.remove("hidden");
      return;
    }
    empty.classList.add("hidden");

    const winOpen = isCheckoutWindowOpen(getActiveStore());
    grid.innerHTML = dishes.map(d => {
      const qty = cart[d.id] || 0;
      const pct = Math.min(100, Math.round((d.batchBooked / d.batchCap) * 100));
      const met = d.batchBooked >= d.batchMin;
      return `
        <article class="dish-card ${d.available ? "" : "sold-out"}">
          <div class="dish-media" data-dish-detail="${esc(d.id)}">
            <img src="${esc(d.image)}" alt="${esc(d.name)}" loading="lazy" />
            ${d.tag ? `<span class="dish-tag-float ${d.tagHot ? "hot" : ""}">${esc(d.tag)}</span>` : ""}
            <span class="dish-portion-float">${esc(d.portion)}</span>
          </div>
          <div class="dish-body">
            <div class="dish-top-meta">
              <div class="dish-title-row">
                <span class="veg-mark" title="Pure Vegetarian"><span></span></span>
                <h3 class="dish-name" data-dish-detail="${esc(d.id)}">${esc(d.name)}</h3>
              </div>
              <span class="rating-badge">★ ${Number(d.rating).toFixed(1)}</span>
            </div>
            <p class="dish-desc">${esc(d.desc)}</p>
            <div class="dish-batch-mini">
              <div class="mini-track">
                <div class="mini-fill ${met ? "met" : ""}" style="width:${pct}%"></div>
              </div>
              <div class="mini-label">
                <span>${met ? `✓ Batch confirmed (${d.batchBooked}/${d.batchCap})` : `${d.batchBooked}/${d.batchMin} to confirm`}</span>
                <span>${esc(d.protein)} protein</span>
              </div>
            </div>
            <div class="dish-footer">
              <div class="dish-price-group">
                <span class="dish-price">${fmtINR(d.price)}</span>
                <span class="dish-strike">vs ${fmtINR(d.regularPrice)} meal</span>
              </div>
              ${!d.available
                ? `<span class="status-pill st-cancelled">Sold Out</span>`
                : !winOpen
                  ? `<button class="btn-window-closed" type="button" disabled title="Checkout window is closed">Window Closed</button>`
                  : qty === 0
                    ? `<button class="btn-add-dish" type="button" data-add-dish="${esc(d.id)}">ADD +</button>`
                    : `<div class="qty-stepper">
                        <button class="qty-btn" type="button" data-dec-dish="${esc(d.id)}" aria-label="Decrease quantity">−</button>
                        <span class="qty-val">${qty}</span>
                        <button class="qty-btn" type="button" data-inc-dish="${esc(d.id)}" aria-label="Increase quantity">+</button>
                      </div>`
              }
            </div>
          </div>
        </article>
      `;
    }).join("");
  }

  function renderPickupPreview() {
    const el = $("#pickupPointsPreview");
    const store = getActiveStore();
    if (!el || !store) return;
    el.innerHTML = (store.pickupPoints || []).map(p => `
      <div class="pickup-chip-card ${p.id === ui.selectedPickupId ? "active" : ""}" data-select-pickup="${esc(p.id)}">
        <strong>${esc(p.name)}</strong>
        <span>${esc(p.window)} · ${esc(p.staff)}</span>
      </div>
    `).join("");
  }

  /* ------------------------------------------------------------------------
     Cart Drawer & Checkout (Strictly Scoped to Active Store)
     ------------------------------------------------------------------------ */
  const COUPONS = {
    CAMPUS10: { code: "CAMPUS10", discount: 10, min: 59, label: "₹10 off orders ₹59+" },
    FIRSTBITE: { code: "FIRSTBITE", discount: 15, min: 85, label: "₹15 off orders ₹85+" }
  };

  function getCouponDiscount(subtotal) {
    if (!ui.appliedCoupon) return 0;
    const rule = COUPONS[ui.appliedCoupon];
    if (!rule || subtotal < rule.min) return 0;
    return rule.discount;
  }

  function updateCartQty(dishId, delta) {
    const store = getActiveStore();
    if (!store || !store.availableItemIds.includes(dishId)) {
      showToast("This item is not available at your selected pincode.", "error");
      return;
    }
    if (delta > 0 && !isCheckoutWindowOpen(store)) {
      showToast(`Checkout window is closed — opens at ${store.orderOpenTime || "11:00 AM"}.`, "error");
      return;
    }
    const dish = state.menuItems.find(m => m.id === dishId);
    if (!dish || !dish.available) return;
    const next = Math.max(0, (cart[dishId] || 0) + delta);
    if (next === 0) delete cart[dishId];
    else cart[dishId] = Math.min(next, 10);
    saveCart();
    renderHeader();
    renderMenuGrid();
    renderCartDrawer();
    if (!$("#checkoutModal").classList.contains("hidden")) {
      if (getCartCount() === 0) {
        closeCheckoutModal();
      } else {
        renderCheckoutModal();
      }
    }
    if (delta > 0 && next === 1) {
      showToast(`Added ${dish.name} (${store.shortName})`, "success");
    }
  }

  function openCart() {
    $("#cartBackdrop").classList.remove("hidden");
    $("#cartDrawer").classList.remove("hidden");
    renderCartDrawer();
  }

  function closeCart() {
    $("#cartBackdrop").classList.add("hidden");
    $("#cartDrawer").classList.add("hidden");
  }

  function renderCartDrawer() {
    const body = $("#cartDrawerBody");
    const footer = $("#cartDrawerFooter");
    const stickyCta = $("#cartStickyCta");
    const store = getActiveStore();
    const pickup = getSelectedPickup();

    $("#cartDrawerPickup").textContent = store && pickup
      ? `${store.shortName} (${ui.activePincode}) · ${pickup.name}`
      : "Select a serviceable campus pincode";

    const entries = Object.entries(cart).filter(([, q]) => q > 0);
    if (!entries.length || !store) {
      body.innerHTML = `
        <div class="cart-empty">
          <div class="cart-empty-icon">
            <svg viewBox="0 0 24 24" width="30" height="30" fill="none" stroke="currentColor" stroke-width="2"><path d="M6 2L3 6v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2V6l-3-4z"/><line x1="3" y1="6" x2="21" y2="6"/><path d="M16 10a4 4 0 0 1-8 0"/></svg>
          </div>
          <h4>${store ? "Your plate is still waiting" : "No store at this pincode yet"}</h4>
          <p class="muted">${store ? `Add a hot side from ${esc(store.kitchenName)} to upgrade tonight's mess dinner.` : "Switch to a live college pincode to view available dishes."}</p>
          <button class="btn-primary btn-sm" type="button" id="emptyCartBrowseBtn">${store ? "Browse Tonight's Sides" : "Change Pincode"}</button>
        </div>`;
      footer.classList.add("hidden");
      if (stickyCta) stickyCta.classList.add("hidden");
      const btn = $("#emptyCartBrowseBtn");
      if (btn) btn.onclick = () => { closeCart(); if (store) location.hash = "#menuSection"; else openPickupModal(); };
      return;
    }

    const subtotal = getCartSubtotal();
    const totalFullMealValue = entries.reduce((sum, [id, q]) => {
      const d = state.menuItems.find(m => m.id === id);
      return sum + (d ? d.regularPrice * q : 0);
    }, 0);
    const saved = Math.max(0, totalFullMealValue - subtotal);

    const itemsHtml = entries.map(([id, qty]) => {
      const d = state.menuItems.find(m => m.id === id);
      if (!d) return "";
      return `
        <div class="cart-item">
          <img src="${esc(d.image)}" alt="${esc(d.name)}" />
          <div class="cart-item-info">
            <div class="cart-item-name">${esc(d.name)}</div>
            <div class="cart-item-meta">${esc(d.portion)} · ${fmtINR(d.price)} each</div>
          </div>
          <div class="qty-stepper" style="transform:scale(0.88); transform-origin:right;">
            <button class="qty-btn" type="button" data-dec-dish="${esc(d.id)}">−</button>
            <span class="qty-val">${qty}</span>
            <button class="qty-btn" type="button" data-inc-dish="${esc(d.id)}">+</button>
          </div>
          <div class="cart-item-price">${fmtINR(d.price * qty)}</div>
        </div>
      `;
    }).join("");

    // Upsell suggestions strictly from active store's available items!
    const suggestions = getStoreMenuItems(store)
      .filter(d => d.available && !cart[d.id] && d.price <= 45)
      .slice(0, 2);
    const upsellHtml = suggestions.length ? `
      <div class="upsell-box">
        <div class="upsell-title">COMPLETE YOUR PLATE AT ${esc(store.shortName.toUpperCase())}</div>
        ${suggestions.map(s => `
          <div class="upsell-item">
            <div>
              <strong>${esc(s.name)}</strong>
              <span>${esc(s.portion)} · ${fmtINR(s.price)}</span>
            </div>
            <button class="btn-ghost-orange btn-sm" type="button" data-add-dish="${esc(s.id)}">+ Add</button>
          </div>
        `).join("")}
      </div>
    ` : "";

    body.innerHTML = itemsHtml + upsellHtml;
    footer.classList.remove("hidden");
    if (stickyCta) stickyCta.classList.remove("hidden");

    const discount = getCouponDiscount(subtotal);
    const payable = Math.max(0, subtotal - discount);

    $("#cartBillSummary").innerHTML = `
      <div class="bill-row"><span>Campus Store</span><span><strong>${esc(store.shortName)} (${esc(ui.activePincode)})</strong></span></div>
      <div class="bill-row"><span>Item total</span><span>${fmtINR(subtotal)}</span></div>
      <div class="bill-row"><span>Shared campus drop (${esc(store.pickupWindow.split("–")[0].trim())})</span><span class="text-success"><strong>FREE</strong></span></div>
      ${discount > 0 ? `<div class="bill-row"><span>Coupon (${esc(ui.appliedCoupon)})</span><span class="text-success">−${fmtINR(discount)}</span></div>` : ""}
      <div class="bill-row"><span>Est. savings vs full delivery</span><span class="text-success">−${fmtINR(saved + discount)}</span></div>
      <div class="bill-row total"><span>To Pay</span><span>${fmtINR(payable)}</span></div>
    `;
    $("#proceedCheckoutText").textContent = `Proceed to Checkout · ${fmtINR(payable)}`;
  }

  /* ------------------------------------------------------------------------
     Dedicated Student Checkout Window
     ------------------------------------------------------------------------ */
  function openCheckoutModal() {
    const store = getActiveStore();
    if (!store || getCartCount() === 0) {
      showToast("Add a side to your cart first.", "info");
      return;
    }
    if (!isCheckoutWindowOpen(store)) {
      showToast(`Checkout window is closed — opens at ${store.orderOpenTime || "11:00 AM"}.`, "error");
      return;
    }
    closeCart();
    $("#checkoutModal").classList.remove("hidden");
    if (session && session.role === "customer") {
      if (!$("#checkoutName").value) $("#checkoutName").value = session.name || "";
      if (!$("#checkoutPhone").value) $("#checkoutPhone").value = session.phone || "";
      if (!$("#checkoutRoom").value) $("#checkoutRoom").value = session.room || "";
    }
    renderCheckoutModal();
  }

  function closeCheckoutModal() {
    $("#checkoutModal").classList.add("hidden");
  }

  function renderPayDetailBox() {
    const box = $("#chkPayDetailBox");
    if (!box) return;
    const m = ui.selectedPayMethod;
    if (m === "UPI (GPay / PhonePe)") {
      box.innerHTML = `
        <label for="upiIdInput" style="font-size:0.74rem;font-weight:700;color:var(--text-2);display:block;margin-bottom:4px;">UPI ID (Demo — optional)</label>
        <input type="text" id="upiIdInput" placeholder="yourname@okaxis" />
        <div class="upi-quick-chips">
          <button type="button" class="chip" data-upi-app="GPay">GPay</button>
          <button type="button" class="chip" data-upi-app="PhonePe">PhonePe</button>
          <button type="button" class="chip" data-upi-app="Paytm">Paytm</button>
        </div>
      `;
      $$("[data-upi-app]").forEach(btn => {
        btn.onclick = () => {
          $("#upiIdInput").value = `student@${btn.dataset.upiApp.toLowerCase()}`;
          showToast(`Selected ${btn.dataset.upiApp} (demo)`, "info");
        };
      });
    } else if (m === "Campus Wallet") {
      box.innerHTML = `<div style="font-size:0.84rem;"><strong>Demo Campus Wallet Selected</strong><div class="muted" style="font-size:0.78rem;margin-top:3px;">Simulated balance: <strong>₹250</strong>. Instant zero-fee reversal if the dinner batch misses its minimum.</div></div>`;
    } else if (m === "Card (Demo)") {
      box.innerHTML = `
        <div class="field-row">
          <div class="field" style="margin-bottom:0;"><label>Card Number (Demo)</label><input type="text" placeholder="4111 •••• •••• 1111" maxlength="19" /></div>
          <div class="field" style="margin-bottom:0;"><label>Expiry / CVV</label><input type="text" placeholder="12/28 · 123" maxlength="12" /></div>
        </div>
        <div class="muted" style="font-size:0.72rem;margin-top:6px;">Do not enter real card details — prototype demo only.</div>
      `;
    } else {
      box.innerHTML = `<div style="font-size:0.84rem;"><strong>Pay at Pickup Desk</strong><div class="muted" style="font-size:0.78rem;margin-top:3px;">Reserve now with ₹0 upfront. Scan the desk QR or pay cash when collecting your <code>CK-XXXX</code> pass.</div></div>`;
    }
  }

  function renderCheckoutModal() {
    const store = getActiveStore();
    if (!store) return;
    const entries = Object.entries(cart).filter(([, q]) => q > 0);
    const subtotal = getCartSubtotal();
    const discount = getCouponDiscount(subtotal);
    const payable = Math.max(0, subtotal - discount);
    const totalFullMealValue = entries.reduce((sum, [id, q]) => {
      const d = state.menuItems.find(m => m.id === id);
      return sum + (d ? d.regularPrice * q : 0);
    }, 0);
    const saved = Math.max(0, totalFullMealValue - subtotal);

    $("#chkHeaderStore").textContent = `${store.shortName.toUpperCase()} (${ui.activePincode})`;
    $("#chkKitchenTag").textContent = store.kitchenName;
    $("#chkPickupWindow").textContent = `Pickup ${store.pickupWindow}`;

    // Pickup desk radio cards
    const pGrid = $("#checkoutPickupCards");
    pGrid.innerHTML = store.pickupPoints.map(p => `
      <button type="button" class="chk-pickup-opt ${p.id === ui.selectedPickupId ? "active" : ""}" data-chk-pickup="${esc(p.id)}">
        <strong>${esc(p.name)}</strong>
        <span>${esc(p.window)}</span>
      </button>
    `).join("");
    $$("[data-chk-pickup]").forEach(btn => {
      btn.onclick = () => {
        ui.selectedPickupId = btn.dataset.chkPickup;
        renderHeader();
        renderPickupPreview();
        renderCheckoutModal();
      };
    });

    // Coupon feedback status
    const fb = $("#couponFeedback");
    if (ui.appliedCoupon && COUPONS[ui.appliedCoupon]) {
      const rule = COUPONS[ui.appliedCoupon];
      if (subtotal >= rule.min) {
        fb.className = "coupon-feedback ok";
        fb.innerHTML = `✓ <strong>${esc(rule.code)}</strong> applied — saving ${fmtINR(rule.discount)}! <button type="button" id="removeCouponBtn" style="border:none;background:none;color:inherit;text-decoration:underline;cursor:pointer;font-weight:800;margin-left:6px;">Remove</button>`;
        $("#removeCouponBtn").onclick = () => { ui.appliedCoupon = null; $("#couponInput").value = ""; renderCheckoutModal(); renderCartDrawer(); };
      } else {
        fb.className = "coupon-feedback err";
        fb.textContent = `Add ${fmtINR(rule.min - subtotal)} more to unlock ${rule.code}.`;
      }
      fb.classList.remove("hidden");
    } else {
      fb.classList.add("hidden");
    }

    // Items list with inline steppers
    $("#chkItemsList").innerHTML = entries.map(([id, qty]) => {
      const d = state.menuItems.find(m => m.id === id);
      if (!d) return "";
      return `
        <div class="chk-item-row">
          <img src="${esc(d.image)}" alt="${esc(d.name)}" />
          <div class="chk-item-info">
            <strong>${esc(d.name)}</strong>
            <span>${esc(d.portion)} · ${fmtINR(d.price)} ea</span>
          </div>
          <div class="qty-stepper" style="transform:scale(0.84);transform-origin:right;">
            <button class="qty-btn" type="button" data-dec-dish="${esc(d.id)}">−</button>
            <span class="qty-val">${qty}</span>
            <button class="qty-btn" type="button" data-inc-dish="${esc(d.id)}">+</button>
          </div>
          <strong style="font-size:0.86rem;min-width:42px;text-align:right;">${fmtINR(d.price * qty)}</strong>
        </div>
      `;
    }).join("");

    const portionCount = entries.reduce((s, [, q]) => s + q, 0);
    // Bill summary
    $("#chkBillSummary").innerHTML = `
      <div class="bill-row"><span>Item total (${portionCount} portion${portionCount === 1 ? "" : "s"})</span><span>${fmtINR(subtotal)}</span></div>
      <div class="bill-row"><span>Shared campus drop</span><span class="text-success"><strong>FREE</strong></span></div>
      <div class="bill-row"><span>Insulated packaging</span><span>Included</span></div>
      ${discount > 0 ? `<div class="bill-row"><span>Coupon (${esc(ui.appliedCoupon)})</span><span class="text-success"><strong>−${fmtINR(discount)}</strong></span></div>` : ""}
      <div class="bill-row"><span>Est. savings vs full meal</span><span class="text-success">−${fmtINR(saved + discount)}</span></div>
      <div class="bill-row total"><span>Total Payable</span><span>${fmtINR(payable)}</span></div>
    `;
    $("#placeOrderText").textContent = `Place Demo Order · ${fmtINR(payable)}`;
    renderPayDetailBox();
  }

  function applyCouponCode(rawCode) {
    const code = String(rawCode || "").trim().toUpperCase();
    const subtotal = getCartSubtotal();
    const rule = COUPONS[code];
    if (!rule) {
      showToast(`Invalid coupon code "${code}". Try CAMPUS10 or FIRSTBITE.`, "error");
      return;
    }
    if (subtotal < rule.min) {
      showToast(`${code} needs a minimum cart of ${fmtINR(rule.min)}.`, "error");
      return;
    }
    ui.appliedCoupon = code;
    $("#couponInput").value = code;
    showToast(`Applied ${code} — ${fmtINR(rule.discount)} off!`, "success");
    renderCheckoutModal();
    renderCartDrawer();
  }

  function placeOrder() {
    const store = getActiveStore();
    if (!store) return;
    if (!isCheckoutWindowOpen(store)) {
      showToast(`Checkout window is closed — batch locked for pickup.`, "error");
      return;
    }
    const entries = Object.entries(cart).filter(([, q]) => q > 0);
    if (!entries.length) return;

    const name = ($("#checkoutName").value || "").trim() || "Campus Student";
    const phone = ($("#checkoutPhone").value || "").trim().replace(/\D/g, "");
    if (phone.length < 10) {
      showToast("Please enter a valid 10-digit mobile number for your pickup pass.", "error");
      $("#checkoutPhone").focus();
      return;
    }
    const pickup = getSelectedPickup() || store.pickupPoints[0];
    const room = ($("#checkoutRoom").value || "").trim() || "—";
    const note = ($("#checkoutNote").value || "").trim();
    const payMethod = ui.selectedPayMethod || "UPI (GPay / PhonePe)";

    if (!store.batchCounts) store.batchCounts = {};
    const orderItems = entries.map(([id, qty]) => {
      const d = state.menuItems.find(m => m.id === id);
      store.batchCounts[id] = Number(store.batchCounts[id] || 0) + qty;
      return { id, name: d ? d.name : id, qty, price: d ? d.price : 0 };
    });

    const subtotal = orderItems.reduce((s, i) => s + i.qty * i.price, 0);
    const discount = getCouponDiscount(subtotal);
    const total = Math.max(0, subtotal - discount);
    const code = generatePickupCode();

    const order = {
      id: code,
      storeId: store.id,
      pincode: ui.activePincode,
      customerName: name,
      customerPhone: phone,
      pickupId: pickup.id,
      pickupName: pickup.name,
      room,
      note,
      couponCode: discount > 0 ? ui.appliedCoupon : null,
      discount,
      items: orderItems,
      total,
      paymentMethod: payMethod,
      paymentStatus: payMethod === "Pay at Pickup" ? "Pending Pickup" : "Simulated Paid",
      status: "Reserved",
      createdAt: new Date().toISOString(),
      collectedAt: null
    };

    state.orders.unshift(order);
    saveState();

    cart = {};
    ui.appliedCoupon = null;
    saveCart();
    ui.selectedPickupId = pickup.id;
    ui.lastTicketId = code;

    closeCheckoutModal();
    closeCart();
    renderAll();
    showToast(`Order placed at ${store.shortName}! Code: ${code}`, "success");
    openTicketModal(code);
  }

  /* ------------------------------------------------------------------------
     Dish Detail Modal
     ------------------------------------------------------------------------ */
  function openDishModal(dishId) {
    const store = getActiveStore();
    const d = getStoreMenuItems(store).find(m => m.id === dishId);
    if (!d) return;
    const qty = cart[d.id] || 0;
    $("#dishModalBody").innerHTML = `
      <div class="dish-modal-hero">
        <img src="${esc(d.image)}" alt="${esc(d.name)}" />
        ${d.tag ? `<span class="dish-tag-float ${d.tagHot ? "hot" : ""}">${esc(d.tag)}</span>` : ""}
      </div>
      <div class="dish-modal-content">
        <div class="dish-top-meta">
          <div class="dish-title-row">
            <span class="veg-mark"><span></span></span>
            <h2 style="margin:0;font-size:1.38rem;">${esc(d.name)}</h2>
          </div>
          <span class="rating-badge">★ ${Number(d.rating).toFixed(1)} (${d.reviews})</span>
        </div>
        <div style="font-size:0.78rem;color:var(--orange);font-weight:700;margin-bottom:6px;">
          Available at ${esc(store.collegeName)} (${esc(ui.activePincode)}) · ${esc(store.kitchenName)}
        </div>
        <p class="muted" style="margin:4px 0 12px;">${esc(d.desc)}</p>
        <div class="dish-modal-meta-grid">
          <div class="meta-tile"><span>Portion</span><strong>${esc(d.portion)}</strong></div>
          <div class="meta-tile"><span>Protein</span><strong>${esc(d.protein)}</strong></div>
          <div class="meta-tile"><span>Energy</span><strong>${esc(d.calories)}</strong></div>
        </div>
        <p style="font-size:0.82rem;margin:8px 0;"><strong>Ingredients:</strong> ${esc(d.ingredients)}</p>
        <p style="font-size:0.82rem;margin:4px 0 14px;"><strong>Allergens:</strong> ${esc(d.allergens)}</p>
        <div style="display:flex;align-items:center;justify-content:space-between;gap:12px;padding-top:14px;border-top:1px solid var(--border);">
          <div>
            <div style="font-size:1.45rem;font-weight:800;">${fmtINR(d.price)}</div>
            <div style="font-size:0.74rem;color:var(--green-dark);font-weight:700;">Auto-reversed if batch misses ${d.batchMin}</div>
          </div>
          ${!d.available
            ? `<span class="status-pill st-cancelled">Sold Out</span>`
            : !isCheckoutWindowOpen(store)
              ? `<button class="btn-window-closed" type="button" disabled>Checkout Window Closed</button>`
              : `<button class="btn-primary" type="button" id="modalAddBtn">${qty > 0 ? `Add Another (${qty} in cart)` : `Reserve Side · ${fmtINR(d.price)}`}</button>`
          }
        </div>
      </div>
    `;
    $("#dishModal").classList.remove("hidden");
    const addBtn = $("#modalAddBtn");
    if (addBtn) {
      addBtn.onclick = () => {
        updateCartQty(d.id, 1);
        $("#dishModal").classList.add("hidden");
        openCart();
      };
    }
  }

  /* ------------------------------------------------------------------------
     Order Tracking & Pickup Ticket Modal
     ------------------------------------------------------------------------ */
  function openTicketModal(initialCode = null) {
    const codeToShow = initialCode || ui.lastTicketId || state.orders[0]?.id;
    $("#ticketModal").classList.remove("hidden");
    renderTicketModal(codeToShow);
  }

  function renderTicketModal(code) {
    const order = state.orders.find(o => o.id.toUpperCase() === String(code || "").trim().toUpperCase());
    const lookupBar = `
      <h2 style="margin:0 0 4px;">Track &amp; Pickup Pass</h2>
      <p class="muted" style="margin:0 0 12px;">Enter your <code>CK-XXXX</code> code (try <code>${esc(state.orders[0]?.id || "CK-4821")}</code>).</p>
      <div class="ticket-lookup-row">
        <input type="text" id="ticketLookupInput" value="${esc(code || "")}" placeholder="CK-4821" />
        <button class="btn-primary btn-sm" type="button" id="ticketLookupBtn">Find</button>
      </div>
    `;

    if (!order) {
      $("#ticketModalBody").innerHTML = lookupBar + `<div class="alert-error">No reservation found with that pickup code. Check the code and try again.</div>`;
      bindTicketLookup();
      return;
    }

    const orderStore = getStoreById(order.storeId);
    const stages = ["Reserved", "Confirmed", "Preparing", "Ready", "Collected"];
    const currIdx = stages.indexOf(order.status);
    const isCancelled = order.status === "Cancelled";
    const trackerHtml = isCancelled
      ? `<div class="alert-error" style="text-align:center;"><strong>Batch / Order Cancelled</strong> · Payment Status: ${esc(order.paymentStatus)}</div>`
      : `<div class="tracker-steps">
          ${stages.map((st, idx) => {
            const cls = idx < currIdx ? "done" : idx === currIdx ? "current" : "";
            return `<div class="track-node ${cls}">
              <div class="track-dot">${idx < currIdx ? "✓" : idx + 1}</div>
              <span>${st}</span>
            </div>`;
          }).join("")}
        </div>`;

    const myRecent = state.orders.slice(0, 4).map(o =>
      `<button type="button" class="chip" data-ticket-pick="${esc(o.id)}" style="font-size:0.75rem;padding:5px 10px;">${esc(o.id)} (${esc(o.status)})</button>`
    ).join("");

    $("#ticketModalBody").innerHTML = `
      ${lookupBar}
      <div class="ticket-pass">
        <span class="status-pill ${getStatusClass(order.status)}">${esc(order.status.toUpperCase())}</span>
        <div class="ticket-code-big">${esc(order.id)}</div>
        <div class="qr-wrap">${buildQrSvg(order.id)}</div>
        <div style="font-weight:700;font-size:0.9rem;">${esc(orderStore?.shortName || "Campus")} (${esc(order.pincode || "")}) · ${esc(order.pickupName)}</div>
        <div class="muted" style="font-size:0.8rem;">${esc(order.customerName)} · Room ${esc(order.room)} · Payment: <strong>${esc(order.paymentStatus)}</strong></div>
      </div>
      ${trackerHtml}
      <div class="bill-summary" style="margin-top:12px;">
        ${order.items.map(i => `<div class="bill-row"><span>${i.qty}× ${esc(i.name)}</span><span>${fmtINR(i.qty * i.price)}</span></div>`).join("")}
        ${order.discount > 0 ? `<div class="bill-row"><span>Coupon (${esc(order.couponCode || "PROMO")})</span><span class="text-success">−${fmtINR(order.discount)}</span></div>` : ""}
        <div class="bill-row total"><span>Total (${esc(order.paymentMethod)})</span><span>${fmtINR(order.total)}</span></div>
      </div>
      ${order.status === "Reserved" ? `<button class="btn-outline-danger btn-block btn-sm" type="button" id="cancelMyOrderBtn">Cancel Reservation (Before Cutoff)</button>` : ""}
      <div style="margin-top:14px;">
        <div style="font-size:0.72rem;font-weight:800;color:var(--muted);margin-bottom:6px;">RECENT DEMO PASSES</div>
        <div style="display:flex;gap:6px;flex-wrap:wrap;">${myRecent}</div>
      </div>
    `;

    bindTicketLookup();
    $$("[data-ticket-pick]").forEach(b => b.onclick = () => renderTicketModal(b.dataset.ticketPick));
    const cancelBtn = $("#cancelMyOrderBtn");
    if (cancelBtn) {
      cancelBtn.onclick = () => {
        order.status = "Cancelled";
        order.paymentStatus = order.paymentMethod === "Pay at Pickup" ? "No Charge" : "Refund Initiated (Demo)";
        saveState();
        renderAll();
        renderTicketModal(order.id);
        showToast(`Order ${order.id} cancelled — payment reversal initiated.`, "info");
      };
    }
  }

  function bindTicketLookup() {
    const btn = $("#ticketLookupBtn");
    const inp = $("#ticketLookupInput");
    if (btn && inp) {
      const go = () => renderTicketModal(inp.value);
      btn.onclick = go;
      inp.onkeydown = e => { if (e.key === "Enter") go(); };
    }
  }

  /* ------------------------------------------------------------------------
     Campus Store & Pincode Finder Modal
     ------------------------------------------------------------------------ */
  function openPickupModal() {
    $("#pickupModal").classList.remove("hidden");
    renderCampusFinderModal();
  }

  function renderCampusFinderModal(statusHtml = "") {
    $("#modalAddressInput").value = ui.activeAddress;
    $("#modalPincodeInput").value = ui.activePincode;
    $("#modalPinResult").innerHTML = statusHtml;

    $("#campusStoresList").innerHTML = state.stores.filter(s => s.status === "Active").map(s => {
      const isCur = s.id === ui.activeStoreId;
      const count = getStoreMenuItems(s).filter(i => i.available).length;
      return `
        <button type="button" class="pickup-opt-btn ${isCur ? "active" : ""}" data-choose-store-pin="${esc(s.pincodes[0])}">
          <div>
            <strong style="display:block;">${esc(s.collegeName)} <span class="store-pin-chip">${esc(s.pincodes.join(", "))}</span></strong>
            <span class="muted" style="font-size:0.78rem;">Partner: ${esc(s.kitchenName)} · ${count} item${count === 1 ? "" : "s"} live · Pickup ${esc(s.pickupWindow)}</span>
          </div>
          <span style="color:var(--orange);font-weight:800;font-size:0.82rem;">${isCur ? "Active" : "Switch"}</span>
        </button>
      `;
    }).join("");

    const store = getActiveStore();
    const pickSec = $("#modalPickupSection");
    if (store) {
      pickSec.classList.remove("hidden");
      $("#modalPickupStoreName").textContent = store.shortName.toUpperCase();
      $("#pickupOptionsList").innerHTML = store.pickupPoints.map(p => `
        <button type="button" class="pickup-opt-btn ${p.id === ui.selectedPickupId ? "active" : ""}" data-pick-modal="${esc(p.id)}">
          <div>
            <strong style="display:block;">${esc(p.name)}</strong>
            <span class="muted" style="font-size:0.8rem;">${esc(p.window)} · ${esc(p.staff)}</span>
          </div>
          <span style="color:var(--orange);font-weight:800;">${p.id === ui.selectedPickupId ? "Selected" : "Select"}</span>
        </button>
      `).join("");
    } else {
      pickSec.classList.add("hidden");
    }

    $$("[data-choose-store-pin]").forEach(btn => {
      btn.onclick = () => {
        const matched = applyPincode(btn.dataset.chooseStorePin, $("#modalAddressInput").value.trim());
        if (matched) {
          renderCampusFinderModal(`<div class="scan-result ok" style="margin-top:0;">✓ Mapped to ${esc(matched.collegeName)} — showing ${getStoreMenuItems(matched).filter(i => i.available).length} available items.</div>`);
        }
      };
    });
    $$("[data-pick-modal]").forEach(btn => {
      btn.onclick = () => {
        ui.selectedPickupId = btn.dataset.pickModal;
        $("#pickupModal").classList.add("hidden");
        renderHeader();
        renderPickupPreview();
        renderCartDrawer();
        showToast(`Pickup desk set to ${getSelectedPickup().name}`, "success");
      };
    });
  }

  /* ------------------------------------------------------------------------
     3-Role Auth Modal (Customer · Restaurant · Admin)
     ------------------------------------------------------------------------ */
  function openAuthModal(tab = "customer") {
    ui.activeAuthTab = tab;
    $("#authErrorBox").classList.add("hidden");
    const storeSel = $("#restStoreSelectInput");
    if (storeSel) {
      storeSel.innerHTML = state.stores.map(s =>
        `<option value="${esc(s.id)}">${esc(s.collegeName)} (${esc(s.pincodes[0])})</option>`
      ).join("");
    }
    $("#authModal").classList.remove("hidden");
    switchAuthTab(tab);
  }

  function closeAuthModal() {
    $("#authModal").classList.add("hidden");
  }

  function showAuthError(msg) {
    const box = $("#authErrorBox");
    box.textContent = msg;
    box.classList.remove("hidden");
  }

  function switchAuthTab(tab) {
    ui.activeAuthTab = tab;
    $("#authErrorBox").classList.add("hidden");
    $$(".auth-tab").forEach(t => t.classList.toggle("active", t.dataset.authTab === tab));
    $("#customerAuthForm").classList.toggle("hidden", tab !== "customer");
    $("#restaurantAuthForm").classList.toggle("hidden", tab !== "restaurant");
    $("#adminAuthForm").classList.toggle("hidden", tab !== "admin");
    const titles = {
      customer: "Student Sign In",
      restaurant: "Restaurant Partner Portal",
      admin: "Admin Console Login"
    };
    $("#authModalTitle").textContent = titles[tab] || "Sign In";
  }

  function handleCustomerAuth(e) {
    e.preventDefault();
    const phone = $("#custPhoneInput").value.trim().replace(/\D/g, "");
    const pass = $("#custPassInput").value.trim();
    if (phone.length < 10) return showAuthError("Enter a valid 10-digit mobile number.");
    if (pass.length < 4) return showAuthError("Password must be at least 4 characters.");

    if (ui.custAuthMode === "signup") {
      const name = $("#custNameInput").value.trim() || "Campus Student";
      const hostel = $("#custHostelInput").value.trim() || "Hostel Block A";
      if (state.users.some(u => u.role === "customer" && u.phone === phone)) {
        return showAuthError("An account with this mobile already exists. Switch to Sign In.");
      }
      const user = { role: "customer", name, phone, pass, hostel, room: "", pincode: ui.activePincode };
      state.users.push(user);
      saveState();
      saveSession({ role: "customer", name, phone, hostel, room: "", pincode: ui.activePincode });
      closeAuthModal();
      showToast(`Welcome, ${name}! Account created.`, "success");
      setView("customer");
    } else {
      const found = state.users.find(u => u.role === "customer" && u.phone === phone);
      if (found && found.pass !== pass) return showAuthError("Incorrect password for this customer account.");
      const userObj = found || { role: "customer", name: "Student " + phone.slice(-4), phone, hostel: "Hostel Block A", room: "", pincode: ui.activePincode };
      saveSession({ role: "customer", name: userObj.name, phone: userObj.phone, hostel: userObj.hostel, room: userObj.room, pincode: userObj.pincode });
      if (userObj.pincode) applyPincode(userObj.pincode);
      closeAuthModal();
      showToast(`Signed in as ${userObj.name}`, "success");
      setView("customer");
    }
  }

  function handleRestaurantAuth(e) {
    e.preventDefault();
    const id = $("#restIdInput").value.trim().toLowerCase();
    const pass = $("#restPassInput").value.trim();

    if (ui.restAuthMode === "signup") {
      const bizName = $("#restBizNameInput").value.trim();
      const storeId = $("#restStoreSelectInput").value || state.stores[0].id;
      if (!bizName) return showAuthError("Enter your kitchen or restaurant name.");
      if (pass.length < 4) return showAuthError("Choose a password with at least 4 characters.");
      const newPartner = {
        role: "restaurant",
        name: bizName,
        email: id,
        phone: id.replace(/\D/g, ""),
        pass,
        kitchenId: bizName.toLowerCase().replace(/[^a-z0-9]+/g, "-"),
        storeId
      };
      state.users.push(newPartner);
      saveState();
      saveSession({ role: "restaurant", name: bizName, email: id, kitchenId: newPartner.kitchenId, storeId });
      closeAuthModal();
      showToast(`Registered ${bizName} for ${getStoreById(storeId)?.shortName || "campus"}!`, "success");
      setView("restaurant");
    } else {
      const found = state.users.find(u =>
        u.role === "restaurant" &&
        ((u.email && u.email.toLowerCase() === id) || (u.phone && u.phone === id.replace(/\D/g, ""))) &&
        u.pass === pass
      );
      if (!found) return showAuthError("Invalid restaurant credentials. Check your email/mobile and password.");
      saveSession({ role: "restaurant", name: found.name, email: found.email, kitchenId: found.kitchenId, storeId: found.storeId || "iitgn-382355" });
      closeAuthModal();
      showToast(`Partner portal unlocked for ${found.name}`, "success");
      setView("restaurant");
    }
  }

  function handleAdminAuth(e) {
    e.preventDefault();
    const phone = $("#adminPhoneInput").value.trim().replace(/\s+/g, "");
    const pass = $("#adminPassInput").value;
    if (phone === state.adminAuth.phone && pass === state.adminAuth.pass) {
      saveSession({ role: "admin", name: state.adminAuth.name, phone: state.adminAuth.phone });
      $("#adminPassInput").value = "";
      closeAuthModal();
      showToast("Admin Console unlocked.", "success");
      setView("admin");
    } else {
      showAuthError("Invalid admin mobile number or password.");
    }
  }

  function signOut() {
    saveSession(null);
    showToast("Signed out successfully.", "info");
    setView("customer");
  }

  /* ------------------------------------------------------------------------
     Pickup Scanner Component (Shared by Restaurant & Admin)
     ------------------------------------------------------------------------ */
  function buildScannerChipsHtml(containerId, list) {
    return list.map(o => `
      <button type="button" class="chip" data-quick-scan="${esc(o.id)}" data-scan-target="${containerId}">
        ${esc(o.id)} · <span class="status-pill ${getStatusClass(o.status)}" style="padding:1px 6px;">${esc(o.status)}</span>
      </button>
    `).join("");
  }

  function buildScannerPanel(containerId, scopedOrders) {
    return `
      <div class="panel-card">
        <div class="scanner-box">
          <span class="dash-kicker">SINGLE-USE CODE VERIFICATION</span>
          <h3 style="margin:6px 0 4px;">Scan or enter student pickup code</h3>
          <p class="muted">Validates reservation, checks payment status, and rejects duplicate scans automatically.</p>
          <div class="scanner-input-row">
            <input type="text" id="${containerId}Input" placeholder="CK-4821" />
            <button class="btn-primary" type="button" id="${containerId}Btn">Verify &amp; Hand Over</button>
          </div>
          <div id="${containerId}Result"></div>
          <div style="margin-top:18px;text-align:left;">
            <div style="font-size:0.74rem;font-weight:800;color:var(--muted);margin-bottom:8px;">QUICK TAP — ACTIVE CODES</div>
            <div id="${containerId}Chips" style="display:flex;flex-wrap:wrap;gap:8px;">
              ${buildScannerChipsHtml(containerId, scopedOrders)}
            </div>
          </div>
        </div>
      </div>
    `;
  }

  function bindScannerChips(containerId, verifyFn) {
    $$(`[data-scan-target="${containerId}"]`).forEach(el => {
      el.onclick = () => verifyFn(el.dataset.quickScan);
    });
  }

  function bindScannerPanel(containerId, getOrdersFn) {
    const input = $(`#${containerId}Input`);
    const btn = $(`#${containerId}Btn`);
    const out = $(`#${containerId}Result`);
    if (!input || !btn || !out) return;

    const verify = (codeArg) => {
      const code = String(codeArg ?? input.value).trim().toUpperCase();
      input.value = code;
      const order = state.orders.find(o => o.id.toUpperCase() === code);
      if (!order) {
        out.innerHTML = `<div class="scan-result err">✕ Code "${esc(code)}" not found. Do not hand over meal.</div>`;
        showToast("Invalid pickup code", "error");
        return;
      }
      if (order.status === "Collected") {
        out.innerHTML = `<div class="scan-result err">⚠ DUPLICATE SCAN REJECTED — ${esc(order.id)} was already collected (${esc(order.collectedAt ? new Date(order.collectedAt).toLocaleTimeString("en-IN") : "earlier")}).</div>`;
        showToast("Duplicate scan rejected!", "error");
        return;
      }
      if (order.status === "Cancelled") {
        out.innerHTML = `<div class="scan-result err">✕ CANCELLED ORDER — ${esc(order.id)} cannot be redeemed.</div>`;
        showToast("Order is cancelled", "error");
        return;
      }
      order.status = "Collected";
      order.paymentStatus = "Collected / Paid";
      order.collectedAt = new Date().toISOString();
      saveState();
      out.innerHTML = `<div class="scan-result ok">✓ VERIFIED &amp; HANDED OVER — ${esc(order.id)} for ${esc(order.customerName)}: ${esc(order.items.map(i => `${i.qty}× ${i.name}`).join(", "))}</div>`;
      const chipsWrap = $(`#${containerId}Chips`);
      if (chipsWrap) {
        chipsWrap.innerHTML = buildScannerChipsHtml(containerId, getOrdersFn());
        bindScannerChips(containerId, verify);
      }
      showToast(`${order.id} marked Collected!`, "success");
      renderHeader();
      if (ui.view === "restaurant") renderRestKpis();
      if (ui.view === "admin") renderAdminKpis();
    };

    btn.onclick = () => verify();
    input.onkeydown = e => { if (e.key === "Enter") verify(); };
    bindScannerChips(containerId, verify);
  }

  /* ------------------------------------------------------------------------
     Restaurant Partner Dashboard (Scoped to Partner's College Store)
     ------------------------------------------------------------------------ */
  function renderRestKpis() {
    const store = getPartnerStore();
    const storeItems = getStoreMenuItems(store);
    const storeOrders = state.orders.filter(o => o.storeId === store.id);
    const activeOrders = storeOrders.filter(o => o.status !== "Cancelled");
    const totalBatchPortions = storeItems.reduce((s, m) => s + Number(m.batchBooked || 0), 0);
    const totalOrderPortions = activeOrders.reduce((s, o) => s + o.items.reduce((a, i) => a + i.qty, 0), 0);
    const estPayout = storeItems.reduce((s, m) => s + Number(m.batchBooked || 0) * Number(m.kitchenPayout || 47), 0);
    const readyCount = storeOrders.filter(o => o.status === "Ready").length;
    const collectedCount = storeOrders.filter(o => o.status === "Collected").length;

    $("#restKpiGrid").innerHTML = `
      <div class="kpi-card accent">
        <div class="kpi-label">Batch Portions · ${esc(store.shortName)}</div>
        <div class="kpi-value">${totalBatchPortions}</div>
        <div class="kpi-foot">${totalOrderPortions} in live queue (${activeOrders.length} orders) · PIN ${esc(store.pincodes[0])}</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-label">Est. Full-Batch Payout</div>
        <div class="kpi-value">${fmtINR(estPayout)}</div>
        <div class="kpi-foot">All-in packaging included</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-label">Ready for Dispatch</div>
        <div class="kpi-value">${readyCount}</div>
        <div class="kpi-foot">Window: ${esc(store.pickupWindow)}</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-label">Reconciled Pickups</div>
        <div class="kpi-value">${collectedCount}</div>
        <div class="kpi-foot">Verified via single-use code</div>
      </div>
    `;
  }

  function renderRestaurantView() {
    const store = getPartnerStore();
    const storeItems = getStoreMenuItems(store);
    const storeOrders = state.orders.filter(o => o.storeId === store.id);
    $("#restDashTitle").textContent = `${session?.name || store.kitchenName} — ${store.collegeName} (${store.pincodes.join(", ")})`;
    $$("[data-rest-tab]").forEach(t => t.classList.toggle("active", t.dataset.restTab === ui.restTab));
    renderRestKpis();

    const content = $("#restTabContent");
    if (ui.restTab === "production") {
      content.innerHTML = `
        <div class="panel-card">
          <div class="panel-head">
            <h3>Confirmed Production Sheet · ${esc(store.shortName)}</h3>
            <button class="btn-primary btn-sm" type="button" id="batchConfirmAllBtn">Confirm All Reserved Orders</button>
          </div>
          <div class="production-grid">
            ${storeItems.map(m => {
              const grams = parseInt(m.portion, 10);
              const netLabel = !isNaN(grams)
                ? `~${((m.batchBooked * grams) / 1000).toFixed(1)} kg net`
                : `${m.batchBooked} combo packs`;
              return `
                <div class="prod-card">
                  <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:4px;">
                    <strong>${esc(m.name)}</strong>
                    <span class="status-pill ${m.batchBooked >= m.batchMin ? "st-collected" : "st-reserved"}">${m.batchBooked >= m.batchMin ? "CONFIRMED" : "BELOW MIN"}</span>
                  </div>
                  <div class="prod-count">${m.batchBooked} <span style="font-size:0.86rem;color:var(--muted);font-weight:600;">portions</span></div>
                  <div class="muted" style="font-size:0.8rem;">${netLabel} · Payout ${fmtINR(m.kitchenPayout)}/ea · Min ${m.batchMin}</div>
                </div>
              `;
            }).join("")}
          </div>
        </div>
      `;
      $("#batchConfirmAllBtn").onclick = () => {
        let count = 0;
        storeOrders.forEach(o => { if (o.status === "Reserved") { o.status = "Confirmed"; count++; } });
        saveState();
        showToast(count ? `Confirmed ${count} orders for ${store.shortName}!` : "No reserved orders pending.", "success");
        renderRestaurantView();
      };
    } else if (ui.restTab === "orders") {
      content.innerHTML = `
        <div class="panel-card">
          <div class="panel-head"><h3>Order Queue · ${esc(store.shortName)} (${esc(store.pincodes[0])})</h3></div>
          <div class="table-wrap">
            <table class="data-table">
              <thead><tr><th>Code</th><th>Student</th><th>Items</th><th>Pickup</th><th>Payment</th><th>Status</th></tr></thead>
              <tbody>
                ${storeOrders.length ? storeOrders.map(o => `
                  <tr>
                    <td><strong>${esc(o.id)}</strong></td>
                    <td>${esc(o.customerName)}<br/><span class="muted" style="font-size:0.74rem;">${esc(o.room)}</span></td>
                    <td>${esc(o.items.map(i => `${i.qty}× ${i.name}`).join(", "))}</td>
                    <td>${esc(o.pickupName)}</td>
                    <td>${esc(o.paymentStatus)}</td>
                    <td>
                      <select class="mini-select" data-order-status="${esc(o.id)}">
                        ${STATUS_FLOW.map(s => `<option value="${s}" ${o.status === s ? "selected" : ""}>${s}</option>`).join("")}
                      </select>
                    </td>
                  </tr>
                `).join("") : `<tr><td colspan="6" class="muted" style="text-align:center;padding:24px;">No orders yet for ${esc(store.shortName)}.</td></tr>`}
              </tbody>
            </table>
          </div>
        </div>
      `;
      $$("[data-order-status]").forEach(sel => {
        sel.onchange = () => {
          const order = state.orders.find(o => o.id === sel.dataset.orderStatus);
          if (order) { order.status = sel.value; saveState(); showToast(`${order.id} updated to ${sel.value}`, "success"); renderRestKpis(); }
        };
      });
    } else if (ui.restTab === "scanner") {
      content.innerHTML = buildScannerPanel("restScan", storeOrders);
      bindScannerPanel("restScan", () => state.orders.filter(o => o.storeId === store.id));
    } else if (ui.restTab === "menu") {
      content.innerHTML = `
        <div class="panel-card">
          <div class="panel-head"><h3>Dishes Served at ${esc(store.collegeName)} (${esc(store.pincodes[0])})</h3></div>
          <div class="table-wrap">
            <table class="data-table">
              <thead><tr><th>Dish</th><th>Portion</th><th>Student Price</th><th>Your Payout</th><th>Available at Campus</th></tr></thead>
              <tbody>
                ${state.menuItems.map(m => {
                  const enabled = store.availableItemIds.includes(m.id);
                  return `
                    <tr>
                      <td><strong>${esc(m.name)}</strong></td>
                      <td>${esc(m.portion)}</td>
                      <td>${fmtINR(m.price)}</td>
                      <td>${fmtINR(m.kitchenPayout)}</td>
                      <td>
                        <button type="button" class="btn-secondary btn-sm" data-partner-toggle="${esc(m.id)}">
                          ${enabled ? "● Live here" : "○ Hidden"}
                        </button>
                      </td>
                    </tr>
                  `;
                }).join("")}
              </tbody>
            </table>
          </div>
        </div>
        <div class="panel-card">
          <div class="panel-head"><h3>Submit Bulk Quote for ${esc(store.shortName)}</h3></div>
          <form id="restQuoteForm" class="two-col-form">
            <div class="field"><label>Dish Name (150 g spec)</label><input id="qItemName" required placeholder="e.g. Shahi Paneer Masala" /></div>
            <div class="field"><label>Max Daily Capacity</label><input id="qMaxCap" type="number" min="20" value="100" required /></div>
            <div class="field"><label>Rate @ 30 portions (₹)</label><input id="qRate30" type="number" value="50" required /></div>
            <div class="field"><label>Rate @ 60 portions (₹)</label><input id="qRate60" type="number" value="46" required /></div>
            <div class="field"><label>Rate @ 100 portions (₹)</label><input id="qRate100" type="number" value="42" required /></div>
            <div class="field"><label>Order Cutoff Time</label><input id="qCutoff" value="${esc(store.cutoffTime)}" required /></div>
            <div style="grid-column:1 / -1;"><button class="btn-primary btn-sm" type="submit">Submit Quote to Admin</button></div>
          </form>
        </div>
      `;
      $$("[data-partner-toggle]").forEach(b => {
        b.onclick = () => {
          const id = b.dataset.partnerToggle;
          const idx = store.availableItemIds.indexOf(id);
          if (idx >= 0) store.availableItemIds.splice(idx, 1);
          else {
            store.availableItemIds.push(id);
            if (!store.batchCounts) store.batchCounts = {};
            if (store.batchCounts[id] === undefined) store.batchCounts[id] = 0;
          }
          saveState();
          renderMenuGrid();
          renderRestaurantView();
          showToast(`Updated campus catalog for ${store.shortName}`, "success");
        };
      });
      $("#restQuoteForm").onsubmit = e => {
        e.preventDefault();
        state.quotes.unshift({
          id: "QT-" + Math.floor(200 + Math.random() * 799),
          storeId: store.id,
          kitchenName: session?.name || store.kitchenName,
          itemName: $("#qItemName").value.trim(),
          rate30: Number($("#qRate30").value),
          rate60: Number($("#qRate60").value),
          rate100: Number($("#qRate100").value),
          packagingIncluded: true,
          maxCapacity: Number($("#qMaxCap").value),
          cutoff: $("#qCutoff").value.trim(),
          status: "Pending Review",
          submittedAt: new Date().toISOString().slice(0, 10)
        });
        saveState();
        e.target.reset();
        showToast("Quote submitted for Admin review!", "success");
      };
    }
  }

  /* ------------------------------------------------------------------------
     Admin Command Center + Multi-College Stores & Pincodes Manager
     ------------------------------------------------------------------------ */
  function renderAdminKpis() {
    const active = state.orders.filter(o => o.status !== "Cancelled");
    const revenue = active.reduce((s, o) => s + o.total, 0);
    const liveStores = state.stores.filter(s => s.status === "Active").length;
    const totalPins = state.stores.reduce((s, st) => s + (st.pincodes?.length || 0), 0);
    const collected = state.orders.filter(o => o.status === "Collected").length;
    const requests = (state.campusRequests || []).length;

    $("#adminIdentityLabel").textContent = session?.phone || state.adminAuth.phone;
    $("#adminKpiGrid").innerHTML = `
      <div class="kpi-card accent">
        <div class="kpi-label">Multi-Campus GMV</div>
        <div class="kpi-value">${fmtINR(revenue)}</div>
        <div class="kpi-foot">${active.length} active orders across ${liveStores} live stores</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-label">Live College Stores</div>
        <div class="kpi-value">${liveStores} <span style="font-size:0.9rem;color:var(--muted);">/ ${state.stores.length}</span></div>
        <div class="kpi-foot">${totalPins} mapped pincodes</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-label">Collected Orders</div>
        <div class="kpi-value">${collected} / ${active.length}</div>
        <div class="kpi-foot">Reconciled via QR pass</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-label">New Campus Requests</div>
        <div class="kpi-value">${requests}</div>
        <div class="kpi-foot">From unmapped pincodes</div>
      </div>
    `;
  }

  function calcContribution(q, s) {
    if (q <= 0) return { rev: 0, kitchen: 0, variable: 0, trips: 0, delivery: 0, staff: s.staffCost, contribution: -s.staffCost };
    const trips = Math.ceil(q / s.tripCap);
    const rev = q * s.price;
    const kitchen = q * s.payout;
    const variable = q * s.varCost;
    const delivery = trips * s.tripCost;
    const contribution = rev - kitchen - variable - delivery - s.staffCost;
    return { rev, kitchen, variable, trips, delivery, staff: s.staffCost, contribution };
  }

  function buildEconomicsChartSvg(s) {
    const W = 540, H = 230, padL = 48, padR = 16, padT = 18, padB = 34;
    const maxQ = 130;
    const pts = [];
    let minY = -200, maxY = 500;
    for (let q = 10; q <= maxQ; q += 2) {
      const val = calcContribution(q, s).contribution;
      pts.push({ q, val });
      minY = Math.min(minY, val);
      maxY = Math.max(maxY, val);
    }
    const ySpan = Math.max(100, maxY - minY);
    const xPos = q => padL + ((q - 10) / (maxQ - 10)) * (W - padL - padR);
    const yPos = v => padT + ((maxY - v) / ySpan) * (H - padT - padB);
    const zeroY = yPos(0);

    const pathD = pts.map((p, i) => `${i === 0 ? "M" : "L"} ${xPos(p.q).toFixed(1)} ${yPos(p.val).toFixed(1)}`).join(" ");
    const cur = calcContribution(Math.min(maxQ, Math.max(10, s.portions)), s).contribution;
    const cx = xPos(Math.min(maxQ, Math.max(10, s.portions)));
    const cy = yPos(cur);

    return `
      <svg viewBox="0 0 ${W} ${H}" width="100%" style="background:#FAF8F6;border-radius:14px;border:1px solid var(--border);">
        <line x1="${padL}" y1="${zeroY.toFixed(1)}" x2="${W - padR}" y2="${zeroY.toFixed(1)}" stroke="#93959F" stroke-dasharray="4 4" stroke-width="1.2"/>
        <text x="6" y="${(zeroY + 4).toFixed(1)}" font-size="10" fill="#686B78" font-weight="700">₹0</text>
        <text x="6" y="${padT + 8}" font-size="10" fill="#686B78">${fmtINR(Math.round(maxY))}</text>
        <text x="6" y="${H - padB}" font-size="10" fill="#686B78">${fmtINR(Math.round(minY))}</text>
        <path d="${pathD}" fill="none" stroke="#FF5200" stroke-width="2.6" stroke-linejoin="round"/>
        <line x1="${cx.toFixed(1)}" y1="${padT}" x2="${cx.toFixed(1)}" y2="${H - padB}" stroke="#1F2433" stroke-dasharray="3 3" stroke-width="1"/>
        <circle cx="${cx.toFixed(1)}" cy="${cy.toFixed(1)}" r="5.5" fill="${cur >= 0 ? "#1BA672" : "#E23744"}" stroke="#FFFFFF" stroke-width="2"/>
        <text x="${padL}" y="${H - 10}" font-size="10" fill="#686B78">10 portions</text>
        <text x="${xPos(60) - 18}" y="${H - 10}" font-size="10" fill="#FF5200" font-weight="700">60 cap</text>
        <text x="${W - 68}" y="${H - 10}" font-size="10" fill="#686B78">130 portions</text>
      </svg>
    `;
  }

  function renderAdminView() {
    $$("[data-admin-tab]").forEach(t => t.classList.toggle("active", t.dataset.adminTab === ui.adminTab));
    renderAdminKpis();
    const content = $("#adminTabContent");

    if (ui.adminTab === "orders") {
      const filteredOrders = ui.adminStoreFilter === "all"
        ? state.orders
        : state.orders.filter(o => o.storeId === ui.adminStoreFilter);

      content.innerHTML = `
        <div class="panel-card">
          <div class="panel-head">
            <h3>All Reservations &amp; Orders</h3>
            <div style="display:flex;gap:8px;flex-wrap:wrap;align-items:center;">
              <select class="mini-select" id="adminStoreFilterSelect">
                <option value="all" ${ui.adminStoreFilter === "all" ? "selected" : ""}>All College Stores</option>
                ${state.stores.map(s => `<option value="${esc(s.id)}" ${ui.adminStoreFilter === s.id ? "selected" : ""}>${esc(s.shortName)} (${esc(s.pincodes[0])})</option>`).join("")}
              </select>
              <button class="btn-secondary btn-sm" type="button" id="adminConfirmAllBtn">Confirm All Reserved</button>
              <button class="btn-outline-danger btn-sm" type="button" id="adminFailBatchBtn">Simulate Missed Minimum</button>
            </div>
          </div>
          <div class="table-wrap">
            <table class="data-table">
              <thead><tr><th>Code</th><th>Campus / PIN</th><th>Customer</th><th>Items</th><th>Total</th><th>Payment</th><th>Status</th></tr></thead>
              <tbody>
                ${filteredOrders.map(o => {
                  const st = getStoreById(o.storeId);
                  return `
                    <tr>
                      <td><strong>${esc(o.id)}</strong></td>
                      <td><strong>${esc(st?.shortName || "—")}</strong><br/><span class="muted" style="font-size:0.74rem;">PIN ${esc(o.pincode || "")}</span></td>
                      <td>${esc(o.customerName)}<br/><span class="muted" style="font-size:0.74rem;">${esc(o.customerPhone)}</span></td>
                      <td>${esc(o.items.map(i => `${i.qty}× ${i.name}`).join(", "))}</td>
                      <td><strong>${fmtINR(o.total)}</strong></td>
                      <td>${esc(o.paymentStatus)}</td>
                      <td>
                        <select class="mini-select" data-admin-status="${esc(o.id)}">
                          ${STATUS_FLOW.map(s => `<option value="${s}" ${o.status === s ? "selected" : ""}>${s}</option>`).join("")}
                        </select>
                      </td>
                    </tr>
                  `;
                }).join("")}
              </tbody>
            </table>
          </div>
        </div>
      `;
      $("#adminStoreFilterSelect").onchange = e => { ui.adminStoreFilter = e.target.value; renderAdminView(); };
      $$("[data-admin-status]").forEach(sel => {
        sel.onchange = () => {
          const order = state.orders.find(o => o.id === sel.dataset.adminStatus);
          if (order) {
            order.status = sel.value;
            if (sel.value === "Cancelled" && order.paymentMethod !== "Pay at Pickup") {
              order.paymentStatus = "Refund Initiated (Demo)";
            }
            saveState();
            showToast(`Order ${order.id} → ${sel.value}`, "success");
            renderAdminKpis();
          }
        };
      });
      $("#adminConfirmAllBtn").onclick = () => {
        let c = 0;
        filteredOrders.forEach(o => { if (o.status === "Reserved") { o.status = "Confirmed"; c++; } });
        saveState();
        showToast(c ? `Confirmed ${c} orders.` : "Nothing to confirm.", "success");
        renderAdminView();
      };
      $("#adminFailBatchBtn").onclick = () => {
        let c = 0;
        filteredOrders.forEach(o => {
          if (o.status === "Reserved") {
            o.status = "Cancelled";
            o.paymentStatus = o.paymentMethod === "Pay at Pickup" ? "No Charge" : "Refund Initiated (Demo)";
            c++;
          }
        });
        saveState();
        showToast(c ? `Simulated missed batch: cancelled ${c} orders.` : "No Reserved orders to cancel.", "info");
        renderAdminView();
      };
    } else if (ui.adminTab === "stores") {
      content.innerHTML = `
        <div class="panel-card">
          <div class="panel-head"><h3>College Stores &amp; Pincode Routing</h3></div>
          <div class="table-wrap">
            <table class="data-table">
              <thead><tr><th>College Store</th><th>Mapped Pincode(s)</th><th>Partner Kitchen</th><th>Window</th><th>Live Items</th><th>Status</th><th>Action</th></tr></thead>
              <tbody>
                ${state.stores.map(s => `
                  <tr>
                    <td><strong>${esc(s.collegeName)}</strong><br/><span class="muted" style="font-size:0.74rem;">${esc(s.city)} · ${s.pickupPoints.length} pickup desks</span></td>
                    <td>${s.pincodes.map(p => `<span class="store-pin-chip" style="margin:0 4px 2px 0;">${esc(p)}</span>`).join("")}</td>
                    <td>${esc(s.kitchenName)}</td>
                    <td>${esc(s.cutoffTime)} → ${esc(s.pickupWindow.split("–")[0].trim())}</td>
                    <td><strong>${s.availableItemIds.length}</strong> / ${state.menuItems.length}</td>
                    <td><span class="status-pill ${s.status === "Active" ? "st-collected" : "st-cancelled"}">${esc(s.status)}</span></td>
                    <td style="display:flex;gap:6px;flex-wrap:wrap;">
                      <button class="btn-secondary btn-sm" type="button" data-store-toggle="${esc(s.id)}">${s.status === "Active" ? "Pause" : "Activate"}</button>
                      <button class="btn-ghost-orange btn-sm" type="button" data-preview-store="${esc(s.pincodes[0])}">Preview</button>
                    </td>
                  </tr>
                `).join("")}
              </tbody>
            </table>
          </div>
        </div>

        <div class="panel-card">
          <div class="panel-head">
            <h3>Pincode-Wise Item Availability Matrix</h3>
            <span class="muted" style="font-size:0.82rem;">Check / uncheck items to control what students see at each pincode</span>
          </div>
          <div class="table-wrap">
            <table class="data-table">
              <thead>
                <tr>
                  <th>Dish</th>
                  ${state.stores.map(s => `<th style="text-align:center;">${esc(s.shortName)}<br/><span style="font-weight:600;color:var(--orange);">${esc(s.pincodes[0])}</span></th>`).join("")}
                </tr>
              </thead>
              <tbody>
                ${state.menuItems.map(m => `
                  <tr>
                    <td><strong>${esc(m.name)}</strong> (${fmtINR(m.price)})</td>
                    ${state.stores.map(s => {
                      const on = s.availableItemIds.includes(m.id);
                      return `<td style="text-align:center;"><input type="checkbox" class="matrix-check" data-matrix-store="${esc(s.id)}" data-matrix-item="${esc(m.id)}" ${on ? "checked" : ""} /></td>`;
                    }).join("")}
                  </tr>
                `).join("")}
              </tbody>
            </table>
          </div>
        </div>

        <div class="panel-card">
          <div class="panel-head"><h3>Add New College Store (Map Pincode → Kitchen)</h3></div>
          <form id="addStoreForm" class="two-col-form">
            <div class="field"><label>College / Campus Name</label><input id="nsCollege" required placeholder="e.g. NIT Trichy · Campus Store" /></div>
            <div class="field"><label>City</label><input id="nsCity" required placeholder="e.g. Tiruchirappalli" /></div>
            <div class="field"><label>Mapped Pincode(s) (comma-separated)</label><input id="nsPincodes" required placeholder="e.g. 620015" /></div>
            <div class="field"><label>Assigned Partner Kitchen</label><input id="nsKitchen" required placeholder="e.g. Cauvery Spice Kitchen" /></div>
            <div class="field"><label>Primary Hostel Pickup Gate</label><input id="nsGate" required placeholder="e.g. Amber Hostel Gate" /></div>
            <div class="field"><label>Cutoff / Pickup Window</label><input id="nsCutoff" value="3:00 PM" required /></div>
            <div style="grid-column:1 / -1;"><button class="btn-primary btn-sm" type="submit">+ Launch College Store</button></div>
          </form>
        </div>

        <div class="panel-card">
          <div class="panel-head"><h3>Requested Campuses Waitlist (Unmapped Pincodes)</h3></div>
          <div class="table-wrap">
            <table class="data-table">
              <thead><tr><th>ID</th><th>Pincode</th><th>College</th><th>Contact</th><th>Requested On</th></tr></thead>
              <tbody>
                ${(state.campusRequests || []).length ? state.campusRequests.map(r => `
                  <tr>
                    <td><strong>${esc(r.id)}</strong></td>
                    <td><span class="store-pin-chip" style="margin:0;">${esc(r.pincode)}</span></td>
                    <td>${esc(r.collegeName)}</td>
                    <td>${esc(r.contact)}</td>
                    <td>${esc(r.requestedAt)}</td>
                  </tr>
                `).join("") : `<tr><td colspan="5" class="muted" style="text-align:center;padding:20px;">No campus requests yet.</td></tr>`}
              </tbody>
            </table>
          </div>
        </div>
      `;

      $$("[data-store-toggle]").forEach(b => {
        b.onclick = () => {
          const st = getStoreById(b.dataset.storeToggle);
          if (st) {
            st.status = st.status === "Active" ? "Paused" : "Active";
            saveState();
            renderAdminView();
            showToast(`${st.shortName} is now ${st.status}`, "info");
          }
        };
      });
      $$("[data-preview-store]").forEach(b => {
        b.onclick = () => { applyPincode(b.dataset.previewStore); setView("customer"); };
      });
      $$("[data-matrix-store]").forEach(cb => {
        cb.onchange = () => {
          const st = getStoreById(cb.dataset.matrixStore);
          const itemId = cb.dataset.matrixItem;
          if (!st) return;
          if (cb.checked) {
            if (!st.availableItemIds.includes(itemId)) st.availableItemIds.push(itemId);
            if (!st.batchCounts) st.batchCounts = {};
            if (st.batchCounts[itemId] === undefined) st.batchCounts[itemId] = 0;
          } else {
            st.availableItemIds = st.availableItemIds.filter(id => id !== itemId);
          }
          saveState();
          renderAdminView();
          showToast(`Updated menu mapping for ${st.shortName}`, "success");
        };
      });
      $("#addStoreForm").onsubmit = e => {
        e.preventDefault();
        const pins = $("#nsPincodes").value.split(",").map(p => p.replace(/\D/g, "")).filter(p => p.length === 6);
        if (!pins.length) { showToast("Enter at least one valid 6-digit pincode.", "error"); return; }
        const full = $("#nsCollege").value.trim();
        const shortName = full.split("·")[0].trim();
        const newStore = {
          id: shortName.toLowerCase().replace(/[^a-z0-9]+/g, "-") + "-" + Date.now().toString().slice(-3),
          collegeName: full,
          shortName,
          city: $("#nsCity").value.trim(),
          pincodes: pins,
          kitchenName: $("#nsKitchen").value.trim(),
          cutoffTime: $("#nsCutoff").value.trim(),
          pickupWindow: "8:00 PM – 8:45 PM",
          status: "Active",
          batchMin: 30,
          batchTripCap: 60,
          messMenu: [
            { name: "Steamed Rice", keep: true },
            { name: "Rotis", keep: true },
            { name: "Yellow Dal", keep: true },
            { name: "Mix Veg", keep: false }
          ],
          pickupPoints: [{ id: "gate-" + Date.now(), name: $("#nsGate").value.trim(), window: "8:00 PM – 8:40 PM", staff: "Desk #1 · Lead" }],
          availableItemIds: ["paneer-butter", "dal-makhani", "raita-gulab"],
          batchCounts: { "paneer-butter": 12, "dal-makhani": 10, "raita-gulab": 8 }
        };
        state.stores.push(newStore);
        saveState();
        showToast(`Launched ${full} for pincode ${pins.join(", ")}!`, "success");
        renderAdminView();
      };
    } else if (ui.adminTab === "scanner") {
      content.innerHTML = buildScannerPanel("adminScan", state.orders);
      bindScannerPanel("adminScan", () => state.orders);
    } else if (ui.adminTab === "simulator") {
      const s = ui.sim;
      const res = calcContribution(s.portions, s);
      const dispLoss = s.displaced * 20;
      const netAfterDisp = res.contribution - dispLoss;
      let breakEven = null;
      for (let q = 1; q <= 150; q++) {
        if (calcContribution(q, s).contribution >= 0) { breakEven = q; break; }
      }
      const hitsCliff = s.portions === s.tripCap + 1 || (s.portions > s.tripCap && s.portions % s.tripCap <= 5);

      content.innerHTML = `
        <div class="panel-card">
          <div class="panel-head">
            <h3>Unit Economics Simulator (Trip-Cliff Model)</h3>
            <div class="sim-presets">
              <button class="chip ${s.portions === 34 ? "active" : ""}" data-sim-preset="34" type="button">34 (Break-even)</button>
              <button class="chip ${s.portions === 60 ? "active" : ""}" data-sim-preset="60" type="button">60 (Optimal)</button>
              <button class="chip ${s.portions === 61 ? "active" : ""}" data-sim-preset="61" type="button">61 (Trip Cliff!)</button>
              <button class="chip ${s.portions === 100 ? "active" : ""}" data-sim-preset="100" type="button">100 (2 Trips)</button>
            </div>
          </div>
          <div class="sim-grid">
            <div>
              <div class="sim-slider-row">
                <div class="sim-slider-head"><span>Confirmed Portions (Q)</span><strong>${s.portions}</strong></div>
                <input type="range" id="simPortions" min="10" max="130" value="${s.portions}" />
              </div>
              <div class="sim-slider-row">
                <div class="sim-slider-head"><span>Student Price (₹)</span><strong>${fmtINR(s.price)}</strong></div>
                <input type="range" id="simPrice" min="35" max="99" value="${s.price}" />
              </div>
              <div class="sim-slider-row">
                <div class="sim-slider-head"><span>Kitchen Payout incl. packaging (₹)</span><strong>${fmtINR(s.payout)}</strong></div>
                <input type="range" id="simPayout" min="25" max="75" value="${s.payout}" />
              </div>
              <div class="sim-slider-row">
                <div class="sim-slider-head"><span>Delivery Trip Cost (per ${s.tripCap} portions)</span><strong>${fmtINR(s.tripCost)}</strong></div>
                <input type="range" id="simTripCost" min="100" max="300" step="10" value="${s.tripCost}" />
              </div>
              <div class="sim-slider-row">
                <div class="sim-slider-head"><span>Displaced Swiggy Orders (× ₹20 lost)</span><strong>${s.displaced} (−${fmtINR(dispLoss)})</strong></div>
                <input type="range" id="simDisplaced" min="0" max="25" value="${s.displaced}" />
              </div>
            </div>
            <div>
              ${hitsCliff ? `<div class="cliff-alert">⚠ Second Trip Boundary! Portion ${s.portions} requires ${res.trips} delivery trips, cutting margin immediately.</div>` : ""}
              <div class="sim-summary-grid">
                <div class="sim-metric">
                  <span>Batch Contribution</span>
                  <strong style="color:${res.contribution >= 0 ? "var(--green-dark)" : "var(--red)"};">${fmtINR(res.contribution)}</strong>
                </div>
                <div class="sim-metric">
                  <span>After Displacement</span>
                  <strong style="color:${netAfterDisp >= 0 ? "var(--green-dark)" : "var(--red)"};">${fmtINR(netAfterDisp)}</strong>
                </div>
                <div class="sim-metric">
                  <span>Trips / Break-even</span>
                  <strong>${res.trips} trip${res.trips > 1 ? "s" : ""} · ${breakEven ?? "—"}</strong>
                </div>
              </div>
              ${buildEconomicsChartSvg(s)}
            </div>
          </div>
        </div>
      `;
      const bindRange = (id, key) => {
        const el = $(`#${id}`);
        if (el) el.oninput = () => { ui.sim[key] = Number(el.value); renderAdminView(); };
      };
      bindRange("simPortions", "portions");
      bindRange("simPrice", "price");
      bindRange("simPayout", "payout");
      bindRange("simTripCost", "tripCost");
      bindRange("simDisplaced", "displaced");
      $$("[data-sim-preset]").forEach(b => {
        b.onclick = () => { ui.sim.portions = Number(b.dataset.simPreset); renderAdminView(); };
      });
    } else if (ui.adminTab === "menu") {
      const targetStore = getStoreById(ui.adminMessStoreId) || state.stores[0];
      content.innerHTML = `
        <div class="panel-card">
          <div class="panel-head">
            <h3>Update Verified Mess Menu (Per College Store)</h3>
            <select class="mini-select" id="adminMessStoreSelect">
              ${state.stores.map(s => `<option value="${esc(s.id)}" ${s.id === targetStore.id ? "selected" : ""}>${esc(s.shortName)} (${esc(s.pincodes[0])})</option>`).join("")}
            </select>
          </div>
          <div class="two-col-form">
            ${targetStore.messMenu.map((m, idx) => `
              <div style="display:flex;gap:8px;align-items:center;">
                <input type="text" value="${esc(m.name)}" data-mess-idx="${idx}" style="flex:1;padding:9px 12px;border:1.5px solid var(--border-strong);border-radius:10px;" />
                <button type="button" class="chip ${m.keep ? "" : "active"}" data-mess-toggle="${idx}">${m.keep ? "Keep" : "Replace"}</button>
              </div>
            `).join("")}
          </div>
          <button class="btn-primary btn-sm" style="margin-top:14px;" id="saveMessBtn" type="button">Save Mess Menu for ${esc(targetStore.shortName)}</button>
        </div>
        <div class="panel-card">
          <div class="panel-head"><h3>Add New Master Catalog Dish</h3></div>
          <form id="adminAddDishForm" class="two-col-form">
            <div class="field"><label>Dish Name</label><input id="newDishName" required placeholder="e.g. Palak Paneer" /></div>
            <div class="field"><label>Portion</label><input id="newDishPortion" value="150 g" required /></div>
            <div class="field"><label>Student Price (₹)</label><input id="newDishPrice" type="number" value="59" required /></div>
            <div class="field"><label>Kitchen Payout (₹)</label><input id="newDishPayout" type="number" value="46" required /></div>
            <div class="field" style="grid-column:1 / -1;"><label>Short Appetizing Description</label><input id="newDishDesc" required placeholder="Creamy spinach gravy with fresh soft cottage cheese cubes." /></div>
            <div style="grid-column:1 / -1;"><button class="btn-primary btn-sm" type="submit">+ Add Dish &amp; Enable on Active Store</button></div>
          </form>
        </div>
      `;
      $("#adminMessStoreSelect").onchange = e => { ui.adminMessStoreId = e.target.value; renderAdminView(); };
      $("#saveMessBtn").onclick = () => {
        $$("[data-mess-idx]").forEach(inp => { targetStore.messMenu[Number(inp.dataset.messIdx)].name = inp.value.trim(); });
        saveState();
        renderHeroAndMess();
        showToast(`Mess menu saved for ${targetStore.shortName}!`, "success");
      };
      $$("[data-mess-toggle]").forEach(b => {
        b.onclick = () => {
          const i = Number(b.dataset.messToggle);
          targetStore.messMenu[i].keep = !targetStore.messMenu[i].keep;
          saveState();
          renderAdminView();
        };
      });
      $("#adminAddDishForm").onsubmit = e => {
        e.preventDefault();
        const name = $("#newDishName").value.trim();
        const newId = "dish-" + Date.now();
        state.menuItems.push({
          id: newId,
          name,
          portion: $("#newDishPortion").value.trim(),
          price: Number($("#newDishPrice").value),
          regularPrice: Number($("#newDishPrice").value) + 120,
          kitchenPayout: Number($("#newDishPayout").value),
          rating: 4.8,
          reviews: 12,
          category: ["bestseller"],
          tag: "NEW SIDE",
          tagHot: true,
          desc: $("#newDishDesc").value.trim(),
          ingredients: "Freshly prepared daily in approved partner kitchen",
          allergens: "Check kitchen label",
          protein: "11 g",
          calories: "260 kcal",
          image: "assets/paneer.jpg",
          batchBooked: 1,
          batchMin: 25,
          batchCap: 60,
          available: true
        });
        targetStore.availableItemIds.push(newId);
        if (!targetStore.batchCounts) targetStore.batchCounts = {};
        targetStore.batchCounts[newId] = 1;
        saveState();
        renderAdminView();
        showToast(`${name} added and mapped to ${targetStore.shortName}!`, "success");
      };
    } else if (ui.adminTab === "quotes") {
      content.innerHTML = `
        <div class="panel-card">
          <div class="panel-head"><h3>Partner Kitchen Quotes</h3></div>
          <div class="table-wrap">
            <table class="data-table">
              <thead><tr><th>Quote ID</th><th>College Store</th><th>Kitchen</th><th>Item</th><th>30 / 60 / 100 Rate</th><th>Status</th><th>Action</th></tr></thead>
              <tbody>
                ${state.quotes.map(q => {
                  const st = getStoreById(q.storeId);
                  return `
                    <tr>
                      <td><strong>${esc(q.id)}</strong></td>
                      <td>${esc(st?.shortName || "All")}</td>
                      <td>${esc(q.kitchenName)}</td>
                      <td>${esc(q.itemName)}</td>
                      <td>${fmtINR(q.rate30)} / ${fmtINR(q.rate60)} / ${fmtINR(q.rate100)}</td>
                      <td><span class="status-pill ${q.status === "Approved" ? "st-collected" : q.status === "Rejected" ? "st-cancelled" : "st-reserved"}">${esc(q.status)}</span></td>
                      <td style="display:flex;gap:6px;">
                        <button class="btn-secondary btn-sm" type="button" data-quote-act="Approved" data-quote-id="${esc(q.id)}">Approve</button>
                        <button class="btn-outline-danger btn-sm" type="button" data-quote-act="Rejected" data-quote-id="${esc(q.id)}">Reject</button>
                      </td>
                    </tr>
                  `;
                }).join("")}
              </tbody>
            </table>
          </div>
        </div>
      `;
      $$("[data-quote-act]").forEach(b => {
        b.onclick = () => {
          const q = state.quotes.find(x => x.id === b.dataset.quoteId);
          if (q) {
            q.status = b.dataset.quoteAct;
            if (q.status === "Approved" && q.storeId) {
              const st = getStoreById(q.storeId);
              if (st) st.kitchenName = q.kitchenName;
            }
            saveState();
            renderAdminView();
            showToast(`Quote ${q.id} marked ${q.status}`, "success");
          }
        };
      });
    } else if (ui.adminTab === "settings") {
      const st = state.stores[0];
      const winOpen = isCheckoutWindowOpen(st);
      content.innerHTML = `
        <div class="panel-card">
          <div class="panel-head">
            <h3>Student Checkout Window Control · ${esc(st.shortName)} (${esc(st.pincodes[0])})</h3>
            <span class="status-pill ${winOpen ? "st-collected" : "st-cancelled"}">${winOpen ? "WINDOW OPEN" : "WINDOW CLOSED"}</span>
          </div>
          <p class="muted" style="margin:0 0 14px;">Control the time window during which students can add items and check out for tonight's dinner batch.</p>
          <form id="adminSettingsForm" class="two-col-form">
            <div class="field"><label>Order / Checkout Open Time</label><input id="setOpenTime" value="${esc(st.orderOpenTime || state.settings.orderOpenTime || "11:00 AM")}" placeholder="11:00 AM" /></div>
            <div class="field"><label>Checkout Close / Cutoff Time</label><input id="setCutoff" value="${esc(st.cutoffTime || state.settings.cutoffTimeLabel)}" placeholder="3:00 PM" /></div>
            <div class="field"><label>Campus Pickup Window</label><input id="setPickupWin" value="${esc(st.pickupWindow || state.settings.pickupWindowLabel)}" placeholder="8:00 PM – 8:45 PM" /></div>
            <div class="field"><label>Default Landing Pincode</label><input id="setDefaultPin" value="${esc(state.settings.defaultPincode)}" maxlength="6" /></div>
            <div style="grid-column:1 / -1;display:flex;gap:10px;flex-wrap:wrap;">
              <button class="btn-primary btn-sm" type="submit">Save Checkout Window Times</button>
              <button class="${winOpen ? "btn-outline-danger" : "btn-secondary"} btn-sm" type="button" id="toggleWindowBtn">
                ${winOpen ? "Close Checkout Window Now" : "Re-open Checkout Window"}
              </button>
              <button class="btn-outline-danger btn-sm" type="button" id="resetDemoDataBtn">Reset All Demo Data</button>
            </div>
          </form>
        </div>
      `;
      $("#adminSettingsForm").onsubmit = e => {
        e.preventDefault();
        const openT = $("#setOpenTime").value.trim() || "11:00 AM";
        const closeT = $("#setCutoff").value.trim() || "3:00 PM";
        const pickW = $("#setPickupWin").value.trim() || "8:00 PM – 8:45 PM";
        st.orderOpenTime = openT;
        st.cutoffTime = closeT;
        st.pickupWindow = pickW;
        state.settings.orderOpenTime = openT;
        state.settings.cutoffTimeLabel = closeT;
        state.settings.pickupWindowLabel = pickW;
        state.settings.defaultPincode = $("#setDefaultPin").value.trim().replace(/\D/g, "") || "382355";
        saveState();
        renderAll();
        showToast(`Checkout window updated: ${openT} – ${closeT}`, "success");
      };
      $("#toggleWindowBtn").onclick = () => {
        st.checkoutWindowOpen = !isCheckoutWindowOpen(st);
        saveState();
        renderAll();
        showToast(st.checkoutWindowOpen ? "Checkout window is now OPEN!" : "Checkout window CLOSED — student ordering locked.", st.checkoutWindowOpen ? "success" : "info");
      };
      $("#resetDemoDataBtn").onclick = () => {
        state = clone(window.CAMPUS_SEED);
        cart = {};
        saveState();
        saveCart();
        applyPincode(state.settings.defaultPincode);
        showToast("All campus stores & orders reset to defaults.", "info");
      };
    }
  }

  function exportOrdersCsv() {
    const header = ["Code", "Store", "Pincode", "Customer", "Phone", "Room", "Pickup", "Items", "TotalINR", "PaymentStatus", "OrderStatus"];
    const rows = state.orders.map(o => [
      o.id,
      getStoreById(o.storeId)?.shortName || o.storeId,
      o.pincode || "",
      o.customerName,
      o.customerPhone,
      o.room,
      o.pickupName,
      o.items.map(i => `${i.qty}x ${i.name}`).join(" | "),
      o.total,
      o.paymentStatus,
      o.status
    ].map(v => `"${String(v ?? "").replace(/"/g, '""')}"`).join(","));
    const blob = new Blob([[header.join(","), ...rows].join("\n")], { type: "text/csv;charset=utf-8;" });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = `swiggy-campus-orders-${new Date().toISOString().slice(0, 10)}.csv`;
    a.click();
    showToast("Orders CSV exported!", "success");
  }

  /* ------------------------------------------------------------------------
     Global Render & Event Delegation
     ------------------------------------------------------------------------ */
  function renderAll() {
    renderHeader();
    renderHeroAndMess();
    renderMenuGrid();
    renderPickupPreview();
    renderCartDrawer();
    if (ui.view === "restaurant") renderRestaurantView();
    if (ui.view === "admin") renderAdminView();
  }

  function initEvents() {
    window.addEventListener("scroll", () => {
      $("#siteHeader").classList.toggle("scrolled", window.scrollY > 12);
    }, { passive: true });

    document.addEventListener("click", (e) => {
      const addBtn = e.target.closest("[data-add-dish]");
      if (addBtn) { updateCartQty(addBtn.dataset.addDish, 1); return; }

      const incBtn = e.target.closest("[data-inc-dish]");
      if (incBtn) { updateCartQty(incBtn.dataset.incDish, 1); return; }

      const decBtn = e.target.closest("[data-dec-dish]");
      if (decBtn) { updateCartQty(decBtn.dataset.decDish, -1); return; }

      const detailBtn = e.target.closest("[data-dish-detail]");
      if (detailBtn) { openDishModal(detailBtn.dataset.dishDetail); return; }

      const authBtn = e.target.closest("[data-open-auth]");
      if (authBtn) { openAuthModal(authBtn.dataset.openAuth); return; }

      const switchPin = e.target.closest("[data-switch-pin]");
      if (switchPin) { applyPincode(switchPin.dataset.switchPin); return; }

      const pickupCard = e.target.closest("[data-select-pickup]");
      if (pickupCard) {
        ui.selectedPickupId = pickupCard.dataset.selectPickup;
        renderHeader();
        renderPickupPreview();
        renderCartDrawer();
        showToast(`Pickup desk set to ${getSelectedPickup().name}`, "success");
      }
    });

    // Top Pincode Bar Form
    $("#topPincodeForm").onsubmit = e => {
      e.preventDefault();
      applyPincode($("#topPincodeInput").value);
    };
    $("#openCampusFinderBtn").onclick = openPickupModal;
    $("#locationPill").onclick = openPickupModal;

    // Modal Pincode Form
    $("#modalPincodeForm").onsubmit = e => {
      e.preventDefault();
      const matched = applyPincode($("#modalPincodeInput").value, $("#modalAddressInput").value.trim());
      if (matched) {
        const cnt = getStoreMenuItems(matched).filter(i => i.available).length;
        renderCampusFinderModal(`<div class="scan-result ok" style="margin-top:0;">✓ Mapped to <strong>${esc(matched.collegeName)}</strong> — showing ${cnt} available item${cnt === 1 ? "" : "s"} from ${esc(matched.kitchenName)}.</div>`);
      } else {
        renderCampusFinderModal(`<div class="scan-result err" style="margin-top:0;">✕ No college store mapped to ${esc($("#modalPincodeInput").value)} yet. Close to request your campus!</div>`);
      }
    };

    // Request Unmapped Campus Waitlist Form
    $("#requestCampusForm").onsubmit = e => {
      e.preventDefault();
      const college = $("#reqCollegeName").value.trim();
      const contact = $("#reqContact").value.trim();
      if (!state.campusRequests) state.campusRequests = [];
      state.campusRequests.unshift({
        id: "REQ-" + Math.floor(200 + Math.random() * 799),
        pincode: ui.activePincode,
        collegeName: college,
        contact,
        requestedAt: new Date().toISOString().slice(0, 10)
      });
      saveState();
      e.target.reset();
      showToast(`Request logged for ${college} (${ui.activePincode})!`, "success");
    };

    // Header actions
    $("#brandLogo").onclick = (e) => { e.preventDefault(); setView("customer"); };
    $("#cartTriggerBtn").onclick = openCart;
    $("#mobileCartOpenBtn").onclick = openCart;
    $("#closeCartBtn").onclick = closeCart;
    $("#cartBackdrop").onclick = closeCart;
    $("#proceedCheckoutBtn").onclick = openCheckoutModal;
    $("#closeCheckoutModalBtn").onclick = closeCheckoutModal;
    $("#backToCartBtn").onclick = () => { closeCheckoutModal(); openCart(); };
    $("#placeOrderBtn").onclick = placeOrder;

    // Coupon apply & quick chips
    $("#applyCouponBtn").onclick = () => applyCouponCode($("#couponInput").value);
    $$(".coupon-chip").forEach(btn => {
      btn.onclick = () => applyCouponCode(btn.dataset.coupon);
    });

    // Checkout Payment Method cards
    $$("#chkPayMethods .chk-pay-card").forEach(lbl => {
      lbl.onclick = () => {
        $$("#chkPayMethods .chk-pay-card").forEach(x => x.classList.remove("active"));
        lbl.classList.add("active");
        const input = lbl.querySelector("input");
        if (input) input.checked = true;
        ui.selectedPayMethod = lbl.dataset.payVal || "UPI (GPay / PhonePe)";
        renderPayDetailBox();
      };
    });

    $("#trackOrderNavBtn").onclick = () => openTicketModal();
    $("#heroTrackBtn").onclick = () => openTicketModal();
    $("#footerTrackBtn").onclick = () => openTicketModal();

    $("#openPortalBtn").onclick = () => {
      if (session?.role === "admin") setView("admin");
      else if (session?.role === "restaurant") setView("restaurant");
      else openAuthModal("restaurant");
    };

    $("#authTriggerBtn").onclick = () => {
      if (!session) openAuthModal("customer");
      else if (session.role === "admin") setView(ui.view === "admin" ? "customer" : "admin");
      else if (session.role === "restaurant") setView(ui.view === "restaurant" ? "customer" : "restaurant");
      else if (confirm(`Signed in as ${session.name}. Do you want to sign out?`)) signOut();
    };

    $("#roleSwitchViewBtn").onclick = () => {
      if (!session) return;
      if (session.role === "admin") setView(ui.view === "admin" ? "customer" : "admin");
      else if (session.role === "restaurant") setView(ui.view === "restaurant" ? "customer" : "restaurant");
    };
    $("#roleSignOutBtn").onclick = signOut;
    $("#restBackToStoreBtn").onclick = () => setView("customer");
    $("#adminBackToStoreBtn").onclick = () => setView("customer");
    $("#restLogoutBtn").onclick = signOut;
    $("#adminLogoutBtn").onclick = signOut;
    $("#adminExportCsvBtn").onclick = exportOrdersCsv;

    // Filter chips, search, sort
    $$("#filterChips .chip").forEach(chip => {
      chip.onclick = () => {
        ui.activeFilter = chip.dataset.filter;
        $$("#filterChips .chip").forEach(c => c.classList.toggle("active", c === chip));
        renderMenuGrid();
      };
    });
    $("#menuSearchInput").oninput = e => { ui.searchQuery = e.target.value; renderMenuGrid(); };
    $("#menuSortSelect").onchange = e => { ui.sortBy = e.target.value; renderMenuGrid(); };
    $("#resetFilterBtn").onclick = () => {
      ui.activeFilter = "all";
      ui.searchQuery = "";
      $("#menuSearchInput").value = "";
      $$("#filterChips .chip").forEach(c => c.classList.toggle("active", c.dataset.filter === "all"));
      renderMenuGrid();
    };

    // Payment options styling
    $$("#paymentOptions .pay-opt").forEach(lbl => {
      lbl.onclick = () => {
        $$("#paymentOptions .pay-opt").forEach(x => x.classList.remove("active"));
        lbl.classList.add("active");
        lbl.querySelector("input").checked = true;
      };
    });

    // Modals close
    $("#closeAuthBtn").onclick = closeAuthModal;
    $("#closeDishModalBtn").onclick = () => $("#dishModal").classList.add("hidden");
    $("#closeTicketModalBtn").onclick = () => $("#ticketModal").classList.add("hidden");
    $("#closePickupModalBtn").onclick = () => $("#pickupModal").classList.add("hidden");
    ["authModal", "dishModal", "ticketModal", "pickupModal", "checkoutModal"].forEach(id => {
      $(`#${id}`).onclick = e => { if (e.target.id === id) $(`#${id}`).classList.add("hidden"); };
    });

    // Auth modal tabs & sub-toggles
    $$(".auth-tab").forEach(t => t.onclick = () => switchAuthTab(t.dataset.authTab));
    $$("[data-cust-mode]").forEach(b => {
      b.onclick = () => {
        ui.custAuthMode = b.dataset.custMode;
        $$("[data-cust-mode]").forEach(x => x.classList.toggle("active", x === b));
        $("#custNameField").classList.toggle("hidden", ui.custAuthMode !== "signup");
        $("#custHostelField").classList.toggle("hidden", ui.custAuthMode !== "signup");
        $("#custSubmitBtn").textContent = ui.custAuthMode === "signup" ? "Create Student Account" : "Sign In as Customer";
      };
    });
    $$("[data-rest-mode]").forEach(b => {
      b.onclick = () => {
        ui.restAuthMode = b.dataset.restMode;
        $$("[data-rest-mode]").forEach(x => x.classList.toggle("active", x === b));
        $("#restBizNameField").classList.toggle("hidden", ui.restAuthMode !== "signup");
        $("#restStoreSelectField").classList.toggle("hidden", ui.restAuthMode !== "signup");
        $("#restSubmitBtn").textContent = ui.restAuthMode === "signup" ? "Register Kitchen Partner" : "Sign In to Partner Portal";
      };
    });
    $("#customerAuthForm").onsubmit = handleCustomerAuth;
    $("#restaurantAuthForm").onsubmit = handleRestaurantAuth;
    $("#adminAuthForm").onsubmit = handleAdminAuth;

    $("#demoCustomerBtn").onclick = () => {
      const demo = state.users.find(u => u.role === "customer");
      saveSession({ role: "customer", name: demo.name, phone: demo.phone, hostel: demo.hostel, room: demo.room, pincode: demo.pincode });
      if (demo.pincode) applyPincode(demo.pincode);
      closeAuthModal();
      showToast(`Signed in as ${demo.name} (Demo Student)`, "success");
      setView("customer");
    };

    $$("[data-rest-tab]").forEach(t => {
      t.onclick = () => { ui.restTab = t.dataset.restTab; renderRestaurantView(); };
    });
    $$("[data-admin-tab]").forEach(t => {
      t.onclick = () => { ui.adminTab = t.dataset.adminTab; renderAdminView(); };
    });

    document.addEventListener("keydown", e => {
      if (e.key === "Escape") {
        closeCart();
        closeAuthModal();
        $("#dishModal").classList.add("hidden");
        $("#ticketModal").classList.add("hidden");
        $("#pickupModal").classList.add("hidden");
        $("#checkoutModal").classList.add("hidden");
      }
    });
  }

  initEvents();
  updateCountdown();
  setInterval(updateCountdown, 1000);
  renderAll();
})();
