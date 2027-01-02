document.addEventListener("DOMContentLoaded", function () {
  const placeholder = document.getElementById("footer-placeholder");
  if (!placeholder) return;

  const cfg = window.THA_CONFIG || {};
  const R = window.THA_ROOT || "/";

  const esc = (s) =>
    String(s).replace(
      /[&<>"]/g,
      (c) =>
        ({
          "&": "&amp;",
          "<": "&lt;",
          ">": "&gt;",
          '"': "&quot;",
        })[c],
    );

  // Office addresses
  const addresses = (cfg.addresses || [])
    .map(
      (a) =>
        `<div class="footer-address">
          <i class="fas fa-map-marker-alt" aria-hidden="true"></i>
          <div>
            <strong>${esc(a.label)}</strong><br>
            ${(a.lines || []).map(esc).join("<br>")}
          </div>
        </div>`,
    )
    .join("");

  // Phone numbers
  const phones = (cfg.phones || [])
    .map(
      (p) =>
        `<li>
          <a href="tel:${esc(p.tel)}">
            <i class="fas fa-phone-alt" aria-hidden="true"></i>
            ${esc(p.display)}
          </a>
        </li>`,
    )
    .join("");

  // Email addresses
  const emails = (cfg.emails || [])
    .filter((email) => typeof email === "string" && email.trim())
    .map((email) => {
      const address = email.trim();

      return `<li>
          <a href="mailto:${esc(address)}">
            <i class="fas fa-envelope" aria-hidden="true"></i>
            ${esc(address)}
          </a>
        </li>`;
    })
    .join("");

    // Service area and business type
    const serviceArea = cfg.serviceArea || "";
    const businessType = cfg.businessType || "";

    const businessDetails = `
      ${serviceArea ? `<li>
        <i class="fas fa-map-marked-alt" aria-hidden="true"></i>
        <span><strong>Service Area:</strong> ${esc(serviceArea)}</span>
      </li>` : ""}

      ${businessType ? `<li>
        <i class="fas fa-briefcase" aria-hidden="true"></i>
        <span><strong>Business Type:</strong> ${esc(businessType)}</span>
      </li>` : ""}
    `;

  const social = cfg.social || {};

  placeholder.innerHTML = `
    <footer class="site-footer">
      <div class="container">
        <div class="row g-4">

          <!-- About and Social -->
          <div class="col-lg-4">
            <img
              src="${R}Asset/img/tha_logo.png"
              alt="The Holiday Affairs"
              class="footer-logo"
            >

            <p class="footer-about">
              Where every holiday becomes an affair to remember.
              Personalised holidays across India and abroad,
              thoughtfully planned around you.
            </p>

            <h5 class="footer-title">Social</h5>

            <div class="footer-social">
              <a href="${esc(social.facebook || "#")}"
                 target="_blank"
                 rel="noopener"
                 aria-label="Facebook">
                <i class="fab fa-facebook-f"></i>
              </a>

              <a href="${esc(social.instagram || "#")}"
                 target="_blank"
                 rel="noopener"
                 aria-label="Instagram">
                <i class="fab fa-instagram"></i>
              </a>
            </div>
          </div>

          <!-- Contact Information -->
          <div class="col-sm-6 col-lg-5">
            <h5 class="footer-title"
                role="button"
                data-bs-toggle="modal"
                data-bs-target="#contactModal">
              Contact Us
            </h5>

            ${addresses}

            <ul class="list-unstyled footer-phones">
              ${phones}
            </ul>

            <ul class="list-unstyled footer-phones footer-emails">
              ${emails}
            </ul>

            <ul class="list-unstyled footer-phones footer-business-details">
              ${businessDetails}
            </ul>
          </div>

          <!-- Quick Links -->
          <div class="col-sm-6 col-lg-3">
            <h5 class="footer-title">Quick Links</h5>

            <ul class="list-unstyled footer-links">
              <li>
                <a href="${R}index.html#aboutus">About Us</a>
              </li>
              <li>
                <a href="${R}index.html#services">Our Services</a>
              </li>
              <li>
                <a href="${R}index.html#destinations">Destinations</a>
              </li>
              <li>
                <a href="#" data-bs-toggle="modal"
                   data-bs-target="#contactModal">
                  Send an Enquiry
                </a>
              </li>
            </ul>

            <h5 class="footer-title mt-4">Legal</h5>

            <ul class="list-unstyled footer-links">
              <li>
                <a href="${R}legal/terms&amp;conditions.html">
                  Terms &amp; Conditions
                </a>
              </li>
              <li>
                <a href="${R}legal/privacypolicy.html">
                  Privacy Policy
                </a>
              </li>
              <li>
                <a href="${R}legal/disclaimer.html">
                  Disclaimer
                </a>
              </li>
            </ul>
          </div>

        </div>
      </div>

      <div class="footer-bottom">
        <div class="container">
          &copy; ${new Date().getFullYear()}
          The Holiday Affairs – All Rights Reserved.
        </div>
      </div>
    </footer>
  `;
});
