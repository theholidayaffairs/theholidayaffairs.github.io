"""Shared customer review section renderer used by the static site builder."""
import html


def esc(value):
    return html.escape(str(value or ""), quote=True)


def _initials(name):
    parts = name.split()
    return "".join(part[0] for part in parts[:2]).upper()


def render_review_section(config):
    """Render the shared customer review section and its empty state."""
    reviews = config.get("reviews", [])
    cards = []
    for index, review in enumerate(reviews, start=1):
        name = str(review["customerName"]).strip()
        trip_to = str(review.get("tripTo", "")).strip()
        message = str(review["message"]).strip()
        source = str(review.get("source", "Customer review")).strip()
        rating = review["rating"]

        if not name or not message:
            raise ValueError(f"Review {index} must include customerName and message.")
        if isinstance(rating, bool) or not isinstance(rating, int) or not 1 <= rating <= 5:
            raise ValueError(f"Review {index} rating must be a whole number from 1 to 5.")

        image = str(review.get("image", "")).strip()
        avatar = (f'<img class="review-avatar" src="{esc(image)}" alt="{esc(name)}" '
                  'loading="lazy" decoding="async">') if image else (
                  f'<span class="review-avatar review-avatar-initials" aria-hidden="true">{esc(_initials(name))}</span>')
        stars = "★" * rating + "☆" * (5 - rating)
        trip = (f'            <p class="review-trip"><i class="fas fa-map-marker-alt" aria-hidden="true"></i> '
                f'Trip to {esc(trip_to)}</p>\n') if trip_to else ""

        cards.append(f"""
          <article class="review-card">
            <div class="review-card-head">
              <div class="review-customer">
                {avatar}
                <div>
                  <h3 class="review-customer-name">{esc(name)}</h3>
                  <span class="review-source">{esc(source)}</span>
                </div>
              </div>
              <span class="review-rating" role="img" aria-label="{rating} out of 5 stars">{stars}</span>
            </div>
{trip}            <blockquote class="review-message">{esc(message)}</blockquote>
          </article>""")

    title = esc(config.get("title") or "What Our Travellers Say")
    intro = esc(config.get("intro") or "Reviews shared by our customers.")
    content = (f'<div class="review-grid" id="customer-review-list">{"".join(cards)}\n        </div>\n        '
               '<button class="review-more-button" type="button" data-review-more '
               'aria-controls="customer-review-list" hidden>Show more reviews</button>' if cards else
               '<p class="review-empty">Customer reviews will appear here soon.</p>')
    return f"""
    <section class="review-section" aria-labelledby="customer-reviews-title">
      <div class="container">
        <div class="review-section-head">
          <span class="review-eyebrow">Guest reviews</span>
          <h2 id="customer-reviews-title">{title}</h2>
          <p>{intro}</p>
        </div>
        {content}
      </div>
    </section>"""
