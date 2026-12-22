/* ==========================================================================
   Swiggy Campus Kitchen (Mess++) — Interactive Application Logic
   Pure vanilla JavaScript | LocalStorage persistence | 3 Role Portals:
   Customer · Restaurant Partner · Admin Console
   ========================================================================== */

(function () {
  "use strict";

  const STORAGE_KEY = "swiggy_campus_kitchen_state_v1";
  const SESSION_KEY = "swiggy_campus_kitchen_session_v1";
  const CART_KEY = "swiggy_campus_kitchen_cart_v1";

  const STATUS_FLOW = ["Reserved", "Confirmed", "Preparing", "Ready", "Collected", "Cancelled"];

  let state = loadState();
  let session = loadSession();
  let cart = loadCart();

  let ui = {
    view: "customer", // "customer" | "restaurant" | "admin"
    activeFilter: "all",
    searchQuery: "",
    sortBy: "popular",
    selectedPickupId: state.pickupPoints[0]?.id || "block-a",
    activeAuthTab: "customer",
    custAuthMode: "login",
    restAuthMode: "login",
    restTab: "production",
    adminTab: "orders",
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
     Storage Helpers
     ------------------------------------------------------------------------ */
  function clone(obj) {
    return JSON.parse(JSON.stringify(obj));
  }

  function loadState() {
    try {
      const saved = localStorage.getItem(STORAGE_KEY);
      if (saved) {
        const parsed = JSON.parse(saved);
        if (parsed && Array.isArray(parsed.menuItems) && Array.isArray(parsed.orders)) {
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
    const el = document.createElement("div");
    el.className = `toast ${type}`;
    el.textContent = msg;
    stack.appendChild(el);
    setTimeout(() => {
      el.style.opacity = "0";
      el.style.transform = "translateY(8px)";
      el.style.transition = "all 0.2s ease";
      setTimeout(() => el.remove(), 220);
    }, 3200);
  }

  function getSelectedPickup() {
    return state.pickupPoints.find(p => p.id === ui.selectedPickupId) || state.pickupPoints[0];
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

  /* Deterministic crisp SVG QR-style matrix for pickup passes */
  function buildQrSvg(code) {
    const size = 11;
    let seed = 0;
    for (let i = 0; i < code.length; i++) seed = (seed * 31 + code.charCodeAt(i)) >>> 0;
    const cells = [];
    for (let r = 0; r < size; r++) {
      for (let c = 0; c < size; c++) {
        const isFinder =
          (r < 3 && c < 3) ||
          (r < 3 && c >= size - 3) ||
          (r >= size - 3 && c < 3);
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
    const diff = Math.max(0, cutoffTarget - Date.now());
    const h = String(Math.floor(diff / 3600000)).padStart(2, "0");
    const m = String(Math.floor((diff % 3600000) / 60000)).padStart(2, "0");
    const s = String(Math.floor((diff % 60000) / 1000)).padStart(2, "0");
    const el = $("#cutoffCountdown");
    if (el) el.textContent = diff > 0 ? `Cutoff in ${h}:${m}:${s}` : "Cutoff reached · Batch locked";
  }

  /* ------------------------------------------------------------------------
     View Switching & Header Rendering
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
    renderAll();
    window.scrollTo({ top: 0, behavior: "smooth" });
  }

  function renderHeader() {
    $("#topCutoffText").textContent = state.settings.cutoffTimeLabel;
    $("#topPickupText").textContent = state.settings.pickupWindowLabel.split("–")[0].trim();
    const pickup = getSelectedPickup();
    $("#selectedPickupName").textContent = pickup ? pickup.name : "Select Pickup";
    $("#activeKitchenName").textContent = state.settings.activeKitchenName;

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
      authLabel.textContent = "Partner";
      banner.classList.remove("hidden");
      $("#roleBannerBadge").textContent = "RESTAURANT";
      $("#roleBannerText").textContent = `Signed in as ${session.name}`;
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
    if (count > 0 && ui.view === "customer") {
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
     Customer View Rendering
     ------------------------------------------------------------------------ */
  function renderHeroAndMess() {
    $("#messDateLabel").textContent = getTodayLabel();
    const chips = state.messMenu.map(item =>
      item.keep
        ? `<span class="mess-chip">✓ ${esc(item.name)}</span>`
        : `<span class="mess-chip replace">✕ ${esc(item.name)}</span>`
    );
    chips.push(`<a href="#menuSection" class="mess-chip upgrade-pill">+ Upgrade with ₹59 side</a>`);
    $("#heroMessChips").innerHTML = chips.join("");

    // Live batch progress anchored to flagship dish
    const heroItem = state.menuItems[0];
    const booked = heroItem ? heroItem.batchBooked : 0;
    const cap = state.settings.batchTripCap || 60;
    const min = state.settings.batchMin || 34;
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
    $("#ribbonPortions").textContent = booked;

    // Reorder strip for signed-in / returning customers
    const lastOrder = session && session.role === "customer"
      ? state.orders.find(o => o.customerPhone === session.phone && o.status !== "Cancelled")
      : state.orders.find(o => o.status === "Collected");
    const reorderSec = $("#reorderSection");
    if (lastOrder && lastOrder.items && lastOrder.items[0]) {
      const first = lastOrder.items[0];
      reorderSec.classList.remove("hidden");
      $("#reorderTitle").textContent = `Reorder your last favorite: ${first.name} (${first.qty}×)`;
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
    let list = [...state.menuItems];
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
    if (!el) return;
    el.innerHTML = state.pickupPoints.map(p => `
      <div class="pickup-chip-card ${p.id === ui.selectedPickupId ? "active" : ""}" data-select-pickup="${esc(p.id)}">
        <strong>${esc(p.name)}</strong>
        <span>${esc(p.window)} · ${esc(p.staff)}</span>
      </div>
    `).join("");
  }

  /* ------------------------------------------------------------------------
     Cart Drawer & Checkout
     ------------------------------------------------------------------------ */
  function updateCartQty(dishId, delta) {
    const dish = state.menuItems.find(m => m.id === dishId);
    if (!dish || !dish.available) return;
    const next = Math.max(0, (cart[dishId] || 0) + delta);
    if (next === 0) delete cart[dishId];
    else cart[dishId] = Math.min(next, 10);
    saveCart();
    renderHeader();
    renderMenuGrid();
    renderCartDrawer();
    if (delta > 0 && next === 1) {
      showToast(`Added ${dish.name} to your dinner upgrade`, "success");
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
    const pickup = getSelectedPickup();
    $("#cartDrawerPickup").textContent = `${pickup.name} · ${pickup.window}`;

    const entries = Object.entries(cart).filter(([, q]) => q > 0);
    if (!entries.length) {
      body.innerHTML = `
        <div class="cart-empty">
          <div class="cart-empty-icon">
            <svg viewBox="0 0 24 24" width="30" height="30" fill="none" stroke="currentColor" stroke-width="2"><path d="M6 2L3 6v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2V6l-3-4z"/><line x1="3" y1="6" x2="21" y2="6"/><path d="M16 10a4 4 0 0 1-8 0"/></svg>
          </div>
          <h4>Your plate is still waiting</h4>
          <p class="muted">Add a hot 150 g paneer or dal makhani side to upgrade tonight's mess dinner.</p>
          <button class="btn-primary btn-sm" type="button" id="emptyCartBrowseBtn">Browse Tonight's Sides</button>
        </div>`;
      footer.classList.add("hidden");
      const stickyCta = $("#cartStickyCta");
      if (stickyCta) stickyCta.classList.add("hidden");
      const btn = $("#emptyCartBrowseBtn");
      if (btn) btn.onclick = () => { closeCart(); location.hash = "#menuSection"; };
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

    // Smart cross-sell pairings not yet in cart
    const suggestions = state.menuItems
      .filter(d => d.available && !cart[d.id] && d.price <= 45)
      .slice(0, 2);
    const upsellHtml = suggestions.length ? `
      <div class="upsell-box">
        <div class="upsell-title">COMPLETE YOUR PLATE</div>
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
    const stickyCta = $("#cartStickyCta");
    if (stickyCta) stickyCta.classList.remove("hidden");

    // Pre-fill pickup dropdown & customer profile
    const sel = $("#checkoutPickup");
    sel.innerHTML = state.pickupPoints.map(p =>
      `<option value="${esc(p.id)}" ${p.id === ui.selectedPickupId ? "selected" : ""}>${esc(p.name)}</option>`
    ).join("");
    if (session && session.role === "customer") {
      if (!$("#checkoutName").value) $("#checkoutName").value = session.name || "";
      if (!$("#checkoutPhone").value) $("#checkoutPhone").value = session.phone || "";
      if (!$("#checkoutRoom").value) $("#checkoutRoom").value = session.room || "";
    }

    $("#cartBillSummary").innerHTML = `
      <div class="bill-row"><span>Item total</span><span>${fmtINR(subtotal)}</span></div>
      <div class="bill-row"><span>Shared campus drop (8 PM)</span><span class="text-success"><strong>FREE</strong></span></div>
      <div class="bill-row"><span>Insulated packaging</span><span>Included</span></div>
      <div class="bill-row"><span>Est. savings vs full delivery</span><span class="text-success">−${fmtINR(saved)}</span></div>
      <div class="bill-row total"><span>To Pay</span><span>${fmtINR(subtotal)}</span></div>
    `;
    $("#placeOrderText").textContent = `Reserve My Side · ${fmtINR(subtotal)}`;
  }

  function placeOrder() {
    const entries = Object.entries(cart).filter(([, q]) => q > 0);
    if (!entries.length) return;

    const name = ($("#checkoutName").value || "").trim() || "Campus Student";
    const phone = ($("#checkoutPhone").value || "").trim().replace(/\D/g, "");
    if (phone.length < 10) {
      showToast("Please enter a valid 10-digit mobile number for your pickup pass.", "error");
      $("#checkoutPhone").focus();
      return;
    }
    const pickupId = $("#checkoutPickup").value;
    const pickup = state.pickupPoints.find(p => p.id === pickupId) || state.pickupPoints[0];
    const room = ($("#checkoutRoom").value || "").trim() || "—";
    const payMethod = ($('input[name="payMethod"]:checked')?.value) || "UPI (GPay / PhonePe)";

    const orderItems = entries.map(([id, qty]) => {
      const d = state.menuItems.find(m => m.id === id);
      if (d) d.batchBooked += qty;
      return { id, name: d ? d.name : id, qty, price: d ? d.price : 0 };
    });

    const total = orderItems.reduce((s, i) => s + i.qty * i.price, 0);
    const code = generatePickupCode();

    const order = {
      id: code,
      customerName: name,
      customerPhone: phone,
      pickupId: pickup.id,
      pickupName: pickup.name,
      room,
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
    saveCart();
    ui.selectedPickupId = pickup.id;
    ui.lastTicketId = code;

    closeCart();
    renderAll();
    showToast(`Reserved! Your pickup code is ${code}`, "success");
    openTicketModal(code);
  }

  /* ------------------------------------------------------------------------
     Dish Detail Modal
     ------------------------------------------------------------------------ */
  function openDishModal(dishId) {
    const d = state.menuItems.find(m => m.id === dishId);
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
        <p class="muted" style="margin:6px 0 12px;">${esc(d.desc)}</p>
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
    const codeToShow = initialCode || ui.lastTicketId || (state.orders[0]?.id);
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
        <div style="font-weight:700;font-size:0.9rem;">${esc(order.pickupName)} · 8:00 PM Window</div>
        <div class="muted" style="font-size:0.8rem;">${esc(order.customerName)} · Room ${esc(order.room)} · Payment: <strong>${esc(order.paymentStatus)}</strong></div>
      </div>
      ${trackerHtml}
      <div class="bill-summary" style="margin-top:12px;">
        ${order.items.map(i => `<div class="bill-row"><span>${i.qty}× ${esc(i.name)}</span><span>${fmtINR(i.qty * i.price)}</span></div>`).join("")}
        <div class="bill-row total"><span>Total (${esc(order.paymentMethod)})</span><span>${fmtINR(order.total)}</span></div>
      </div>
      ${order.status === "Reserved" ? `<button class="btn-outline-danger btn-block btn-sm" type="button" id="cancelMyOrderBtn">Cancel Reservation (Before 3 PM)</button>` : ""}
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
     Pickup Modal
     ------------------------------------------------------------------------ */
  function openPickupModal() {
    $("#pickupModal").classList.remove("hidden");
    $("#pickupOptionsList").innerHTML = state.pickupPoints.map(p => `
      <button type="button" class="pickup-opt-btn ${p.id === ui.selectedPickupId ? "active" : ""}" data-pick-modal="${esc(p.id)}">
        <div>
          <strong style="display:block;">${esc(p.name)}</strong>
          <span class="muted" style="font-size:0.8rem;">${esc(p.window)} · ${esc(p.staff)}</span>
        </div>
        <span style="color:var(--orange);font-weight:800;">${p.id === ui.selectedPickupId ? "Selected" : "Select"}</span>
      </button>
    `).join("");
    $$("[data-pick-modal]").forEach(btn => {
      btn.onclick = () => {
        ui.selectedPickupId = btn.dataset.pickModal;
        $("#pickupModal").classList.add("hidden");
        renderHeader();
        renderPickupPreview();
        renderCartDrawer();
        showToast(`Pickup set to ${getSelectedPickup().name}`, "success");
      };
    });
  }

  /* ------------------------------------------------------------------------
     3-Role Auth Modal (Customer · Restaurant · Admin)
     ------------------------------------------------------------------------ */
  function openAuthModal(tab = "customer") {
    ui.activeAuthTab = tab;
    $("#authErrorBox").classList.add("hidden");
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
      const user = { role: "customer", name, phone, pass, hostel, room: "" };
      state.users.push(user);
      saveState();
      saveSession({ role: "customer", name, phone, hostel, room: "" });
      closeAuthModal();
      showToast(`Welcome, ${name}! Account created.`, "success");
      setView("customer");
    } else {
      const found = state.users.find(u => u.role === "customer" && u.phone === phone);
      if (found && found.pass !== pass) return showAuthError("Incorrect password for this customer account.");
      const userObj = found || { role: "customer", name: "Student " + phone.slice(-4), phone, hostel: "Hostel Block A", room: "" };
      saveSession({ role: "customer", name: userObj.name, phone: userObj.phone, hostel: userObj.hostel, room: userObj.room });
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
      if (!bizName) return showAuthError("Enter your kitchen or restaurant name.");
      if (pass.length < 4) return showAuthError("Choose a password with at least 4 characters.");
      const newPartner = {
        role: "restaurant",
        name: bizName,
        email: id,
        phone: id.replace(/\D/g, ""),
        pass,
        kitchenId: bizName.toLowerCase().replace(/[^a-z0-9]+/g, "-")
      };
      state.users.push(newPartner);
      saveState();
      saveSession({ role: "restaurant", name: bizName, email: id, kitchenId: newPartner.kitchenId });
      closeAuthModal();
      showToast(`Registered ${bizName}! Welcome to Partner Portal.`, "success");
      setView("restaurant");
    } else {
      const found = state.users.find(u =>
        u.role === "restaurant" &&
        ((u.email && u.email.toLowerCase() === id) || (u.phone && u.phone === id.replace(/\D/g, ""))) &&
        u.pass === pass
      );
      if (!found) return showAuthError("Invalid restaurant credentials. Check your email/mobile and password.");
      saveSession({ role: "restaurant", name: found.name, email: found.email, kitchenId: found.kitchenId });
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
  function buildScannerPanel(containerId) {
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
              ${buildScannerChipsHtml(containerId)}
            </div>
          </div>
        </div>
      </div>
    `;
  }

  function buildScannerChipsHtml(containerId) {
    return state.orders.map(o => `
      <button type="button" class="chip" data-quick-scan="${esc(o.id)}" data-scan-target="${containerId}">
        ${esc(o.id)} · <span class="status-pill ${getStatusClass(o.status)}" style="padding:1px 6px;">${esc(o.status)}</span>
      </button>
    `).join("");
  }

  function bindScannerChips(containerId, verifyFn) {
    $$(`[data-scan-target="${containerId}"]`).forEach(el => {
      el.onclick = () => verifyFn(el.dataset.quickScan);
    });
  }

  function bindScannerPanel(containerId) {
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
        chipsWrap.innerHTML = buildScannerChipsHtml(containerId);
        bindScannerChips(containerId, verify);
      }
      showToast(`${order.id} marked Collected!`, "success");
      renderHeader();
      renderMenuGrid();
      if (ui.view === "restaurant") renderRestKpis();
      if (ui.view === "admin") renderAdminKpis();
    };

    btn.onclick = () => verify();
    input.onkeydown = e => { if (e.key === "Enter") verify(); };
    bindScannerChips(containerId, verify);
  }

  /* ------------------------------------------------------------------------
     Restaurant Partner Dashboard
     ------------------------------------------------------------------------ */
  function renderRestKpis() {
    const activeOrders = state.orders.filter(o => o.status !== "Cancelled");
    const totalBatchPortions = state.menuItems.reduce((s, m) => s + Number(m.batchBooked || 0), 0);
    const totalOrderPortions = activeOrders.reduce((s, o) => s + o.items.reduce((a, i) => a + i.qty, 0), 0);
    const estPayout = state.menuItems.reduce((s, m) => s + Number(m.batchBooked || 0) * Number(m.kitchenPayout || state.settings.defaultKitchenPayout), 0);
    const readyCount = state.orders.filter(o => o.status === "Ready").length;
    const collectedCount = state.orders.filter(o => o.status === "Collected").length;

    $("#restKpiGrid").innerHTML = `
      <div class="kpi-card accent">
        <div class="kpi-label">Total Batch Portions</div>
        <div class="kpi-value">${totalBatchPortions}</div>
        <div class="kpi-foot">${totalOrderPortions} in live pickup queue (${activeOrders.length} orders)</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-label">Est. Full-Batch Payout</div>
        <div class="kpi-value">${fmtINR(estPayout)}</div>
        <div class="kpi-foot">All-in packaging included</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-label">Ready for Dispatch</div>
        <div class="kpi-value">${readyCount}</div>
        <div class="kpi-foot">Dispatch target 7:15 PM</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-label">Reconciled Pickups</div>
        <div class="kpi-value">${collectedCount}</div>
        <div class="kpi-foot">Verified via single-use code</div>
      </div>
    `;
  }

  function renderRestaurantView() {
    $("#restDashTitle").textContent = session?.name || state.settings.activeKitchenName;
    $$("[data-rest-tab]").forEach(t => t.classList.toggle("active", t.dataset.restTab === ui.restTab));
    renderRestKpis();

    const content = $("#restTabContent");
    if (ui.restTab === "production") {
      content.innerHTML = `
        <div class="panel-card">
          <div class="panel-head">
            <h3>Confirmed Production Sheet · Tonight's Dinner</h3>
            <button class="btn-primary btn-sm" type="button" id="batchConfirmAllBtn">Confirm All Reserved Orders</button>
          </div>
          <div class="production-grid">
            ${state.menuItems.map(m => {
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
        state.orders.forEach(o => { if (o.status === "Reserved") { o.status = "Confirmed"; count++; } });
        saveState();
        showToast(count ? `Confirmed ${count} reserved orders for cooking!` : "No reserved orders pending.", "success");
        renderRestaurantView();
      };
    } else if (ui.restTab === "orders") {
      content.innerHTML = `
        <div class="panel-card">
          <div class="panel-head"><h3>Incoming Order Queue</h3></div>
          <div class="table-wrap">
            <table class="data-table">
              <thead><tr><th>Code</th><th>Student</th><th>Items</th><th>Pickup</th><th>Payment</th><th>Status</th></tr></thead>
              <tbody>
                ${state.orders.map(o => `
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
                `).join("")}
              </tbody>
            </table>
          </div>
        </div>
      `;
      $$("[data-order-status]").forEach(sel => {
        sel.onchange = () => {
          const order = state.orders.find(o => o.id === sel.dataset.orderStatus);
          if (order) {
            order.status = sel.value;
            saveState();
            showToast(`${order.id} updated to ${sel.value}`, "success");
            renderRestKpis();
          }
        };
      });
    } else if (ui.restTab === "scanner") {
      content.innerHTML = buildScannerPanel("restScan");
      bindScannerPanel("restScan");
    } else if (ui.restTab === "menu") {
      content.innerHTML = `
        <div class="panel-card">
          <div class="panel-head"><h3>Your Dishes &amp; Availability</h3></div>
          <div class="table-wrap">
            <table class="data-table">
              <thead><tr><th>Dish</th><th>Portion</th><th>Student Price</th><th>Your Payout</th><th>Availability</th></tr></thead>
              <tbody>
                ${state.menuItems.map(m => `
                  <tr>
                    <td><strong>${esc(m.name)}</strong></td>
                    <td>${esc(m.portion)}</td>
                    <td>${fmtINR(m.price)}</td>
                    <td>${fmtINR(m.kitchenPayout)}</td>
                    <td>
                      <button type="button" class="btn-secondary btn-sm" data-toggle-avail="${esc(m.id)}">
                        ${m.available ? "● Available" : "○ Sold Out"}
                      </button>
                    </td>
                  </tr>
                `).join("")}
              </tbody>
            </table>
          </div>
        </div>
        <div class="panel-card">
          <div class="panel-head"><h3>Submit Bulk Quote (30 / 60 / 100 Portions)</h3></div>
          <form id="restQuoteForm" class="two-col-form">
            <div class="field"><label>Dish Name (150 g spec)</label><input id="qItemName" required placeholder="e.g. Shahi Paneer Masala" /></div>
            <div class="field"><label>Max Daily Capacity</label><input id="qMaxCap" type="number" min="20" value="100" required /></div>
            <div class="field"><label>Rate @ 30 portions (₹)</label><input id="qRate30" type="number" value="50" required /></div>
            <div class="field"><label>Rate @ 60 portions (₹)</label><input id="qRate60" type="number" value="46" required /></div>
            <div class="field"><label>Rate @ 100 portions (₹)</label><input id="qRate100" type="number" value="42" required /></div>
            <div class="field"><label>Order Cutoff Time</label><input id="qCutoff" value="3:00 PM" required /></div>
            <div style="grid-column:1 / -1;"><button class="btn-primary btn-sm" type="submit">Submit Quote to Admin</button></div>
          </form>
        </div>
      `;
      $$("[data-toggle-avail]").forEach(b => {
        b.onclick = () => {
          const item = state.menuItems.find(m => m.id === b.dataset.toggleAvail);
          if (item) {
            item.available = !item.available;
            saveState();
            renderMenuGrid();
            renderRestaurantView();
            showToast(`${item.name} marked ${item.available ? "Available" : "Sold Out"}`, "info");
          }
        };
      });
      $("#restQuoteForm").onsubmit = e => {
        e.preventDefault();
        state.quotes.unshift({
          id: "QT-" + Math.floor(200 + Math.random() * 799),
          kitchenName: session?.name || "Partner Kitchen",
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
     Admin Command Center + Unit Economics Simulator
     ------------------------------------------------------------------------ */
  function renderAdminKpis() {
    const active = state.orders.filter(o => o.status !== "Cancelled");
    const revenue = active.reduce((s, o) => s + o.total, 0);
    const totalPortions = active.reduce((s, o) => s + o.items.reduce((a, i) => a + i.qty, 0), 0);
    const uniqueStudents = new Set(active.map(o => o.customerPhone)).size;
    const collected = state.orders.filter(o => o.status === "Collected").length;
    const pendingQuotes = state.quotes.filter(q => q.status === "Pending Review").length;

    $("#adminIdentityLabel").textContent = session?.phone || state.adminAuth.phone;
    $("#adminKpiGrid").innerHTML = `
      <div class="kpi-card accent">
        <div class="kpi-label">Demo Order GMV</div>
        <div class="kpi-value">${fmtINR(revenue)}</div>
        <div class="kpi-foot">${active.length} active · ${totalPortions} portions</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-label">Unique Students</div>
        <div class="kpi-value">${uniqueStudents}</div>
        <div class="kpi-foot">Distinct phone records</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-label">Collected Orders</div>
        <div class="kpi-value">${collected} / ${active.length}</div>
        <div class="kpi-foot">Reconciled via QR pass</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-label">Pending Kitchen Quotes</div>
        <div class="kpi-value">${pendingQuotes}</div>
        <div class="kpi-foot">Flagship batch: ${state.menuItems[0]?.batchBooked || 0}/${state.settings.batchTripCap}</div>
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
      content.innerHTML = `
        <div class="panel-card">
          <div class="panel-head">
            <h3>All Reservations &amp; Orders</h3>
            <div style="display:flex;gap:8px;flex-wrap:wrap;">
              <button class="btn-secondary btn-sm" type="button" id="adminConfirmAllBtn">Confirm All Reserved</button>
              <button class="btn-outline-danger btn-sm" type="button" id="adminFailBatchBtn">Simulate Missed Minimum</button>
            </div>
          </div>
          <div class="table-wrap">
            <table class="data-table">
              <thead><tr><th>Code</th><th>Customer</th><th>Phone</th><th>Items</th><th>Total</th><th>Pickup</th><th>Payment</th><th>Status</th></tr></thead>
              <tbody>
                ${state.orders.map(o => `
                  <tr>
                    <td><strong>${esc(o.id)}</strong></td>
                    <td>${esc(o.customerName)}<br/><span class="muted" style="font-size:0.74rem;">Room ${esc(o.room)}</span></td>
                    <td>${esc(o.customerPhone)}</td>
                    <td>${esc(o.items.map(i => `${i.qty}× ${i.name}`).join(", "))}</td>
                    <td><strong>${fmtINR(o.total)}</strong></td>
                    <td>${esc(o.pickupName)}</td>
                    <td>${esc(o.paymentStatus)}</td>
                    <td>
                      <select class="mini-select" data-admin-status="${esc(o.id)}">
                        ${STATUS_FLOW.map(s => `<option value="${s}" ${o.status === s ? "selected" : ""}>${s}</option>`).join("")}
                      </select>
                    </td>
                  </tr>
                `).join("")}
              </tbody>
            </table>
          </div>
        </div>
      `;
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
        state.orders.forEach(o => { if (o.status === "Reserved") { o.status = "Confirmed"; c++; } });
        saveState();
        showToast(c ? `Confirmed ${c} orders.` : "Nothing to confirm.", "success");
        renderAdminView();
      };
      $("#adminFailBatchBtn").onclick = () => {
        let c = 0;
        state.orders.forEach(o => {
          if (o.status === "Reserved") {
            o.status = "Cancelled";
            o.paymentStatus = o.paymentMethod === "Pay at Pickup" ? "No Charge" : "Refund Initiated (Demo)";
            c++;
          }
        });
        saveState();
        showToast(c ? `Simulated missed batch: cancelled ${c} reserved orders.` : "No Reserved orders to cancel.", "info");
        renderAdminView();
      };
    } else if (ui.adminTab === "scanner") {
      content.innerHTML = buildScannerPanel("adminScan");
      bindScannerPanel("adminScan");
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
              <div class="bill-summary" style="margin-top:12px;">
                <div class="bill-row"><span>Student collections (${s.portions} × ${fmtINR(s.price)})</span><span>${fmtINR(res.rev)}</span></div>
                <div class="bill-row"><span>Kitchen payout (${s.portions} × ${fmtINR(s.payout)})</span><span>−${fmtINR(res.kitchen)}</span></div>
                <div class="bill-row"><span>Payment &amp; issue allowance (${s.portions} × ${fmtINR(s.varCost)})</span><span>−${fmtINR(res.variable)}</span></div>
                <div class="bill-row"><span>Delivery (${res.trips} × ${fmtINR(s.tripCost)}) + Staff (${fmtINR(res.staff)})</span><span>−${fmtINR(res.delivery + res.staff)}</span></div>
                <div class="bill-row total"><span>Contribution (before fixed dev &amp; taxes)</span><span>${fmtINR(res.contribution)}</span></div>
              </div>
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
      content.innerHTML = `
        <div class="panel-card">
          <div class="panel-head"><h3>Update Tonight's Verified Mess Menu</h3></div>
          <div class="two-col-form">
            ${state.messMenu.map((m, idx) => `
              <div style="display:flex;gap:8px;align-items:center;">
                <input type="text" value="${esc(m.name)}" data-mess-idx="${idx}" style="flex:1;padding:9px 12px;border:1.5px solid var(--border-strong);border-radius:10px;" />
                <button type="button" class="chip ${m.keep ? "" : "active"}" data-mess-toggle="${idx}">${m.keep ? "Keep" : "Replace"}</button>
              </div>
            `).join("")}
          </div>
          <button class="btn-primary btn-sm" style="margin-top:14px;" id="saveMessBtn" type="button">Save Mess Menu to Storefront</button>
        </div>
        <div class="panel-card">
          <div class="panel-head"><h3>Add New Menu Side</h3></div>
          <form id="adminAddDishForm" class="two-col-form">
            <div class="field"><label>Dish Name</label><input id="newDishName" required placeholder="e.g. Palak Paneer" /></div>
            <div class="field"><label>Portion</label><input id="newDishPortion" value="150 g" required /></div>
            <div class="field"><label>Student Price (₹)</label><input id="newDishPrice" type="number" value="59" required /></div>
            <div class="field"><label>Kitchen Payout (₹)</label><input id="newDishPayout" type="number" value="46" required /></div>
            <div class="field" style="grid-column:1 / -1;"><label>Short Appetizing Description</label><input id="newDishDesc" required placeholder="Creamy spinach gravy with fresh soft cottage cheese cubes." /></div>
            <div style="grid-column:1 / -1;"><button class="btn-primary btn-sm" type="submit">+ Add Side to Menu</button></div>
          </form>
        </div>
        <div class="panel-card">
          <div class="panel-head"><h3>Manage Existing Dishes</h3></div>
          <div class="table-wrap">
            <table class="data-table">
              <thead><tr><th>Dish</th><th>Price</th><th>Payout</th><th>Booked</th><th>Status</th><th>Action</th></tr></thead>
              <tbody>
                ${state.menuItems.map(m => `
                  <tr>
                    <td><strong>${esc(m.name)}</strong> (${esc(m.portion)})</td>
                    <td>${fmtINR(m.price)}</td>
                    <td>${fmtINR(m.kitchenPayout)}</td>
                    <td>${m.batchBooked}</td>
                    <td><span class="status-pill ${m.available ? "st-collected" : "st-cancelled"}">${m.available ? "Live" : "Sold Out"}</span></td>
                    <td><button class="btn-secondary btn-sm" type="button" data-admin-toggle-dish="${esc(m.id)}">${m.available ? "Mark Sold Out" : "Enable"}</button></td>
                  </tr>
                `).join("")}
              </tbody>
            </table>
          </div>
        </div>
      `;
      $("#saveMessBtn").onclick = () => {
        $$("[data-mess-idx]").forEach(inp => { state.messMenu[Number(inp.dataset.messIdx)].name = inp.value.trim(); });
        saveState();
        renderHeroAndMess();
        showToast("Mess menu updated on homepage!", "success");
      };
      $$("[data-mess-toggle]").forEach(b => {
        b.onclick = () => {
          const i = Number(b.dataset.messToggle);
          state.messMenu[i].keep = !state.messMenu[i].keep;
          saveState();
          renderAdminView();
        };
      });
      $("#adminAddDishForm").onsubmit = e => {
        e.preventDefault();
        const name = $("#newDishName").value.trim();
        state.menuItems.push({
          id: "dish-" + Date.now(),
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
        saveState();
        renderMenuGrid();
        renderAdminView();
        showToast(`${name} added to live menu!`, "success");
      };
      $$("[data-admin-toggle-dish]").forEach(b => {
        b.onclick = () => {
          const d = state.menuItems.find(x => x.id === b.dataset.adminToggleDish);
          if (d) { d.available = !d.available; saveState(); renderMenuGrid(); renderAdminView(); }
        };
      });
    } else if (ui.adminTab === "quotes") {
      content.innerHTML = `
        <div class="panel-card">
          <div class="panel-head"><h3>Partner Kitchen Quotes</h3></div>
          <div class="table-wrap">
            <table class="data-table">
              <thead><tr><th>Quote ID</th><th>Kitchen</th><th>Item</th><th>30 / 60 / 100 Rate</th><th>Cap</th><th>Status</th><th>Action</th></tr></thead>
              <tbody>
                ${state.quotes.map(q => `
                  <tr>
                    <td><strong>${esc(q.id)}</strong></td>
                    <td>${esc(q.kitchenName)}</td>
                    <td>${esc(q.itemName)}</td>
                    <td>${fmtINR(q.rate30)} / ${fmtINR(q.rate60)} / ${fmtINR(q.rate100)}</td>
                    <td>${q.maxCapacity}</td>
                    <td><span class="status-pill ${q.status === "Approved" ? "st-collected" : q.status === "Rejected" ? "st-cancelled" : "st-reserved"}">${esc(q.status)}</span></td>
                    <td style="display:flex;gap:6px;">
                      <button class="btn-secondary btn-sm" type="button" data-quote-act="Approved" data-quote-id="${esc(q.id)}">Approve</button>
                      <button class="btn-outline-danger btn-sm" type="button" data-quote-act="Rejected" data-quote-id="${esc(q.id)}">Reject</button>
                    </td>
                  </tr>
                `).join("")}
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
            if (q.status === "Approved") state.settings.activeKitchenName = q.kitchenName;
            saveState();
            renderAdminView();
            showToast(`Quote ${q.id} marked ${q.status}`, "success");
          }
        };
      });
    } else if (ui.adminTab === "settings") {
      content.innerHTML = `
        <div class="panel-card">
          <div class="panel-head"><h3>Pilot &amp; Cutoff Settings</h3></div>
          <form id="adminSettingsForm" class="two-col-form">
            <div class="field"><label>Active Kitchen Name</label><input id="setKitchen" value="${esc(state.settings.activeKitchenName)}" /></div>
            <div class="field"><label>Cutoff Display Time</label><input id="setCutoff" value="${esc(state.settings.cutoffTimeLabel)}" /></div>
            <div class="field"><label>Pickup Window</label><input id="setWindow" value="${esc(state.settings.pickupWindowLabel)}" /></div>
            <div class="field"><label>Batch Minimum (Portions)</label><input id="setMin" type="number" value="${state.settings.batchMin}" /></div>
            <div style="grid-column:1 / -1;display:flex;gap:10px;flex-wrap:wrap;">
              <button class="btn-primary btn-sm" type="submit">Save Settings</button>
              <button class="btn-outline-danger btn-sm" type="button" id="resetDemoDataBtn">Reset All Demo Data</button>
            </div>
          </form>
        </div>
      `;
      $("#adminSettingsForm").onsubmit = e => {
        e.preventDefault();
        state.settings.activeKitchenName = $("#setKitchen").value.trim();
        state.settings.cutoffTimeLabel = $("#setCutoff").value.trim();
        state.settings.pickupWindowLabel = $("#setWindow").value.trim();
        state.settings.batchMin = Number($("#setMin").value) || 34;
        saveState();
        renderHeader();
        renderHeroAndMess();
        showToast("Settings saved!", "success");
      };
      $("#resetDemoDataBtn").onclick = () => {
        state = clone(window.CAMPUS_SEED);
        cart = {};
        saveState();
        saveCart();
        renderAll();
        showToast("Demo data restored to defaults.", "info");
      };
    }
  }

  function exportOrdersCsv() {
    const header = ["Code", "Customer", "Phone", "Room", "Pickup", "Items", "TotalINR", "PaymentMethod", "PaymentStatus", "OrderStatus"];
    const rows = state.orders.map(o => [
      o.id,
      o.customerName,
      o.customerPhone,
      o.room,
      o.pickupName,
      o.items.map(i => `${i.qty}x ${i.name}`).join(" | "),
      o.total,
      o.paymentMethod,
      o.paymentStatus,
      o.status
    ].map(v => `"${String(v ?? "").replace(/"/g, '""')}"`).join(","));
    const csv = [header.join(","), ...rows].join("\n");
    const blob = new Blob([csv], { type: "text/csv;charset=utf-8;" });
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
    // Scroll shadow
    window.addEventListener("scroll", () => {
      $("#siteHeader").classList.toggle("scrolled", window.scrollY > 12);
    }, { passive: true });

    // Delegate click events for dynamic elements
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

      const pickupCard = e.target.closest("[data-select-pickup]");
      if (pickupCard) {
        ui.selectedPickupId = pickupCard.dataset.selectPickup;
        renderHeader();
        renderPickupPreview();
        showToast(`Pickup desk set to ${getSelectedPickup().name}`, "success");
      }
    });

    // Header actions
    $("#brandLogo").onclick = (e) => { e.preventDefault(); setView("customer"); };
    $("#locationPill").onclick = openPickupModal;
    $("#cartTriggerBtn").onclick = openCart;
    $("#mobileCartOpenBtn").onclick = openCart;
    $("#closeCartBtn").onclick = closeCart;
    $("#cartBackdrop").onclick = closeCart;
    $("#placeOrderBtn").onclick = placeOrder;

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
      else {
        if (confirm(`Signed in as ${session.name}. Do you want to sign out?`)) signOut();
      }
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
    $("#menuSearchInput").oninput = e => {
      ui.searchQuery = e.target.value;
      renderMenuGrid();
    };
    $("#menuSortSelect").onchange = e => {
      ui.sortBy = e.target.value;
      renderMenuGrid();
    };
    $("#resetFilterBtn").onclick = () => {
      ui.activeFilter = "all";
      ui.searchQuery = "";
      $("#menuSearchInput").value = "";
      $$("#filterChips .chip").forEach(c => c.classList.toggle("active", c.dataset.filter === "all"));
      renderMenuGrid();
    };

    // Payment method radio styling
    $$("#paymentOptions .pay-opt").forEach(lbl => {
      lbl.onclick = () => {
        $$("#paymentOptions .pay-opt").forEach(x => x.classList.remove("active"));
        lbl.classList.add("active");
        lbl.querySelector("input").checked = true;
      };
    });

    // Modals close buttons & backdrop clicks
    $("#closeAuthBtn").onclick = closeAuthModal;
    $("#closeDishModalBtn").onclick = () => $("#dishModal").classList.add("hidden");
    $("#closeTicketModalBtn").onclick = () => $("#ticketModal").classList.add("hidden");
    $("#closePickupModalBtn").onclick = () => $("#pickupModal").classList.add("hidden");

    ["authModal", "dishModal", "ticketModal", "pickupModal"].forEach(id => {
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
        $("#restSubmitBtn").textContent = ui.restAuthMode === "signup" ? "Register Kitchen Partner" : "Sign In to Partner Portal";
      };
    });
    $("#customerAuthForm").onsubmit = handleCustomerAuth;
    $("#restaurantAuthForm").onsubmit = handleRestaurantAuth;
    $("#adminAuthForm").onsubmit = handleAdminAuth;

    $("#demoCustomerBtn").onclick = () => {
      const demo = state.users.find(u => u.role === "customer");
      saveSession({ role: "customer", name: demo.name, phone: demo.phone, hostel: demo.hostel, room: demo.room });
      closeAuthModal();
      showToast(`Signed in as ${demo.name} (Demo Student)`, "success");
      setView("customer");
    };

    // Dashboard tab switchers
    $$("[data-rest-tab]").forEach(t => {
      t.onclick = () => { ui.restTab = t.dataset.restTab; renderRestaurantView(); };
    });
    $$("[data-admin-tab]").forEach(t => {
      t.onclick = () => { ui.adminTab = t.dataset.adminTab; renderAdminView(); };
    });

    // Escape closes modals/drawers
    document.addEventListener("keydown", e => {
      if (e.key === "Escape") {
        closeCart();
        closeAuthModal();
        $("#dishModal").classList.add("hidden");
        $("#ticketModal").classList.add("hidden");
        $("#pickupModal").classList.add("hidden");
      }
    });
  }

  /* ------------------------------------------------------------------------
     Boot
     ------------------------------------------------------------------------ */
  initEvents();
  updateCountdown();
  setInterval(updateCountdown, 1000);
  renderAll();
})();
