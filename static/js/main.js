/* ============================================================
   СОЧИДОМ — main.js
   ============================================================ */

document.addEventListener('DOMContentLoaded', () => {

  /* ── HEADER SCROLL ──────────────────────────────────────── */
  const header = document.querySelector('.header');
  window.addEventListener('scroll', () => {
    header.classList.toggle('scrolled', window.scrollY > 10);
  }, { passive: true });

  /* ── MOBILE MENU ────────────────────────────────────────── */
  const burger      = document.querySelector('.burger');
  const mobileMenu  = document.querySelector('.mobile-menu');
  const mobileLinks = mobileMenu ? mobileMenu.querySelectorAll('.mobile-menu__link') : [];

  if (burger && mobileMenu) {
    burger.addEventListener('click', () => {
      const open = mobileMenu.classList.toggle('open');
      burger.classList.toggle('open', open);
      document.body.style.overflow = open ? 'hidden' : '';
    });
    mobileLinks.forEach(link => {
      link.addEventListener('click', () => {
        mobileMenu.classList.remove('open');
        burger.classList.remove('open');
        document.body.style.overflow = '';
      });
    });
  }

  /* ── SMOOTH SCROLL ──────────────────────────────────────── */
  document.querySelectorAll('a[href^="#"]').forEach(a => {
    a.addEventListener('click', e => {
      const target = document.querySelector(a.getAttribute('href'));
      if (!target) return;
      e.preventDefault();
      const offset = 80;
      window.scrollTo({ top: target.offsetTop - offset, behavior: 'smooth' });
    });
  });

  /* ── APARTMENT FILTER TABS ──────────────────────────────── */
  const filterTabs = document.querySelectorAll('.filter-tab');
  const aptCards   = document.querySelectorAll('.apt-card');
  const apartmentsEmpty = document.getElementById('apartments-empty');
  const searchFields = {
    guests: document.getElementById('h-guests'),
    rooms: document.getElementById('h-rooms'),
    district: document.getElementById('h-district'),
    budget: document.getElementById('h-budget'),
  };

  const activeApartmentFilters = {
    type: 'all',
    guests: null,
    district: 'all',
    budget: null,
  };

  const applyApartmentFilters = () => {
    let visibleCount = 0;
    aptCards.forEach(card => {
      const typeMatch = activeApartmentFilters.type === 'all' || card.dataset.type === activeApartmentFilters.type;
      const guestMatch = !activeApartmentFilters.guests || Number(card.dataset.guests) >= activeApartmentFilters.guests;
      const districtMatch = activeApartmentFilters.district === 'all' || card.dataset.district === activeApartmentFilters.district;
      const budgetMatch = !activeApartmentFilters.budget || Number(card.dataset.price) <= activeApartmentFilters.budget;
      const show = typeMatch && guestMatch && districtMatch && budgetMatch;
      card.classList.toggle('hidden', !show);
      if (show) visibleCount += 1;
    });
    apartmentsEmpty && apartmentsEmpty.classList.toggle('hidden', visibleCount > 0);
  };

  filterTabs.forEach(tab => {
    tab.addEventListener('click', () => {
      filterTabs.forEach(t => t.classList.remove('active'));
      tab.classList.add('active');
      activeApartmentFilters.type = tab.dataset.filter;
      if (searchFields.rooms) searchFields.rooms.value = tab.dataset.filter;
      applyApartmentFilters();
    });
  });

  /* ── FAQ ACCORDION ──────────────────────────────────────── */
  document.querySelectorAll('.faq-question').forEach(btn => {
    btn.addEventListener('click', () => {
      const item   = btn.closest('.faq-item');
      const isOpen = item.classList.contains('open');
      document.querySelectorAll('.faq-item.open').forEach(i => i.classList.remove('open'));
      if (!isOpen) item.classList.add('open');
    });
  });

  /* ── DISTRICT TABS ──────────────────────────────────────── */
  const districtTabs   = document.querySelectorAll('.district-tab');
  const districtPanels = document.querySelectorAll('.district-panel');

  districtTabs.forEach(tab => {
    tab.addEventListener('click', () => {
      const target = tab.dataset.district;
      districtTabs.forEach(t => t.classList.remove('active'));
      districtPanels.forEach(p => p.classList.remove('active'));
      tab.classList.add('active');
      const panel = document.querySelector(`.district-panel[data-district="${target}"]`);
      if (panel) panel.classList.add('active');
    });
  });

  /* ── REVIEWS SLIDER ─────────────────────────────────────── */
  const slider     = document.querySelector('.reviews-slider');
  const sliderWrap = document.querySelector('.reviews-slider-wrap');
  const prevBtn    = document.querySelector('.slider-btn--prev');
  const nextBtn    = document.querySelector('.slider-btn--next');
  const dots       = document.querySelectorAll('.slider-dot');

  if (slider && sliderWrap) {
    let current = 0;
    const cards = slider.querySelectorAll('.review-card');
    const visible = () => window.innerWidth >= 900 ? 3 : window.innerWidth >= 640 ? 2 : 1;
    const maxIdx  = () => Math.max(0, cards.length - visible());

    const updateSlider = () => {
      const cardW   = cards[0].offsetWidth + 24; // gap 24px
      slider.style.transform = `translateX(-${current * cardW}px)`;
      dots.forEach((d, i) => d.classList.toggle('active', i === current));
    };

    const goTo = idx => {
      current = Math.max(0, Math.min(idx, maxIdx()));
      updateSlider();
    };

    prevBtn && prevBtn.addEventListener('click', () => goTo(current - 1));
    nextBtn && nextBtn.addEventListener('click', () => goTo(current + 1));
    dots.forEach((d, i) => d.addEventListener('click', () => goTo(i)));

    // Touch swipe
    let startX = 0;
    sliderWrap.addEventListener('touchstart', e => { startX = e.touches[0].clientX; }, { passive: true });
    sliderWrap.addEventListener('touchend',   e => {
      const dx = startX - e.changedTouches[0].clientX;
      if (Math.abs(dx) > 40) goTo(dx > 0 ? current + 1 : current - 1);
    });

    // Auto-advance
    let autoTimer = setInterval(() => goTo(current >= maxIdx() ? 0 : current + 1), 5000);
    sliderWrap.addEventListener('mouseenter', () => clearInterval(autoTimer));
    sliderWrap.addEventListener('mouseleave', () => {
      autoTimer = setInterval(() => goTo(current >= maxIdx() ? 0 : current + 1), 5000);
    });

    window.addEventListener('resize', () => { goTo(0); }, { passive: true });
    updateSlider();
  }

  /* ── COUNTDOWN TIMER ────────────────────────────────────── */
  const timerEls = {
    h: document.getElementById('timer-h'),
    m: document.getElementById('timer-m'),
    s: document.getElementById('timer-s'),
  };

  if (timerEls.h) {
    // Сброс каждые сутки в полночь
    const pad = n => String(n).padStart(2, '0');
    const tick = () => {
      const now  = new Date();
      const end  = new Date(now); end.setHours(23, 59, 59, 0);
      const diff = Math.max(0, Math.floor((end - now) / 1000));
      timerEls.h.textContent = pad(Math.floor(diff / 3600));
      timerEls.m.textContent = pad(Math.floor((diff % 3600) / 60));
      timerEls.s.textContent = pad(diff % 60);
    };
    tick();
    setInterval(tick, 1000);
  }

  /* ── BOOKING WIZARD ─────────────────────────────────────── */
  let wizardStep = 0;
  const panels     = document.querySelectorAll('.wizard-panel');
  const stepBtns   = document.querySelectorAll('.wizard-step');
  const formData   = {};

  const showStep = n => {
    panels.forEach((p, i) => p.classList.toggle('active', i === n));
    stepBtns.forEach((s, i) => {
      s.classList.toggle('active', i === n);
      s.classList.toggle('done',   i < n);
    });
    wizardStep = n;
  };

  document.querySelectorAll('[data-wizard-next]').forEach(btn => {
    btn.addEventListener('click', () => {
      // gather current panel inputs
      const panel = panels[wizardStep];
      panel.querySelectorAll('input, select').forEach(el => {
        if (el.name) formData[el.name] = el.value;
      });
      if (wizardStep < panels.length - 1) showStep(wizardStep + 1);
    });
  });

  document.querySelectorAll('[data-wizard-back]').forEach(btn => {
    btn.addEventListener('click', () => {
      if (wizardStep > 0) showStep(wizardStep - 1);
    });
  });

  /* ── BOOKING FORM SUBMIT ────────────────────────────────── */
  const bookingForm = document.getElementById('booking-form');
  if (bookingForm) {
    bookingForm.addEventListener('submit', async e => {
      e.preventDefault();
      const submitBtn = bookingForm.querySelector('[type="submit"]');
      submitBtn.disabled = true;
      submitBtn.textContent = 'Отправляем…';
      try {
        const res  = await fetch('/booking', { method: 'POST', body: new FormData(bookingForm) });
        const data = await res.json();
        showToast(data.message || 'Заявка принята!');
        bookingForm.reset();
        showStep(0);
      } catch {
        showToast('Ошибка. Позвоните нам напрямую.', true);
      } finally {
        submitBtn.disabled = false;
        submitBtn.textContent = 'Отправить';
      }
    });
  }

  /* ── HERO SEARCH QUICK FORM ─────────────────────────────── */
  const heroSearchBtn = document.getElementById('hero-search-btn');
  if (heroSearchBtn) {
    heroSearchBtn.addEventListener('click', () => {
      const checkin  = document.getElementById('h-checkin')?.value;
      const checkout = document.getElementById('h-checkout')?.value;
      const guests   = Number(searchFields.guests?.value || 0);
      const rooms    = searchFields.rooms?.value || 'all';
      const district = searchFields.district?.value || 'all';
      const budget   = searchFields.budget?.value || 'all';

      activeApartmentFilters.type = rooms;
      activeApartmentFilters.guests = guests || null;
      activeApartmentFilters.district = district;
      activeApartmentFilters.budget = budget === 'all' ? null : Number(budget);
      filterTabs.forEach(tab => tab.classList.toggle('active', tab.dataset.filter === rooms));
      applyApartmentFilters();

      if (checkin) {
        const wCheckin = document.getElementById('w-checkin');
        if (wCheckin) wCheckin.value = checkin;
      }
      if (checkout) {
        const wCheckout = document.getElementById('w-checkout');
        if (wCheckout) wCheckout.value = checkout;
      }
      const wGuests = document.getElementById('w-guests');
      if (wGuests && guests) wGuests.value = String(Math.min(guests, 6));
      const wRooms = document.getElementById('w-rooms');
      if (wRooms) wRooms.value = rooms === 'all' ? 'any' : rooms;
      const wDistrict = document.getElementById('w-district');
      if (wDistrict) wDistrict.value = district === 'all' ? 'any' : district;
      const wBudget = document.getElementById('w-budget');
      if (wBudget && budget !== 'all') {
        wBudget.value = Number(budget) <= 5000 ? '3-5k' : Number(budget) <= 8000 ? '5-8k' : '8k+';
      }

      const target = document.getElementById('apartments');
      if (target) window.scrollTo({ top: target.offsetTop - 80, behavior: 'smooth' });
    });
  }

  document.querySelectorAll('[data-filter-district]').forEach(btn => {
    btn.addEventListener('click', () => {
      activeApartmentFilters.district = btn.dataset.filterDistrict;
      if (searchFields.district) searchFields.district.value = btn.dataset.filterDistrict;
      applyApartmentFilters();
    });
  });

  /* ── FAVORITE TOGGLE ────────────────────────────────────── */
  document.querySelectorAll('.apt-card__favorite').forEach(btn => {
    btn.addEventListener('click', e => {
      e.stopPropagation();
      btn.classList.toggle('active');
      btn.textContent = btn.classList.contains('active') ? '❤️' : '🤍';
    });
  });

  /* ── COOKIE BANNER ──────────────────────────────────────── */
  const cookieBanner = document.getElementById('cookie-banner');
  const cookieAccept = document.getElementById('cookie-accept');
  if (cookieBanner && !localStorage.getItem('cookie_ok')) {
    cookieBanner.classList.remove('hidden');
  }
  cookieAccept && cookieAccept.addEventListener('click', () => {
    localStorage.setItem('cookie_ok', '1');
    cookieBanner.classList.add('hidden');
  });

  /* ── TOAST ──────────────────────────────────────────────── */
  const toastEl = document.getElementById('toast');
  function showToast(msg, isError = false) {
    if (!toastEl) return;
    toastEl.textContent = (isError ? '⚠️ ' : '✅ ') + msg;
    toastEl.style.background = isError ? '#EF4444' : '#10B981';
    toastEl.classList.remove('hidden');
    setTimeout(() => toastEl.classList.add('hidden'), 4000);
  }

  /* ── DATE MIN FOR INPUTS ────────────────────────────────── */
  const today = new Date().toISOString().split('T')[0];
  document.querySelectorAll('input[type="date"]').forEach(inp => {
    inp.min = today;
    if (!inp.value) inp.value = today;
  });

  // Checkout min = checkin
  const checkinInputs  = document.querySelectorAll('[id$="checkin"]');
  const checkoutInputs = document.querySelectorAll('[id$="checkout"]');
  checkinInputs.forEach((inp, i) => {
    inp.addEventListener('change', () => {
      if (checkoutInputs[i]) checkoutInputs[i].min = inp.value;
    });
  });

  /* ── COUNT-UP ANIMATION ─────────────────────────────────── */
  const statVals = document.querySelectorAll('.stat-card__val[data-target]');
  const observer = new IntersectionObserver(entries => {
    entries.forEach(entry => {
      if (!entry.isIntersecting) return;
      const el     = entry.target;
      const target = parseInt(el.dataset.target, 10);
      const suffix = el.dataset.suffix || '';
      let start    = 0;
      const step   = Math.ceil(target / 60);
      const timer  = setInterval(() => {
        start = Math.min(start + step, target);
        el.textContent = start.toLocaleString('ru') + suffix;
        if (start >= target) clearInterval(timer);
      }, 25);
      observer.unobserve(el);
    });
  }, { threshold: .5 });
  statVals.forEach(el => observer.observe(el));

  /* ── DEAL CARD BOOK BTN ─────────────────────────────────── */
  document.querySelectorAll('[data-scroll-to]').forEach(btn => {
    btn.addEventListener('click', () => {
      const target = document.getElementById(btn.dataset.scrollTo);
      if (target) window.scrollTo({ top: target.offsetTop - 80, behavior: 'smooth' });
    });
  });

  showStep(0);
});
