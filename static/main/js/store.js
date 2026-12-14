// Storefront interactions for main app (bag counter, product gallery, quantity, filters)
document.addEventListener("DOMContentLoaded", () => {
  const siteHeader = document.getElementById("site-header");
  if (siteHeader) {
    const syncHeaderOnScroll = () => {
      const scrolled = window.scrollY > 24;
      siteHeader.classList.toggle("bg-transparent", !scrolled);
      siteHeader.classList.toggle("bg-[#F8F3F1]/85", scrolled);
      siteHeader.classList.toggle("backdrop-blur-md", scrolled);
    };
    syncHeaderOnScroll();
    window.addEventListener("scroll", syncHeaderOnScroll, { passive: true });
  }

  const BAG_KEY = "sety_discreet_bag";

  function getBag() {
    try {
      return JSON.parse(localStorage.getItem(BAG_KEY) || "[]");
    } catch {
      return [];
    }
  }

  function saveBag(items) {
    localStorage.setItem(BAG_KEY, JSON.stringify(items));
    updateBagBadge();

  // Wishlist heart toggles (persisted in localStorage)
  const WISHLIST_KEY = "sety_wishlist";
  function getWishlist() {
    try {
      return JSON.parse(localStorage.getItem(WISHLIST_KEY) || "[]");
    } catch {
      return [];
    }
  }

  function syncWishlistUI() {
    const saved = getWishlist();
    document.querySelectorAll("[data-wishlist-toggle]").forEach((btn) => {
      const isSaved = saved.includes(btn.dataset.productId);
      btn.setAttribute("aria-pressed", String(isSaved));
      btn.classList.toggle("text-[#9E2A52]", isSaved);
      const svg = btn.querySelector("svg");
      if (svg) svg.setAttribute("fill", isSaved ? "currentColor" : "none");
    });
  }

  syncWishlistUI();

  document.querySelectorAll("[data-wishlist-toggle]").forEach((btn) => {
    btn.addEventListener("click", (e) => {
      e.preventDefault();
      e.stopPropagation();
      const id = btn.dataset.productId;
      const name = btn.dataset.productName;
      let saved = getWishlist();
      const exists = saved.includes(id);
      saved = exists ? saved.filter((item) => item !== id) : [...saved, id];
      localStorage.setItem(WISHLIST_KEY, JSON.stringify(saved));
      syncWishlistUI();
      if (window.SetyToast) {
        window.SetyToast(exists ? `Removed ${name} from wishlist` : `Saved ${name} to wishlist`);
      }
    });
  });
  }

  function updateBagBadge() {
    const items = getBag();
    const total = items.reduce((sum, item) => sum + (item.qty || 1), 0);
    document.querySelectorAll("[data-bag-count]").forEach((el) => {
      el.textContent = total;
      el.classList.toggle("hidden", total === 0);
    });
  }

  updateBagBadge();

  // Wishlist heart toggles (persisted in localStorage)
  const WISHLIST_KEY = "sety_wishlist";
  function getWishlist() {
    try {
      return JSON.parse(localStorage.getItem(WISHLIST_KEY) || "[]");
    } catch {
      return [];
    }
  }

  function syncWishlistUI() {
    const saved = getWishlist();
    document.querySelectorAll("[data-wishlist-toggle]").forEach((btn) => {
      const isSaved = saved.includes(btn.dataset.productId);
      btn.setAttribute("aria-pressed", String(isSaved));
      btn.classList.toggle("text-[#9E2A52]", isSaved);
      const svg = btn.querySelector("svg");
      if (svg) svg.setAttribute("fill", isSaved ? "currentColor" : "none");
    });
  }

  syncWishlistUI();

  document.querySelectorAll("[data-wishlist-toggle]").forEach((btn) => {
    btn.addEventListener("click", (e) => {
      e.preventDefault();
      e.stopPropagation();
      const id = btn.dataset.productId;
      const name = btn.dataset.productName;
      let saved = getWishlist();
      const exists = saved.includes(id);
      saved = exists ? saved.filter((item) => item !== id) : [...saved, id];
      localStorage.setItem(WISHLIST_KEY, JSON.stringify(saved));
      syncWishlistUI();
      if (window.SetyToast) {
        window.SetyToast(exists ? `Removed ${name} from wishlist` : `Saved ${name} to wishlist`);
      }
    });
  });

  // Add to bag buttons (product cards & detail page) — store minimal {id, qty, color}
  document.querySelectorAll("[data-add-to-bag]").forEach((btn) => {
    btn.addEventListener("click", (e) => {
      e.preventDefault();
      const id = Number(btn.dataset.productId);
      const name = btn.dataset.productName;
      const qtyInput = document.getElementById("detail-qty-input");
      const qty = qtyInput ? Math.max(1, Number(qtyInput.value || 1)) : 1;
      const activeColorBtn = document.querySelector("[data-color-option].is-selected");
      const color = activeColorBtn ? activeColorBtn.dataset.colorOption : "Default";

      const bag = getBag();
      const existing = bag.find((item) => Number(item.id) === id && item.color === color);
      if (existing) {
        existing.qty += qty;
      } else {
        bag.push({ id, qty, color });
      }
      saveBag(bag);

      if (window.SetyToast) {
        window.SetyToast(`Added ${qty}× ${name} to your discreet bag`);
      }
    });
  });

  // Product detail gallery thumbnail switcher
  const mainImg = document.getElementById("detail-main-image");
  document.querySelectorAll("[data-gallery-thumb]").forEach((thumb) => {
    thumb.addEventListener("click", () => {
      if (!mainImg) return;
      mainImg.src = thumb.dataset.galleryThumb;
      if (thumb.dataset.galleryAlt) {
        mainImg.alt = thumb.dataset.galleryAlt;
      }
      document.querySelectorAll("[data-gallery-thumb]").forEach((t) => {
        t.classList.remove("ring-2", "ring-[#242027]");
      });
      thumb.classList.add("ring-2", "ring-[#242027]");
    });
  });

  // Color selector pills
  document.querySelectorAll("[data-color-option]").forEach((pill) => {
    pill.addEventListener("click", () => {
      document.querySelectorAll("[data-color-option]").forEach((p) => {
        p.classList.remove("is-selected", "bg-[#242027]", "text-[#FFEFF4]", "border-[#242027]");
        p.classList.add("bg-[#F8F3F1]", "text-[#242027]", "border-[#E8DCE0]");
      });
      pill.classList.add("is-selected", "bg-[#242027]", "text-[#FFEFF4]", "border-[#242027]");
      pill.classList.remove("bg-[#F8F3F1]", "border-[#E8DCE0]");
    });
  });

  // Quantity stepper on product detail
  const qtyInput = document.getElementById("detail-qty-input");
  document.querySelectorAll("[data-qty-step]").forEach((btn) => {
    btn.addEventListener("click", () => {
      if (!qtyInput) return;
      const step = Number(btn.dataset.qtyStep);
      const max = Number(qtyInput.max || 99);
      const next = Math.min(max, Math.max(1, Number(qtyInput.value || 1) + step));
      qtyInput.value = next;
    });
  });

  // Mobile full-screen sidebar modal & dedicated phone categories modal
  const menuBtn = document.getElementById("mobile-menu-btn");
  const mobileMenu = document.getElementById("mobile-nav-drawer");
  const mobileCloseBtn = document.getElementById("mobile-menu-close");
  const mobileCatTrigger = document.getElementById("mobile-categories-trigger");
  const mobileCatModal = document.getElementById("mobile-categories-modal");
  const mobileCatBack = document.getElementById("mobile-categories-back");
  const mobileCatClose = document.getElementById("mobile-categories-close");

  function openMobileMenu() {
    if (!mobileMenu) return;
    mobileMenu.classList.remove("hidden");
    document.body.classList.add("overflow-hidden");
    if (menuBtn) menuBtn.setAttribute("aria-expanded", "true");
  }

  function closeMobileMenu() {
    if (!mobileMenu) return;
    mobileMenu.classList.add("hidden");
    document.body.classList.remove("overflow-hidden");
    if (menuBtn) menuBtn.setAttribute("aria-expanded", "false");
  }

  if (menuBtn && mobileMenu) {
    menuBtn.addEventListener("click", () => {
      if (mobileMenu.classList.contains("hidden")) {
        openMobileMenu();
      } else {
        closeMobileMenu();
      }
    });
  }

  if (mobileCloseBtn) {
    mobileCloseBtn.addEventListener("click", closeMobileMenu);
  }

  if (mobileCatTrigger && mobileCatModal) {
    mobileCatTrigger.addEventListener("click", () => {
      mobileCatModal.classList.remove("hidden");
      document.body.classList.add("overflow-hidden");
    });
  }

  if (mobileCatBack && mobileCatModal) {
    mobileCatBack.addEventListener("click", () => {
      mobileCatModal.classList.add("hidden");
    });
  }

  if (mobileCatClose && mobileCatModal) {
    mobileCatClose.addEventListener("click", () => {
      mobileCatModal.classList.add("hidden");
      closeMobileMenu();
    });
  }

  // Desktop Categories Mega-Modal (hover or click)
  const catTrigger = document.getElementById("categories-modal-trigger");
  const catModal = document.getElementById("categories-mega-modal");
  const catClose = document.getElementById("categories-modal-close");
  let catCloseTimer = null;

  function openCatModal() {
    if (!catModal) return;
    clearTimeout(catCloseTimer);
    catModal.classList.remove("hidden");
    if (catTrigger) catTrigger.setAttribute("aria-expanded", "true");
  }

  function scheduleCloseCatModal() {
    if (!catModal) return;
    catCloseTimer = setTimeout(() => {
      catModal.classList.add("hidden");
      if (catTrigger) catTrigger.setAttribute("aria-expanded", "false");
    }, 180);
  }

  if (catTrigger && catModal) {
    catTrigger.addEventListener("mouseenter", openCatModal);
    catTrigger.addEventListener("mouseleave", scheduleCloseCatModal);
    catTrigger.addEventListener("click", () => {
      if (catModal.classList.contains("hidden")) {
        openCatModal();
      } else {
        catModal.classList.add("hidden");
        catTrigger.setAttribute("aria-expanded", "false");
      }
    });

    catModal.addEventListener("mouseenter", () => clearTimeout(catCloseTimer));
    catModal.addEventListener("mouseleave", scheduleCloseCatModal);
  }

  if (catClose && catModal) {
    catClose.addEventListener("click", () => {
      catModal.classList.add("hidden");
      if (catTrigger) catTrigger.setAttribute("aria-expanded", "false");
    });
  }

  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape") {
      if (catModal && !catModal.classList.contains("hidden")) {
        catModal.classList.add("hidden");
        if (catTrigger) catTrigger.setAttribute("aria-expanded", "false");
      }
      if (mobileCatModal && !mobileCatModal.classList.contains("hidden")) {
        mobileCatModal.classList.add("hidden");
      }
      if (mobileMenu && !mobileMenu.classList.contains("hidden")) {
        closeMobileMenu();
      }
    }
  });

  // Hero product carousel (5 featured or 5 most recent products)
  const heroSlides = Array.from(document.querySelectorAll("[data-hero-slide]"));
  const heroDots = Array.from(document.querySelectorAll("[data-hero-dot]"));
  if (heroSlides.length > 1) {
    let activeSlide = 0;

    function showHeroSlide(index) {
      activeSlide = (index + heroSlides.length) % heroSlides.length;
      heroSlides.forEach((slide, i) => {
        slide.classList.toggle("hidden", i !== activeSlide);
      });
      heroDots.forEach((dot, i) => {
        dot.classList.toggle("bg-[#242027]", i === activeSlide);
        dot.classList.toggle("bg-[#242027]/20", i !== activeSlide);
      });
    }

    heroDots.forEach((dot) => {
      dot.addEventListener("click", () => {
        showHeroSlide(Number(dot.dataset.heroDot || 0));
      });
    });

    setInterval(() => {
      showHeroSlide(activeSlide + 1);
    }, 5000);
  }

  // Shop auto-submit sort/checkboxes & mobile filter toggle
  document.querySelectorAll("[data-auto-submit]").forEach((el) => {
    el.addEventListener("change", () => {
      const form = el.closest("form");
      if (form) form.submit();
    });
  });

  const shopFilterToggle = document.getElementById("shop-filter-toggle");
  const shopFilterPanel = document.getElementById("shop-filter-panel");
  if (shopFilterToggle && shopFilterPanel) {
    shopFilterToggle.addEventListener("click", () => {
      const isHidden = shopFilterPanel.classList.contains("hidden");
      shopFilterPanel.classList.toggle("hidden", !isHidden);
      shopFilterPanel.classList.toggle("flex", isHidden);
      shopFilterToggle.setAttribute("aria-expanded", String(isHidden));
    });
  }

  // Clear bag after order confirmation
  if (document.querySelector("[data-clear-bag]")) {
    localStorage.removeItem(BAG_KEY);
    updateBagBadge();
  }

  function formatKes(amount) {
    return `KES ${Number(amount || 0).toLocaleString("en-KE")}`;
  }

  // Render Cart Page (/cart/) using authoritative backend /api/cart-summary/
  const cartContainer = document.getElementById("cart-items-container");
  const cartFilledState = document.getElementById("cart-filled-state");
  const cartEmptyState = document.getElementById("cart-empty-state");
  const proceedBtn = document.getElementById("proceed-to-checkout-btn");

  async function renderCartPage() {
    if (!cartContainer || !cartFilledState) return;
    const bag = getBag();
    if (bag.length === 0) {
      cartFilledState.classList.add("hidden");
      if (cartEmptyState) cartEmptyState.classList.remove("hidden");
      return;
    }

    const summaryUrl = cartFilledState.dataset.cartSummaryUrl;
    const csrfToken = cartFilledState.dataset.csrfToken;
    let data;
    try {
      const resp = await fetch(summaryUrl, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "X-CSRFToken": csrfToken || "",
        },
        body: JSON.stringify({ items: bag }),
      });
      data = await resp.json();
    } catch {
      return;
    }

    const items = data.items || [];
    const hasItems = items.length > 0;
    cartFilledState.classList.toggle("hidden", !hasItems);
    if (cartEmptyState) cartEmptyState.classList.toggle("hidden", hasItems);
    if (!hasItems) return;

    cartContainer.innerHTML = "";
    items.forEach((item, index) => {
      const row = document.createElement("div");
      row.className = "py-5 flex items-center gap-4 sm:gap-6";
      row.innerHTML = `
        <a href="${item.url || '#'}" class="h-24 w-20 shrink-0 rounded-2xl bg-[#FFEFF4] p-2 overflow-hidden flex items-center justify-center">
          ${item.image ? `<img src="${item.image}" alt="${item.name}" class="h-full w-full object-contain">` : ""}
        </a>
        <div class="flex-1 min-w-0">
          <a href="${item.url || '#'}" class="font-serif text-xl font-medium text-[#242027] hover:text-[#9E2A52] transition-colors block truncate">
            ${item.name}
          </a>
          <p class="text-xs text-[#6E6573] mt-0.5">
            ${item.color && item.color !== "Default" ? `${item.color} • ` : ""}${formatKes(item.unit_price_kes)}
          </p>
          <div class="mt-3 flex items-center gap-4">
            <div class="inline-flex items-center rounded-full border border-[#242027]/15 px-1.5 py-0.5">
              <button type="button" data-cart-dec="${index}" aria-label="Decrease quantity" class="h-7 w-7 text-sm font-semibold text-[#242027] cursor-pointer">−</button>
              <span class="w-6 text-center text-xs font-semibold text-[#242027]">${item.qty}</span>
              <button type="button" data-cart-inc="${index}" aria-label="Increase quantity" class="h-7 w-7 text-sm font-semibold text-[#242027] cursor-pointer">+</button>
            </div>
            <button type="button" data-cart-remove="${index}" class="text-xs text-[#6E6573] underline underline-offset-4 hover:text-[#9E2A52] cursor-pointer">
              Remove
            </button>
          </div>
        </div>
        <div class="text-right shrink-0">
          <span class="text-sm sm:text-base font-semibold text-[#242027]">${formatKes(item.line_total_kes)}</span>
        </div>
      `;
      cartContainer.appendChild(row);
    });

    const subtotalEl = document.getElementById("cart-subtotal");
    const totalEl = document.getElementById("cart-total");
    const deliveryNoteEl = document.getElementById("cart-delivery-note");
    if (subtotalEl) subtotalEl.textContent = formatKes(data.subtotal_kes);
    if (deliveryNoteEl) {
      deliveryNoteEl.textContent = data.subtotal_kes >= 8000 ? "Free delivery unlocked" : "From KES 300 at checkout";
    }
    if (totalEl) totalEl.textContent = formatKes(data.subtotal_kes);

    if (proceedBtn) {
      const baseCheckoutUrl = proceedBtn.dataset.checkoutUrl || "/checkout/";
      proceedBtn.href = `${baseCheckoutUrl}?items=${encodeURIComponent(JSON.stringify(bag))}`;
    }

    cartContainer.querySelectorAll("[data-cart-dec]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const idx = Number(btn.dataset.cartDec);
        const current = getBag();
        if (!current[idx]) return;
        if (current[idx].qty > 1) {
          current[idx].qty -= 1;
        } else {
          current.splice(idx, 1);
        }
        saveBag(current);
        renderCartPage();
      });
    });

    cartContainer.querySelectorAll("[data-cart-inc]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const idx = Number(btn.dataset.cartInc);
        const current = getBag();
        if (!current[idx]) return;
        current[idx].qty += 1;
        saveBag(current);
        renderCartPage();
      });
    });

    cartContainer.querySelectorAll("[data-cart-remove]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const idx = Number(btn.dataset.cartRemove);
        const current = getBag();
        current.splice(idx, 1);
        saveBag(current);
        renderCartPage();
      });
    });
  }

  renderCartPage();

  // Checkout Page (/checkout/): redirect with ?items= if visited directly without query param,
  // and update delivery fee preview from server-rendered subtotal
  const checkoutForm = document.getElementById("checkout-form");
  const checkoutSummaryBox = document.getElementById("checkout-summary-box");

  if (checkoutForm) {
    const bag = getBag();
    const hasServerItems = checkoutForm.dataset.hasItems === "1";
    const params = new URLSearchParams(window.location.search);

    if (!hasServerItems && !params.has("items") && bag.length > 0) {
      params.set("items", JSON.stringify(bag));
      window.location.replace(`${window.location.pathname}?${params.toString()}`);
    }

    const subtotal = Number(checkoutSummaryBox ? checkoutSummaryBox.dataset.subtotalKes : 0);

    function refreshDeliveryDisplay() {
      const selectedZone = checkoutForm.querySelector("[data-delivery-zone]:checked");
      const zoneVal = selectedZone ? selectedZone.value : "nairobi";
      let deliveryFee = zoneVal === "countrywide" ? 450 : 300;
      if (subtotal >= 8000 || subtotal === 0) deliveryFee = 0;

      const feeEl = document.getElementById("checkout-delivery-fee");
      const totEl = document.getElementById("checkout-total");
      if (feeEl) feeEl.textContent = deliveryFee === 0 && subtotal > 0 ? "Free" : formatKes(deliveryFee);
      if (totEl) totEl.textContent = formatKes(subtotal + deliveryFee);
    }

    checkoutForm.querySelectorAll("[data-delivery-zone]").forEach((radio) => {
      radio.addEventListener("change", refreshDeliveryDisplay);
    });
  }
});
