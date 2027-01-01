document.addEventListener("DOMContentLoaded", function () {
  const placeholder = document.getElementById("footer-placeholder");
  if (!placeholder) return;

  const cfg = window.THA_CONFIG || { phones: [], addresses: [], social: {} };
  const R = window.THA_ROOT || "/";
  const esc = (s) =>
    String(s).replace(
      /[&<>"]/g,
      (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c],
    );

  const addresses = cfg.addresses
    .map(
      (a) =>
        `<div class="footer-address"><i class="fas fa-map-marker-alt" aria-hidden="true"></i><div><strong>${esc(a.label)}</strong><br>${a.lines.map(esc).join("<br>")}</div></div>`,
    )
    .join("");
  const phones = cfg.phones
    .map(
      (p) =>
        `<li><a href="tel:${esc(p.tel)}"><i class="fas fa-phone-alt" aria-hidden="true"></i>${esc(p.display)}</a></li>`,
    )
    .join("");

  placeholder.innerHTML = `
    <footer class="site-footer">
      <div class="container">
        <div class="row g-4">
          <div class="col-lg-4">
            <img src="${R}Asset/img/tha_logo.png" alt="The Holiday Affairs" class="footer-logo">
            <p class="footer-about">Where every holiday becomes an affair to remember. Personalised holidays across India and abroad, thoughtfully planned around you.</p>
            <h5 class="footer-title">Social</h5>
            <div class="footer-social">
              <a href="${esc(cfg.social.facebook || "#")}" target="_blank" rel="noopener" aria-label="Facebook"><i class="fab fa-facebook-f"></i></a>
              <a href="${esc(cfg.social.instagram || "#")}" target="_blank" rel="noopener" aria-label="Instagram"><i class="fab fa-instagram"></i></a>
            </div>
          </div>
          <div class="col-sm-6 col-lg-5">
            <h5 class="footer-title" role="button" data-bs-toggle="modal" data-bs-target="#contactModal">Contact Us</h5>
            ${addresses}
            <ul class="list-unstyled footer-phones">${phones}</ul>
            <ul><b>Service Area:</b> Pan India<br><b>Business Type:</b> Online Travel Agency</ul>
          </div>
          <div class="col-sm-6 col-lg-3">
            <h5 class="footer-title">Quick Links</h5>
            <ul class="list-unstyled footer-links">
              <li><a href="${R}index.html#aboutus">About Us</a></li>
              <li><a href="${R}index.html#services">Our Services</a></li>
              <li><a href="${R}index.html#destinations">Destinations</a></li>
              <li><a href="#" data-bs-toggle="modal" data-bs-target="#contactModal">Send an Enquiry</a></li>
            </ul>
            <h5 class="footer-title mt-4">Legal</h5>
            <ul class="list-unstyled footer-links">
              <li><a href="${R}legal/terms&amp;conditions.html">Terms &amp; Conditions</a></li>
              <li><a href="${R}legal/privacypolicy.html">Privacy Policy</a></li>
              <li><a href="${R}legal/disclaimer.html">Disclaimer</a></li>
            </ul>
          </div>
        </div>
      </div>
      <div class="footer-bottom">
        <div class="container">&copy; ${new Date().getFullYear()} The Holiday Affairs – All Rights Reserved.</div>
      </div>
    </footer>`;
});
