<<<<<<< HEAD
# Invoice-management
=======
# Simple Billing Page

This is a minimal static billing page that:

- Pre-fills product name, price, shop address, and WhatsApp number (you can edit and save settings).
- Lets you create a bill (quantity, total), which is saved in browser localStorage.
- Opens WhatsApp Web / WhatsApp app with a prefilled message so you can send the bill to the configured number.

How to use

1. Open `index.html` in your browser (double-click or serve with a static server).
2. Edit the product and shop fields if needed, set the WhatsApp number in international format (no +, e.g. 15551234567), and click "Save settings".
3. Enter a quantity and click "Generate bill". The bill will be shown and saved.
4. Click "Send via WhatsApp" to open WhatsApp Web / the app with the message prefilled. You must press send—automated sending requires the WhatsApp Business API.

Notes and limitations

- The app uses browser localStorage. Bills are stored only on the local machine and are not uploaded anywhere.
- The WhatsApp action uses the public wa.me link (https://wa.me/). This opens WhatsApp Web or the native app and pre-fills the message; the user must send it manually.
- For fully automated WhatsApp messages (server-to-phone) you'd need to use the WhatsApp Business API or a third-party service. That requires a backend, API keys, and usually costs money.

Next steps (optional)

- Add a small backend (Node/Express) to store bills remotely and to send messages via WhatsApp Business API.
- Generate PDF receipts (using jsPDF on the client or a server-side renderer).
- Add basic validation, currency selection, and multiple product support.

Enjoy! Open `index.html` to get started.
>>>>>>> 67d62a4 (Initial commit: React + Django web project)
