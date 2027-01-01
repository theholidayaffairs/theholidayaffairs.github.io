document.addEventListener("DOMContentLoaded", function () {
  const placeholder = document.getElementById("floating-buttons-placeholder");
  if (!placeholder) return;

  const cfg = window.THA_CONFIG || { phones: [{ tel: "+918910324860" }], whatsapp: "918910324860", whatsappDefaultText: "" };
  const tourName = document.body.dataset.tour;
  const text = tourName ? `Hi! I'm interested in the ${tourName}. Please share the details.` : cfg.whatsappDefaultText || "";

  placeholder.innerHTML = `
    <div class="floating-buttons">
      <a href="https://wa.me/${cfg.whatsapp}?text=${encodeURIComponent(text)}" class="whatsapp-float animate-ring" target="_blank" rel="noopener" aria-label="Chat on WhatsApp">
        <i class="fab fa-whatsapp" aria-hidden="true"></i>
      </a>
      <a href="tel:${cfg.phones[0].tel}" class="call-float animate-ring" aria-label="Call us">
        <i class="fas fa-phone-alt" aria-hidden="true"></i>
      </a>
    </div>`;
});
