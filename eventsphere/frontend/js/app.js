// app.js — Frontend logic wired to Flask backend via api.js

// ─── INIT ────────────────────────────────────────────────────
window.onload = async () => {
  updateNavForAuth();
  await loadAndRenderEvents();
  setupCategoryPills();
  setupTabs();
  setupSearch();
  if (isAdmin()) await loadAdminData();
};

window.addEventListener('scroll', () => {
  document.getElementById('navbar').classList.toggle('scrolled', window.scrollY > 60);
});

// ─── AUTH STATE ──────────────────────────────────────────────
function updateNavForAuth() {
  const user = getUser();
  const loginBtn  = document.getElementById('nav-login-btn');
  const userMenu  = document.getElementById('nav-user-menu');
  const userName  = document.getElementById('nav-user-name');
  const adminLink = document.getElementById('nav-admin-link');

  if (user) {
    if (loginBtn)  loginBtn.style.display  = 'none';
    if (userMenu)  userMenu.style.display  = 'flex';
    if (userName)  userName.textContent    = user.name.split(' ')[0];
    if (adminLink) adminLink.style.display = user.role === 'admin' ? 'block' : 'none';
  } else {
    if (loginBtn)  loginBtn.style.display  = '';
    if (userMenu)  userMenu.style.display  = 'none';
    if (adminLink) adminLink.style.display = 'none';
  }
}

// ─── EVENTS ──────────────────────────────────────────────────
let allEvents = [];

async function loadAndRenderEvents(filters = {}) {
  const grid = document.getElementById('events-grid');
  if (grid) grid.innerHTML = '<div style="color:var(--text-muted);padding:20px">Loading events...</div>';
  try {
    const data = await apiGetEvents(filters);
    allEvents = data.events || [];
    renderEvents(allEvents);
  } catch (err) {
    console.error(err);
    if (grid) grid.innerHTML = '<div style="color:var(--accent);padding:20px">Could not load events. Make sure the backend is running on port 5000.</div>';
  }
}

function renderEvents(events) {
  const grid = document.getElementById('events-grid');
  if (!grid) return;
  if (!events.length) {
    grid.innerHTML = '<div style="color:var(--text-muted);padding:20px">No events found.</div>';
    return;
  }
  grid.innerHTML = events.map(e => eventCardHTML(e)).join('');
}

function eventCardHTML(e) {
  const pct        = e.percent_full || 0;
  const seatsLeft  = e.seats_left   || 0;
  const seatsClass = seatsLeft === 0 ? 'full' : seatsLeft < 20 ? 'low' : '';
  const seatsText  = seatsLeft === 0 ? 'Sold Out' : seatsLeft < 20 ? `${seatsLeft} left` : `${seatsLeft} available`;
  const badgeMap   = { trending: 'badge-trending', live: 'badge-live', new: 'badge-new', 'sold-out': 'badge-sold-out' };
  const badgeLbl   = { trending: '🔥 Trending', live: '⚡ Hot', new: '✨ New', 'sold-out': '🔒 Sold Out' };
  const badge      = e.badge || 'new';

  return `
  <div class="event-card" onclick="openBookingModal('${e.id}','${e.title}','${e.price_display}','${e.date} · ${e.time}','${e.venue}','${e.image_url || ''}')">
    <div class="event-card-img">
      ${e.image_url ? `<img src="${e.image_url}" alt="${e.title}" loading="lazy">` : ''}
      <div class="event-overlay"></div>
      <div class="badge ${badgeMap[badge] || 'badge-new'}">${badgeLbl[badge] || '✨ New'}</div>
      <div class="event-fav" onclick="toggleFav(event,this)"><i class="fa-regular fa-heart"></i></div>
      <div class="event-date-chip"><i class="fa-regular fa-calendar"></i> ${e.date}</div>
    </div>
    <div class="event-card-body">
      <div class="event-category">${e.category}</div>
      <div class="event-title">${e.title}</div>
      <div class="event-meta">
        <div class="event-meta-item"><i class="fa-solid fa-clock"></i> ${e.time}</div>
        <div class="event-meta-item"><i class="fa-solid fa-location-dot"></i> ${e.venue}</div>
        <div class="event-meta-item"><i class="fa-solid fa-users"></i> ${e.booked.toLocaleString()} attending · ${pct}% full</div>
      </div>
      <div class="progress-bar-wrap"><div class="progress-bar" style="width:${pct}%"></div></div>
    </div>
    <div class="event-card-footer">
      <div class="event-price">
        ${e.price === 0
          ? '<span class="free">Free</span>'
          : `<span class="amount">${e.price_display}</span><span class="period">/person</span>`}
      </div>
      <div class="seats-badge ${seatsClass}"><div class="dot"></div>${seatsText}</div>
    </div>
  </div>`;
}

// ─── SEARCH ──────────────────────────────────────────────────
function setupSearch() {
  const input = document.getElementById('search-input');
  if (!input) return;
  let timer;
  input.addEventListener('input', () => {
    clearTimeout(timer);
    timer = setTimeout(() => loadAndRenderEvents({ search: input.value.trim() }), 400);
  });
}

// ─── CATEGORY FILTER ─────────────────────────────────────────
function setupCategoryPills() {
  document.querySelectorAll('.category-pill').forEach(p => {
    p.addEventListener('click', function () {
      document.querySelectorAll('.category-pill').forEach(x => x.classList.remove('active'));
      this.classList.add('active');
      const label = this.textContent.trim();
      const category = label.toLowerCase().includes('all') ? '' : label.replace(/^[^\w]+/, '').trim();
      loadAndRenderEvents({ category });
      showToast(`Filtered: ${label}`, 'info');
    });
  });
}

function setupTabs() {
  document.querySelectorAll('.tab').forEach(t => {
    t.addEventListener('click', function () {
      this.closest('.tabs').querySelectorAll('.tab').forEach(x => x.classList.remove('active'));
      this.classList.add('active');
      const lbl = this.textContent.toLowerCase();
      loadAndRenderEvents(lbl === 'free' ? { free: true } : {});
    });
  });
}

// ─── BOOKING MODAL ───────────────────────────────────────────
let currentBooking = { eventId: null, general: 1, vip: 0, priceNum: 0 };

function openBookingModal(eventId, title, price, dateVenue, venue, img) {
  if (!isLoggedIn()) {
    showToast('Please login to book tickets', 'error');
    openModal('login-modal');
    return;
  }
  currentBooking.eventId  = eventId;
  currentBooking.general  = 1;
  currentBooking.vip      = 0;
  const priceNum = parseInt((price + '').replace(/[^\d]/g, '')) || 0;
  currentBooking.priceNum = priceNum;

  document.getElementById('modal-event-title').textContent = title;
  document.getElementById('modal-event-sub').textContent   = `${dateVenue} · ${venue}`;

  document.getElementById('booking-modal-body').innerHTML = `
    ${img ? `<img class="modal-img" src="${img}" alt="${title}">` : ''}
    <div style="display:flex;flex-direction:column;gap:10px;margin-bottom:24px">
      <div class="ticket-selector">
        <div class="ticket-type">
          <div class="name">General Admission</div>
          <div class="price">${priceNum === 0 ? 'Free' : price + ' / ticket'}</div>
        </div>
        <div class="ticket-qty">
          <button class="qty-btn" onclick="changeQty('general',-1)">−</button>
          <div class="qty-display" id="qty-general">1</div>
          <button class="qty-btn" onclick="changeQty('general',1)">+</button>
        </div>
      </div>
      ${priceNum > 0 ? `
      <div class="ticket-selector">
        <div class="ticket-type">
          <div class="name">VIP Access</div>
          <div class="price">₹${(priceNum * 2).toLocaleString()} / ticket</div>
        </div>
        <div class="ticket-qty">
          <button class="qty-btn" onclick="changeQty('vip',-1)">−</button>
          <div class="qty-display" id="qty-vip">0</div>
          <button class="qty-btn" onclick="changeQty('vip',1)">+</button>
        </div>
      </div>` : ''}
    </div>
    <div class="form-row">
      <div class="form-group">
        <label class="form-label">Full Name *</label>
        <input type="text" class="form-input" id="book-name" placeholder="Your full name" value="${getUser()?.name || ''}">
      </div>
      <div class="form-group">
        <label class="form-label">Email *</label>
        <input type="email" class="form-input" id="book-email" placeholder="you@example.com" value="${getUser()?.email || ''}">
      </div>
    </div>
    ${priceNum > 0 ? `
    <div class="order-summary">
      <div class="order-row"><span>General (1×${price})</span><span id="summary-general">${price}</span></div>
      <div class="order-row"><span>VIP (0×₹${(priceNum * 2).toLocaleString()})</span><span id="summary-vip">₹0</span></div>
      <div class="order-row"><span>Platform Fee</span><span>₹25</span></div>
      <div class="order-row"><span>Total</span><span id="summary-total">₹${priceNum + 25}</span></div>
    </div>` : ''}
    <div style="margin-top:16px;padding:12px 16px;background:rgba(0,200,150,0.08);border-radius:10px;border:1px solid rgba(0,200,150,0.2);font-size:0.8rem;color:var(--accent2)">
      <i class="fa-solid fa-shield-check"></i> Secure checkout · Instant ticket delivery · Full refund policy
    </div>`;

  openModal('booking-modal');
  document.querySelector('#booking-modal .modal-footer')?.remove();
  const footer = document.createElement('div');
  footer.className = 'modal-footer';
  footer.innerHTML = `
    <button class="btn btn-ghost" onclick="closeModal('booking-modal')">Cancel</button>
    <button class="btn btn-accent" style="flex:2;justify-content:center" onclick="confirmBooking('${title}')">
      <i class="fa-solid fa-ticket"></i> Confirm & Book Tickets
    </button>`;
  document.querySelector('#booking-modal .modal').appendChild(footer);
}

function changeQty(type, delta) {
  currentBooking[type] = Math.max(0, (currentBooking[type] || 0) + delta);
  if (type === 'general') currentBooking.general = Math.max(1, currentBooking.general);
  const el = document.getElementById(`qty-${type}`);
  if (el) el.textContent = currentBooking[type];
  updateSummary();
}

function updateSummary() {
  const { general, vip, priceNum } = currentBooking;
  const genTotal  = general * priceNum;
  const vipTotal  = vip * priceNum * 2;
  const el = id => document.getElementById(id);
  if (el('summary-general')) el('summary-general').textContent = `₹${genTotal.toLocaleString()}`;
  if (el('summary-vip'))     el('summary-vip').textContent     = `₹${vipTotal.toLocaleString()}`;
  if (el('summary-total'))   el('summary-total').textContent   = `₹${(genTotal + vipTotal + 25).toLocaleString()}`;
}

async function confirmBooking(title) {
  const name  = document.getElementById('book-name')?.value;
  const email = document.getElementById('book-email')?.value;
  if (!name || !email) { showToast('Please fill in required fields', 'error'); return; }

  // Determine seat type: if VIP > 0 and general = 0, book VIP, else general
  const seatType = currentBooking.vip > 0 && currentBooking.general === 1 ? 'vip' : 'general';
  const seats    = seatType === 'vip' ? currentBooking.vip : currentBooking.general;

  showToast('Processing booking...', 'info');
  const data = await apiBookEvent(currentBooking.eventId, seats, seatType);

  if (data.error) {
    showToast(data.error, 'error');
    return;
  }

  const booking = data.booking;
  document.getElementById('booking-modal-body').innerHTML = `
    <div class="ticket-confirm">
      <div class="check-circle"><i class="fa-solid fa-check"></i></div>
      <div style="font-family:'Syne',sans-serif;font-weight:800;font-size:1.4rem">Booking Confirmed!</div>
      <div style="color:var(--text-muted);margin-top:8px;font-size:0.875rem">Your ticket has been confirmed for <strong>${email}</strong></div>
      <div class="ticket-id">${booking.ticket_id}</div>
      <div class="ticket-qr">📱</div>
      <div style="font-size:0.8rem;color:var(--text-dim);margin-top:8px">Show this ticket ID at the venue</div>
      <div style="margin-top:20px;padding:16px;background:var(--surface3);border-radius:12px;text-align:left">
        <div style="font-size:0.8rem;color:var(--text-dim);margin-bottom:8px">Booking Details</div>
        <div style="font-size:0.875rem;display:flex;flex-direction:column;gap:6px">
          <div style="display:flex;justify-content:space-between"><span style="color:var(--text-muted)">Event</span><span style="font-weight:600">${title}</span></div>
          <div style="display:flex;justify-content:space-between"><span style="color:var(--text-muted)">Attendee</span><span>${name}</span></div>
          <div style="display:flex;justify-content:space-between"><span style="color:var(--text-muted)">Tickets</span><span>${seats} × ${seatType}</span></div>
          <div style="display:flex;justify-content:space-between"><span style="color:var(--text-muted)">Amount</span><span style="color:var(--accent2);font-weight:600">${booking.amount_display}</span></div>
        </div>
      </div>
      <button class="btn btn-primary" style="margin-top:20px;width:100%;justify-content:center" onclick="closeModal('booking-modal')">
        <i class="fa-solid fa-check"></i> Done
      </button>
    </div>`;
  document.querySelector('#booking-modal .modal-footer')?.remove();
  showToast('🎉 Booking confirmed!', 'success');

  // Refresh events to update seat count
  await loadAndRenderEvents();
}

// ─── LOGIN / REGISTER ────────────────────────────────────────
async function loginUser() {
  const email    = document.getElementById('login-email')?.value;
  const password = document.getElementById('login-password')?.value;
  if (!email || !password) { showToast('Please enter email and password', 'error'); return; }

  const data = await apiLogin(email, password);
  if (data.error) { showToast(data.error, 'error'); return; }

  closeModal('login-modal');
  updateNavForAuth();
  showToast(`Welcome back, ${data.user.name}! 👋`, 'success');
  if (data.user.role === 'admin') await loadAdminData();
}

async function registerUser() {
  const name     = document.getElementById('reg-name')?.value;
  const email    = document.getElementById('reg-email')?.value;
  const password = document.getElementById('reg-password')?.value;
  const phone    = document.getElementById('reg-phone')?.value || '';
  if (!name || !email || !password) { showToast('Please fill in all required fields', 'error'); return; }

  const data = await apiRegister(name, email, password, phone);
  if (data.error) { showToast(data.error, 'error'); return; }

  closeModal('login-modal');
  updateNavForAuth();
  showToast(`Welcome, ${data.user.name}! Registration successful 🎉`, 'success');
}

function logoutUser() {
  apiLogout();
  updateNavForAuth();
  showToast('Logged out successfully', 'info');
  showPage('home');
}

// ─── ADMIN ───────────────────────────────────────────────────
async function loadAdminData() {
  try {
    const [dashData, eventsData, bookingsData] = await Promise.all([
      apiAdminDashboard(),
      apiAdminAllEvents(),
      apiAdminAllBookings()
    ]);

    // Stats
    const stats = dashData.stats || {};
    const setEl = (id, val) => { const el = document.getElementById(id); if (el) el.textContent = val; };
    setEl('stat-total-events',   stats.total_events    || 0);
    setEl('stat-total-bookings', stats.total_bookings  || 0);
    setEl('stat-total-revenue',  stats.revenue_display || '₹0');
    setEl('stat-total-users',    stats.total_users      || 0);

    // Events table
    renderAdminTable(eventsData.events || []);
    // Bookings table
    renderBookingsTable(bookingsData.bookings || []);
  } catch (err) {
    console.error('Admin load error:', err);
  }
}

function renderAdminTable(events) {
  const tbody = document.getElementById('admin-table-body');
  if (!tbody) return;
  tbody.innerHTML = events.map(e => `
    <tr>
      <td class="td-event">${e.title}</td>
      <td>${e.category}</td>
      <td>${e.date}</td>
      <td>${e.booked} / ${e.seats}</td>
      <td style="color:var(--accent2);font-weight:600">—</td>
      <td><span class="status-pill status-${e.status}">${e.status.charAt(0).toUpperCase() + e.status.slice(1)}</span></td>
      <td>
        <div style="display:flex;gap:6px">
          <button class="btn btn-ghost btn-sm" onclick="showToast('Edit coming soon','info')"><i class="fa-solid fa-pen"></i></button>
          ${e.status === 'pending'
            ? `<button class="btn btn-sm" style="background:rgba(0,200,150,0.15);color:var(--accent2);border:none" onclick="approveEventAdmin('${e.id}',this)"><i class="fa-solid fa-check"></i> Approve</button>
               <button class="btn btn-sm" style="background:rgba(239,68,68,0.1);color:#F87171;border:none" onclick="rejectEventAdmin('${e.id}',this)"><i class="fa-solid fa-times"></i> Reject</button>`
            : `<button class="btn btn-ghost btn-sm" onclick="showToast('Event viewed','info')"><i class="fa-solid fa-eye"></i></button>`}
        </div>
      </td>
    </tr>`).join('');
}

function renderBookingsTable(bookings) {
  const tbody = document.getElementById('bookings-table-body');
  if (!tbody) return;
  tbody.innerHTML = bookings.map(b => `
    <tr>
      <td style="font-family:'Syne',sans-serif;font-weight:600;color:var(--accent)">${b.ticket_id}</td>
      <td class="td-event">${b.user_name}</td>
      <td>${b.event_title}</td>
      <td>${b.booked_at ? b.booked_at.split('T')[0] : ''}</td>
      <td>${b.seats}</td>
      <td style="font-weight:600;color:var(--text)">${b.amount_display}</td>
      <td><span class="status-pill status-${b.status}">${b.status.charAt(0).toUpperCase() + b.status.slice(1)}</span></td>
    </tr>`).join('');
}

async function approveEventAdmin(eventId, btn) {
  const data = await apiApproveEvent(eventId);
  if (data.error) { showToast(data.error, 'error'); return; }
  showToast('Event approved successfully!', 'success');
  const row = btn.closest('tr');
  row.querySelector('.status-pill').outerHTML = '<span class="status-pill status-active">Active</span>';
  btn.closest('div').innerHTML = '<span style="font-size:0.75rem;color:var(--accent2)"><i class="fa-solid fa-check-circle"></i> Approved</span>';
}

async function rejectEventAdmin(eventId, btn) {
  const data = await apiRejectEvent(eventId);
  if (data.error) { showToast(data.error, 'error'); return; }
  showToast('Event rejected', 'info');
  const row = btn.closest('tr');
  row.querySelector('.status-pill').outerHTML = '<span class="status-pill status-cancelled">Cancelled</span>';
  btn.closest('div').innerHTML = '<span style="font-size:0.75rem;color:#F87171"><i class="fa-solid fa-times-circle"></i> Rejected</span>';
}

async function createEvent() {
  const title    = document.getElementById('create-title')?.value;
  const date     = document.getElementById('create-date')?.value;
  const venue    = document.getElementById('create-venue')?.value;
  const seats    = document.getElementById('create-seats')?.value;
  const price    = document.getElementById('create-price')?.value || 0;
  const category = document.getElementById('create-category')?.value || 'General';
  const desc     = document.getElementById('create-desc')?.value || '';

  if (!title || !date || !venue || !seats) { showToast('Please fill in all required fields', 'error'); return; }

  const data = await apiCreateEvent({ title, date, venue, seats: parseInt(seats), price: parseFloat(price), category, description: desc });
  if (data.error) { showToast(data.error, 'error'); return; }

  closeModal('create-modal');
  showToast('🎉 Event published successfully!', 'success');
  await loadAndRenderEvents();
  if (isAdmin()) await loadAdminData();
}

// ─── UTILS ───────────────────────────────────────────────────
function toggleFav(e, el) {
  e.stopPropagation();
  el.classList.toggle('active');
  el.innerHTML = el.classList.contains('active')
    ? '<i class="fa-solid fa-heart"></i>'
    : '<i class="fa-regular fa-heart"></i>';
  showToast(el.classList.contains('active') ? 'Added to wishlist' : 'Removed from wishlist', 'info');
}

function openModal(id) { document.getElementById(id).classList.add('open'); document.body.style.overflow = 'hidden'; }
function closeModal(id) { document.getElementById(id).classList.remove('open'); document.body.style.overflow = ''; }

document.querySelectorAll('.modal-overlay').forEach(m => {
  m.addEventListener('click', function (e) { if (e.target === this) closeModal(this.id); });
});

function showPage(name) {
  document.querySelectorAll('.page').forEach(p => p.classList.remove('active'));
  const page = document.getElementById(`page-${name}`);
  if (page) page.classList.add('active');
  window.scrollTo(0, 0);
  if (name === 'admin' && isAdmin()) loadAdminData();
}

function scrollToEvents() { document.getElementById('events-section')?.scrollIntoView({ behavior: 'smooth' }); }

function showToast(msg, type = 'info') {
  const icons = { success: 'fa-circle-check', error: 'fa-circle-xmark', info: 'fa-circle-info' };
  const container = document.getElementById('toast-container');
  if (!container) return;
  const toast = document.createElement('div');
  toast.className = `toast ${type}`;
  toast.innerHTML = `<i class="fa-solid ${icons[type]} toast-icon"></i><span>${msg}</span>`;
  container.appendChild(toast);
  requestAnimationFrame(() => { requestAnimationFrame(() => { toast.classList.add('show'); }); });
  setTimeout(() => { toast.classList.remove('show'); setTimeout(() => toast.remove(), 400); }, 3500);
}
