document.addEventListener("DOMContentLoaded", () => {
  const toggle = document.querySelector(".menu-button");
  const overlay = document.querySelector("#overlay");
  function closeMenu() {
    document.body.classList.remove("menu-open");
    toggle?.setAttribute("aria-expanded", "false");
  }
  toggle?.addEventListener("click", () => {
    const open = document.body.classList.toggle("menu-open");
    toggle.setAttribute("aria-expanded", String(open));
  });
  overlay?.addEventListener("click", closeMenu);
  document.addEventListener("keydown", event => { if (event.key === "Escape") closeMenu(); });
  document.querySelectorAll("form[data-confirm]").forEach(form => {
    form.addEventListener("submit", event => {
      if (!window.confirm(form.dataset.confirm)) event.preventDefault();
    });
  });
  const kind = document.querySelector("#kind");
  const field = document.querySelector("#category-field");
  function updateCategory() {
    if (field && kind) {
      field.hidden = kind.value === "income";
      field.querySelector("select").disabled = field.hidden;
    }
  }
  kind?.addEventListener("change", updateCategory);
  updateCategory();
});
