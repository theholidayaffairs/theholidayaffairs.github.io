(() => {
  const sections = document.querySelectorAll(".review-section");
  if (!sections.length) return;

  const batchSize = () => {
    const phone = window.matchMedia("(max-width: 575.98px)").matches;
    return phone ? 4 : 6;
  };

  sections.forEach((section) => {
    const cards = [...section.querySelectorAll(".review-card")];
    const button = section.querySelector("[data-review-more]");
    if (!cards.length || !button) return;

    let batchesShown = 1;
    const update = () => {
      const visibleCount = batchSize() * batchesShown;
      cards.forEach((card, index) => {
        card.hidden = index >= visibleCount;
      });
      button.hidden = visibleCount >= cards.length;
    };

    button.addEventListener("click", () => {
      batchesShown += 1;
      update();
    });

    window.addEventListener("resize", update, { passive: true });
    update();
  });
})();
