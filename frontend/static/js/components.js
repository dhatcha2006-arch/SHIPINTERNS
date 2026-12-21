// Shared UI helpers: toasts, mobile sidebar toggle, and user hydration
const ShipInternsUI = {
  showToast(message, type = 'info', title = '') {
    const container = document.getElementById('sfToastContainer');
    if (!container) return;

    const accent = type === 'success' ? 'success' : type === 'danger' ? 'danger' : 'primary';
    const icon = type === 'success' ? 'check-circle' : type === 'danger' ? 'alert-circle' : 'info';

    const toastEl = document.createElement('div');
    toastEl.className = `toast align-items-center bg-white border-start border-4 border-${accent} shadow-sm`;
    toastEl.setAttribute('role', 'alert');
    toastEl.setAttribute('aria-live', 'assertive');
    toastEl.setAttribute('aria-atomic', 'true');
    toastEl.innerHTML = `
      <div class="d-flex p-3 align-items-start gap-2">
        <i data-lucide="${icon}" class="text-${accent} flex-shrink-0" style="width: 18px; height: 18px;"></i>
        <div class="toast-body p-0 flex-grow-1">
          ${title ? `<div class="fw-semibold text-slate-900 mb-1">${title}</div>` : ''}
          <div class="text-slate-600 small">${message}</div>
        </div>
        <button type="button" class="btn-close ms-1" data-bs-dismiss="toast" aria-label="Close"></button>
      </div>
    `;

    container.appendChild(toastEl);
    if (window.lucide) lucide.createIcons();

    const instance = new bootstrap.Toast(toastEl, { delay: 4000 });
    instance.show();
    toastEl.addEventListener('hidden.bs.toast', () => toastEl.remove());
  },

  toggleSidebar() {
    document.querySelector('.sf-sidebar')?.classList.toggle('open');
  },

  initMobileNav() {
    const toggleBtn = document.getElementById('sfMobileNavToggle');
    const menu = document.getElementById('sfMobileMenu');
    if (toggleBtn && menu) {
      toggleBtn.addEventListener('click', () => menu.classList.toggle('d-none'));
    }
  },

  hydrateUser() {
    const user = window.ShipInternsAPI?.auth.getUser();
    if (!user?.name) return;

    const fullName = user.name.trim();
    const parts = fullName.split(/\s+/);
    const firstName = parts[0];
    const initials = (parts.length > 1 ? parts[0][0] + parts[1][0] : fullName.slice(0, 2)).toUpperCase();

    document.querySelectorAll('.sf-dynamic-user-name').forEach(el => { el.textContent = fullName; });
    document.querySelectorAll('.sf-dynamic-first-name').forEach(el => { el.textContent = firstName; });
    document.querySelectorAll('.sf-dynamic-user-name-val').forEach(el => { el.value = fullName; });
    document.querySelectorAll('.sf-dynamic-user-initials').forEach(el => { el.textContent = initials; });
  }
};

document.addEventListener('DOMContentLoaded', () => {
  ShipInternsUI.initMobileNav();
  ShipInternsUI.hydrateUser();
});

window.ShipInternsUI = ShipInternsUI;
