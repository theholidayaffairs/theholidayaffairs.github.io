/*
 * The Holiday Affairs – site-wide settings.
 * Edit the values below to update phone numbers, WhatsApp, addresses and social links on every page.
 * Keep the object below valid JSON (double quotes, no trailing commas) – it is also read by tools/build.py.
 */
window.THA_CONFIG = {
  "siteUrl": "https://www.theholidayaffairs.com",
  "phones": [
   { "label": "Phone 1", "display": "+91 89103 24860", "tel": "+918910324860" },
    { "label": "Phone 2", "display": "+91 87773 65841", "tel": "+918777365841" }
  ],
  "emails": [
    "theholidayaffairs@gmail.com",
    "theholidayaffairsenquires@gmail.com"
  ],
  "serviceArea": "Pan India",
  "businessType": "Online Travel Agency",
  "whatsapp": "918910324860",
  "whatsappDefaultText": "Hi! I am interested in your travel services.",
  "addresses": [
    { "label": "Office Address 01", "lines": ["Kolkata, West Bengal, India"] },
    { "label": "Office Address 02", "lines": ["Nagarukhra Haringhata, Nadia, Habra", "West Bengal, India"] }
  ],
  "social": {
    "facebook": "https://www.facebook.com/p/The-Holiday-Affairs-61591489465395/",
    "instagram": "https://www.instagram.com/theholidayaffairs/"
  }
};

// Folder of the website root, worked out from this script's own address.
// Lets the shared header/footer build correct links on any page, online or opened from disk.
window.THA_ROOT = (function () {
  var src = document.currentScript && document.currentScript.src;
  return src ? src.replace(/Asset\/js\/site-config\.js.*$/, "") : "/";
})();
