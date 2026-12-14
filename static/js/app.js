// GYM PREDATOR - tiny progressive-enhancement layer. No inline scripts (strict CSP).
(() => {
  "use strict";

  const $$ = (selector, root = document) => Array.from(root.querySelectorAll(selector));

  // Sidebar (mobile off-canvas) ------------------------------------------
  const sidebar = document.getElementById("sidebar");
  const overlay = document.getElementById("sidebar-overlay");
  const setSidebar = (open) => {
    if (!sidebar) return;
    sidebar.classList.toggle("is-open", open);
    overlay?.classList.toggle("hidden", !open);
    $$("[data-sidebar-toggle]").forEach((btn) => btn.setAttribute("aria-expanded", String(open)));
  };
  $$("[data-sidebar-toggle]").forEach((btn) =>
    btn.addEventListener("click", () => setSidebar(!sidebar.classList.contains("is-open")))
  );
  overlay?.addEventListener("click", () => setSidebar(false));
  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape") setSidebar(false);
  });

  // Public nav (mobile) ----------------------------------------------------
  $$("[data-menu-toggle]").forEach((btn) => {
    const menu = document.getElementById(btn.dataset.menuToggle);
    btn.addEventListener("click", () => {
      const open = menu.classList.toggle("hidden") === false;
      btn.setAttribute("aria-expanded", String(open));
    });
  });

  // Native <dialog> modals --------------------------------------------------
  $$("[data-dialog-open]").forEach((trigger) => {
    trigger.addEventListener("click", () => document.getElementById(trigger.dataset.dialogOpen)?.showModal());
  });
  $$("dialog").forEach((dialog) => {
    dialog.addEventListener("click", (event) => {
      if (event.target === dialog) dialog.close(); // click on backdrop
    });
    $$("[data-dialog-close]", dialog).forEach((btn) => btn.addEventListener("click", () => dialog.close()));
  });

  // Confirm destructive actions -------------------------------------------
  $$("form[data-confirm]").forEach((form) => {
    form.addEventListener("submit", (event) => {
      if (!window.confirm(form.dataset.confirm)) event.preventDefault();
    });
  });

  // Flash messages ----------------------------------------------------------
  const dismiss = (toast) => {
    toast.classList.add("is-leaving");
    toast.addEventListener("animationend", () => toast.remove(), { once: true });
  };
  $$(".toast").forEach((toast) => {
    toast.querySelector("[data-dismiss]")?.addEventListener("click", () => dismiss(toast));
    if (!toast.classList.contains("toast-error")) setTimeout(() => dismiss(toast), 5000);
  });

  // Auto-submit selects (e.g. date pickers) --------------------------------
  $$("[data-autosubmit]").forEach((input) => input.addEventListener("change", () => input.form?.submit()));
})();
