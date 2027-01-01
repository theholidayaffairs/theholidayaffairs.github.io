// Keeps WhatsApp / phone links in generated pages in sync with Asset/js/site-config.js
document.addEventListener("DOMContentLoaded", function () {
  const cfg = window.THA_CONFIG;
  if (!cfg) return;

  document.querySelectorAll("[data-wa]").forEach((a) => {
    a.href = `https://wa.me/${cfg.whatsapp}?text=${encodeURIComponent(a.dataset.wa)}`;
  });

  document.querySelectorAll("[data-phone]").forEach((a) => {
    const phone = cfg.phones[Number(a.dataset.phone)];
    if (!phone) {
      a.remove();
      return;
    }
    a.href = `tel:${phone.tel}`;
    const label = a.querySelector("span");
    if (label) label.textContent = phone.display;
  });
});
