// System-wide utilities: page loader & toast notifications
document.addEventListener("DOMContentLoaded", () => {
  const loader = document.getElementById("global-page-loader");
  if (loader) {
    requestAnimationFrame(() => {
      loader.classList.add("is-done");
    });
  }
});

window.SetyToast = function (message) {
  const existing = document.getElementById("sety-toast");
  if (existing) existing.remove();

  const toast = document.createElement("div");
  toast.id = "sety-toast";
  toast.setAttribute("role", "status");
  toast.className =
    "fixed bottom-5 right-5 z-50 flex items-center gap-3 rounded-xl bg-[#242027] px-4 py-3 text-sm font-medium text-[#FFEFF4] shadow-xl transition-all duration-300";
  toast.textContent = message;
  document.body.appendChild(toast);

  setTimeout(() => {
    toast.style.opacity = "0";
    toast.style.transform = "translateY(8px)";
    setTimeout(() => toast.remove(), 300);
  }, 2800);
};
