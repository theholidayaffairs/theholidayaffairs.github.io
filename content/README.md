# Content folder

This folder is the source of all tour pages. After editing, run `python tools/build.py` from the `THA` folder.

See **[../DEVELOPER_NOTES.md](../DEVELOPER_NOTES.md)** for full instructions – adding a new tour, photos, site settings, testing and publishing.

## Customer reviews

Add customer reviews to [`reviews.json`](reviews.json), then run the build. The same review section will appear after the CTA on the home page and every generated tour page. Until you add the first review, the section shows a short empty-state message.

Each review uses these fields:

```json
{
  "customerName": "Customer name",
  "tripTo": "Destination",
  "rating": 5,
  "message": "The customer's review text.",
  "source": "Google",
  "image": "/Asset/img/reviews/customer-name.jpg"
}
```

`customerName`, `rating`, and `message` are required. `tripTo`, `source`, and `image` are optional; the destination line is hidden when `tripTo` is blank. Ratings are whole numbers from 1 to 5. For `image`, use a site-root path such as `/Asset/img/reviews/customer-name.jpg` or a full image URL such as `https://example.com/customer-name.jpg`. Save local customer photos in `Asset/img/reviews/`. Without an image, the review card shows the customer's initials. “Show more reviews” reveals six at a time on desktop and four at a time on phones.
