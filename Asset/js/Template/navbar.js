document.addEventListener("DOMContentLoaded", function () {
  const placeholder = document.getElementById("navbar-placeholder");
  if (!placeholder) return;

  const cfg = window.THA_CONFIG || { phones: [], whatsapp: "", whatsappDefaultText: "" };
  const data = window.THA_TOURS || { groups: [], tours: [] };
  const R = window.THA_ROOT || "/";
  const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));

  if (!document.querySelector('link[href*="font-awesome"]')) {
    const fa = document.createElement("link");
    fa.rel = "stylesheet";
    fa.href = "https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.2/css/all.min.css";
    document.head.appendChild(fa);
  }

  const toursIn = (group) => data.tours.filter((t) => t.group === group);
  const tourLink = (t) =>
    t.status === "live"
      ? `<li><a class="dropdown-item nav-close" href="${R}${t.url}">${esc(t.name)}</a></li>`
      : `<li><a class="dropdown-item nav-close" href="#" data-bs-toggle="modal" data-bs-target="#contactModal" data-enquiry="${esc(t.name)} holiday">${esc(t.name)} <span class="soon-pill">Soon</span></a></li>`;
  const column = (group) => {
    const g = data.groups.find((x) => x.id === group);
    return `<div class="mega-col"><h6 class="mega-title">${esc(g ? g.label : group)}</h6><ul class="list-unstyled mb-0">${toursIn(group).map(tourLink).join("")}</ul></div>`;
  };
  const simpleDropdown = (id, label, group) => `
    <li class="nav-item dropdown">
      <a class="nav-link dropdown-toggle" href="#" id="${id}" role="button" data-bs-toggle="dropdown" aria-expanded="false">${label}</a>
      <ul class="dropdown-menu" aria-labelledby="${id}">${toursIn(group).map(tourLink).join("")}</ul>
    </li>`;

  const phones = cfg.phones
    .map((p) => `<a href="tel:${esc(p.tel)}" class="topbar-link"><i class="fas fa-phone-alt" aria-hidden="true"></i><span>${esc(p.display)}</span></a>`)
    .join('<span class="topbar-sep" aria-hidden="true">|</span>');
  const waHref = `https://wa.me/${cfg.whatsapp}?text=${encodeURIComponent(cfg.whatsappDefaultText || "")}`;

  placeholder.innerHTML = `
    <header class="site-header fixed-top">
      <div class="topbar">
        <div class="container d-flex align-items-center justify-content-between gap-2">
          <div class="d-flex align-items-center gap-2 flex-wrap">
            <span class="topbar-label d-none d-md-inline">Connect with us:</span>
            ${phones}
          </div>
          <a class="topbar-wa" href="${waHref}" target="_blank" rel="noopener" aria-label="Chat with us on WhatsApp">
            <i class="fab fa-whatsapp" aria-hidden="true"></i><span class="d-none d-sm-inline">WhatsApp</span>
          </a>
        </div>
      </div>
      <nav class="navbar navbar-expand-lg main-nav">
        <div class="container">
          <a class="navbar-brand" href="${R}index.html"><img src="${R}Asset/img/tha_logo.png" alt="The Holiday Affairs"></a>
          <button class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#navbarNav" aria-controls="navbarNav" aria-expanded="false" aria-label="Toggle navigation">
            <span class="navbar-toggler-icon"></span>
          </button>
          <div class="collapse navbar-collapse justify-content-end" id="navbarNav">
            <ul class="navbar-nav align-items-lg-center">
              <li class="nav-item"><a class="nav-link nav-close" href="${R}index.html#aboutus">About Us</a></li>
              <li class="nav-item"><a class="nav-link nav-close" href="${R}index.html#services">Services</a></li>
              <li class="nav-item dropdown mega">
                <a class="nav-link dropdown-toggle" href="#" id="domesticDropdown" role="button" data-bs-toggle="dropdown" aria-expanded="false">Domestic Destinations</a>
                <div class="dropdown-menu mega-menu" aria-labelledby="domesticDropdown">
                  ${column("northeast")}${column("north")}${column("more")}
                </div>
              </li>
              ${simpleDropdown("beachDropdown", "Beach Special", "beach")}
              ${simpleDropdown("intlDropdown", "International", "international")}
              <li class="nav-item ms-lg-2">
                <a class="btn btn-brand btn-sm nav-close nav-cta" href="#" data-bs-toggle="modal" data-bs-target="#contactModal">Contact Us</a>
              </li>
            </ul>
          </div>
        </div>
      </nav>
    </header>`;

  const header = placeholder.querySelector(".site-header");
  const setOffset = () => document.documentElement.style.setProperty("--header-h", header.offsetHeight + "px");
  setOffset();
  window.addEventListener("resize", setOffset);
  window.addEventListener("load", setOffset);
  window.addEventListener("scroll", () => header.classList.toggle("is-scrolled", window.scrollY > 10), { passive: true });

  // Collapse the mobile menu after choosing a link
  const navbarCollapse = document.getElementById("navbarNav");
  placeholder.querySelectorAll(".nav-close").forEach((link) => {
    link.addEventListener("click", () => {
      if (window.innerWidth < 992 && navbarCollapse.classList.contains("show")) {
        bootstrap.Collapse.getOrCreateInstance(navbarCollapse).hide();
      }
    });
  });
});
