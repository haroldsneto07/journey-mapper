# PRD: Catering orders for companies

Owner: Ana (Crumb & Co.) · Draft 3 · 2026-11-18

## Why

Offices around the shop order trays of pastries for meetings. Today it all happens by phone and a spreadsheet (see notes/ops-today.md). We lose orders when Bruno is busy at the counter, and invoices go out late.

## Who

An office manager ordering for a company. Orders 20 to 200 pieces, usually two or three days ahead, and pays by invoice, not by card.

## The journey we want

1. **Find the catering menu.** From the website footer or a flyer we leave at offices. Wireframe: wireframes/01-catering-menu.png.
2. **Send an inquiry.** Date, time, address, number of people, dietary needs. Wireframe: wireframes/02-inquiry-form.png.
3. **Get a quote.** Bruno checks the kitchen calendar and sends a quote within 4 working hours. The office manager opens it from a link. Wireframe: wireframes/03-quote-page.png.
4. **Confirm the order.** One click on the quote page. A corporate account is created on the first confirmation so the next order is faster.
5. **Delivery.** We deliver with a courier company. The office manager gets the courier's tracking link on the day.
6. **Invoice and payment.** Invoice by e-mail after delivery, net 30. Wireframe: wireframes/04-invoice-email.png.
7. **Reorder.** From the account page, "order this again" with a new date.

## Out of scope for the first version

- Card payment for catering (invoice only).
- Our own drivers.
- Custom-printed cakes for events.

## Open questions

- Which tool sends the invoices and tracks who paid: Stripe Invoicing (we already have Stripe) or the accountant's QuickBooks? Ana decides; the accountant has an opinion.
- Courier: we have used two companies by phone. No contract yet with either.
- Quote rules: is there a minimum order? Bruno says 20 pieces.

## How we will know it works

Inquiries answered within 4 working hours; no catering order lost; invoices out the day after delivery.
