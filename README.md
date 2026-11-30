# Portfolio — Ahmed Maghraby

Single-page portfolio site for Ahmed Maghraby, full-stack developer.
It presents ten complete, runnable full-stack projects:

1. **Restaurant Ordering System «مطعم لذّة»** — full-stack ordering system
   (Node.js + Express + SQLite + Socket.IO), offline-first cart, live order
   tracking, admin dashboard with delivery analytics.
   Repo: https://github.com/ahmedmaghrabyelgendy/restaurant-ordering-system
2. **Retail POS System** — point-of-sale for a small retail shop
   (Node.js + Express + SQLite + Socket.IO), barcode scanning, invoices,
   returns with manager approval, shift close with cash reconciliation,
   profit reports, offline-first sync, role-based access control.
   Repo: https://github.com/ahmedmaghrabyelgendy/pos-system
3. **Home-Services Marketplace «خدماتي»** — two-sided marketplace connecting
   customers with home-service providers (Node.js + Express + SQLite +
   Socket.IO + Leaflet), smart matching by rating/distance/history, quotes
   and bookings, escrow milestone payments, automatic 15% platform
   commission, disputes that freeze payments, live negotiation chat.
   Repo: https://github.com/ahmedmaghrabyelgendy/home-services-marketplace
4. **Clinic Appointment Booking «عيادة النور»** — booking system for a
   small Egyptian clinic (Node.js + Express + SQLite + pdfkit), real
   available slots, no double-booking (transaction + overlap check +
   idempotency key), Arabic prescription PDFs, reminder pipeline,
   visit records and medical history, ledger-only payments.
   Repo: https://github.com/ahmedmaghrabyelgendy/clinic-appointments
5. **School / Education-Centre Portal «بوابة مدرسة»** — multi-tenant
   portal for schools and centres (Node.js + Express + SQLite + pdfkit),
   parents / teachers / admin with strict per-school data isolation,
   homework, attendance, grades, fees with partial payments, messages,
   events, three Arabic PDF reports, semantic colour system (70/25/5).
   Repo: https://github.com/ahmedmaghrabyelgendy/school-portal
6. **Inventory + Purchase Orders «نظام إدارة مخازن»** — inventory
   system for a wholesaler (Node.js + Express + SQLite), two
   warehouses, purchase-order workflow with approval limits
   (supervisor ≤ 20,000 EGP, manager unlimited), balance integrity
   via a movements ledger (stock can never go negative), low-stock
   alerts, ABC analysis, demand forecasting from a 30-day moving
   average.
   Repo: https://github.com/ahmedmaghrabyelgendy/inventory-system
7. **Mini E-Learning Platform «منصة تعليم إلكتروني مصغرة»** —
   Arabic courses platform (Node.js + Express + SQLite + pdfkit),
   student/teacher/admin roles, video lessons behind signed
   expiring playback links (HMAC), per-lesson progress tracking,
   auto-graded quizzes, digital certificates with verification
   codes, course Q&A forum, payments ledger (Paymob/Fawry as the
   production path).
   Repo: https://github.com/ahmedmaghrabyelgendy/elearning-platform
8. **Arabic News Aggregator «مجمع أخبار عربي»** — Arabic news and
   content aggregator with NLP (Node.js + Express + SQLite),
   live RSS ingestion from real Arabic sources, Arabic search
   with normalization + light stemming, automatic keyword
   classification, in-memory LRU cache, recommendations from
   reading behaviour, bookmarks.
   Repo: https://github.com/ahmedmaghrabyelgendy/news-aggregator
9. **Arabic OCR for Invoices & Receipts «نظام OCR عربي للفواتير
   والإيصالات»** — Arabic OCR system (Node.js + Express + SQLite +
   Tesseract.js), upload an invoice/receipt image, OCR + Arabic-aware
   parsing (Arabic-Indic digits, Arabic month dates, line items),
   validation rules (total = sum of items ±1 EGP, qty/price/date/vendor
   checks), correction loop with a full audit trail, CSV + real .xlsx
   export (ExcelJS), dashboard by status and category.
   Repo: https://github.com/ahmedmaghrabyelgendy/arabic-ocr-invoices
10. **HR Attendance with GPS Geofencing «نظام حضور وانصراف بالموبايل
    مع GPS»** — mobile attendance system (Node.js + Express + SQLite),
    server-side geofence check on every check-in/out, shift-based late
    and overtime policies, offline sync with idempotency, leave and
    correction approvals, payroll-ready .xlsx + Arabic PDF reports.
    Repo: https://github.com/ahmedmaghrabyelgendy/hr-attendance
11. **Mini Food Delivery for One City «ميني فود ديليفري لمدينة واحدة»** —
    food-delivery platform for one city (Node.js + Express + SQLite +
    Socket.IO + Leaflet), 5 delivery zones, auto-dispatch to the nearest
    available in-zone driver (60s accept timeout + reassignment), ETA from
    haversine legs at 25 km/h + prep time, surge pricing on the delivery
    fee only, live tracking via Socket.IO order rooms, one rating per
    delivered order.
    Repo: https://github.com/ahmedmaghrabyelgendy/food-delivery

The site is a single self-contained file, `docs/index.html` — inline CSS,
no external dependencies except system fonts.

## Enable GitHub Pages

1. Push this repo to GitHub (branch `main`).
2. Go to **Settings → Pages**.
3. Under **Build and deployment → Source**, choose **Deploy from a branch**.
4. Select branch `main` and folder **`/docs`**, then **Save**.
5. The site will be live at
   `https://ahmedmaghrabyelgendy.github.io/portfolio/` (the repo must be
   public for Pages on a free GitHub account).

## Local preview

Open `docs/index.html` directly in a browser, or serve it:

```bash
cd docs
python3 -m http.server 8080   # → http://localhost:8080
```
