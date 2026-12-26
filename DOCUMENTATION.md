# MyShop — Complete Project Documentation & Structured Learning Guide

This guide explains **everything in this Django shopping application**, how every piece connects together, and the **exact order to study it** from beginner fundamentals to production patterns.

---

## Table of Contents

1. [Project Overview & Architecture](#1-project-overview--architecture)
2. [Structured Learning Order (Step-by-Step Roadmap)](#2-structured-learning-order-step-by-step-roadmap)
3. [Project Folder Structure](#3-project-folder-structure)
4. [High-Level Request-Response Flow](#4-high-level-request-response-flow)
5. [Database Design (ER Diagram & Models)](#5-database-design-er-diagram--models)
6. [Complete URL Routing Map](#6-complete-url-routing-map)
7. [Core Feature Flows (Step-by-Step)](#7-core-feature-flows-step-by-step)
8. [Templates, Context Processors & Custom Tags](#8-templates-context-processors--custom-tags)
9. [Frontend: Liquid Glass Design System & JavaScript](#9-frontend-liquid-glass-design-system--javascript)
10. [Security, Concurrency & Data Integrity Patterns](#10-security-concurrency--data-integrity-patterns)
11. [Seeding Data & Django Admin](#11-seeding-data--django-admin)
12. [Automated Testing Guide](#12-automated-testing-guide)
13. [Environment Variables & Deployment](#13-environment-variables--deployment)
14. [Common Commands Cheat Sheet](#14-common-commands-cheat-sheet)
15. [Hands-On Practice Exercises](#15-hands-on-practice-exercises)

---

## 1. Project Overview & Architecture

**MyShop** is a full-stack e-commerce web app built with **Django 5.2**, **SQLite / PostgreSQL**, **Bootstrap 5**, and a custom **Liquid Glass** CSS design system (warm stone, obsidian, emerald, and amber — zero blue).

Django uses the **MTV (Model – Template – View)** architectural pattern:

| Layer | Responsibility | Files in This Project |
| :--- | :--- | :--- |
| **Model** | Database tables, relationships, constraints, helper properties | `store/models.py` |
| **View** | Business logic, database queries, form validation, redirects | `store/views.py`, `accounts/views.py` |
| **Template** | HTML rendering using Django Template Language (DTL) | `store/templates/`, `accounts/templates/` |
| **URLs** | Maps browser paths to Python view functions | `shop_project/urls.py`, `store/urls.py`, `accounts/urls.py` |
| **Forms** | User input validation & HTML field widgets | `store/forms.py`, `accounts/forms.py` |
| **Static Assets** | CSS styling (Liquid Glass) and client-side JS interactivity | `store/static/store/css/style.css`, `store/static/store/js/main.js` |

---

## 2. Structured Learning Order (Step-by-Step Roadmap)

Read and understand the codebase in **this exact sequence**. Each stage builds directly on the previous one.

```mermaid
flowchart LR
    L1["Stage 1: Config & Entry Points"] --> L2["Stage 2: Database Models & Migrations"]
    L2 --> L3["Stage 3: URLs & Accounts App"]
    L3 --> L4["Stage 4: Forms & Store Views"]
    L4 --> L5["Stage 5: Templates, Tags & Context"]
    L5 --> L6["Stage 6: Liquid Glass CSS & JS"]
    L6 --> L7["Stage 7: Admin, Seeding & Tests"]
```

### Stage 1 — Project Setup, Configuration & Entry Points
Start here to understand how Django boots and serves requests.
1. `manage.py` — CLI entry point for running the server, migrations, shell, and tests.
2. `requirements.txt` — Python dependencies (`Django`, `pillow` for images, `dj-database-url`, `gunicorn`).
3. `.env.example` — Environment variables template (`DJANGO_SECRET_KEY`, `DATABASE_URL`, `DEBUG`, `ALLOWED_HOSTS`).
4. `shop_project/settings.py` — Key things to learn:
   - `INSTALLED_APPS` (`accounts`, `store`, plus Django built-ins)
   - `MIDDLEWARE` (sessions, CSRF protection, authentication, flash messages)
   - `TEMPLATES` & custom context processor (`store.context_processors.store_globals`)
   - `DATABASES` using `dj_database_url`
   - `STATIC_URL` / `STATIC_ROOT` and `MEDIA_URL` / `MEDIA_ROOT`
   - `LOGIN_URL`, `LOGIN_REDIRECT_URL`, `LOGOUT_REDIRECT_URL`
   - `MESSAGE_TAGS` mapping `messages.ERROR` → Bootstrap `danger`
5. `shop_project/urls.py` — Root URL dispatcher connecting `admin/`, `accounts/`, `store`, and media serving in `DEBUG`.

### Stage 2 — Database Schema, Relationships & Migrations
Learn how Python classes become SQL tables.
1. `store/models.py` — Study in this order:
   - `Category` (parent table, `unique=True`, ordered by name)
   - `Product` (`DecimalField` for money, `ImageField` for uploads, `ForeignKey` to `Category` with `SET_NULL`, `PositiveIntegerField` for `stock`, helper properties `is_in_stock` & `is_low_stock`)
   - `Cart` (`ForeignKey` to user & product, `PositiveIntegerField` for `quantity`, `UniqueConstraint` on `(user, product)`, `total_price()` using `Decimal`)
   - `Order` (snapshot of total, `status` choices, `payment_method` choices, optional shipping address fields, `has_shipping_address` & `formatted_address` properties)
   - `OrderItem` (immutable historical snapshot: `product_name`, `quantity`, `unit_price` — preserved even if the product is later edited or deleted)
2. `store/migrations/` (`0001` → `0005`) — Read how the schema evolved step by step.

### Stage 3 — Authentication Flow (`accounts` app)
Learn how Django handles users, password hashing, sessions, and redirects.
1. `accounts/forms.py` — `StyledAuthenticationForm` and `StyledUserCreationForm` (customizing widgets & optional `email`).
2. `accounts/views.py` — `signup` view (saves user, calls `login()`, flashes welcome message, honors safe `next` redirect).
3. `accounts/urls.py` — Connects `/accounts/signup/`, built-in `LoginView` (`/accounts/login/`), and `LogoutView` (`/accounts/logout/`).

### Stage 4 — Business Logic (`store` app forms & views)
Learn how every shopping feature actually works.
1. `store/forms.py` — `CheckoutForm` (ModelForm binding to `Order` with `RadioSelect` payment methods and `clean_payment_method` defaulting to COD).
2. `store/urls.py` — Every store route and path parameter (`<int:product_id>`, `<int:item_id>`).
3. `store/views.py` — Study in this order:
   - `_safe_redirect_url()` — Prevents open-redirect attacks with `url_has_allowed_host_and_scheme`.
   - `home()` — Search (`Q` objects), category filter, sort whitelist (`SORT_OPTIONS`), in-stock toggle, `Count` annotation on categories.
   - `product_detail()` — `select_related`, user's existing `cart_qty`, `max_addable`, and 4 `related_products`.
   - `add_to_cart()` — `@login_required`, `transaction.atomic()`, `select_for_update()`, stock check, merge or create row, flash message.
   - `cart()` — Avoiding N+1 queries with `select_related`, `Decimal` subtotal, stock issue detection.
   - `update_cart_item()` — `@require_POST`, user ownership check (`user=request.user`), bounds check.
   - `remove_from_cart()` & `clear_cart()` — Safe POST-only deletion scoped to `request.user`.
   - `checkout()` — GET review vs POST atomic order creation, row locking, stock validation, `bulk_create` for `OrderItem`, decrementing product stock, deleting only the ordered cart items.
   - `order_history()` — `Prefetch` with nested `select_related` to render all orders cleanly in minimal SQL queries.

### Stage 5 — Template Inheritance, Context Processors & Custom Tags
Learn how backend data reaches HTML without repeating markup.
1. `store/context_processors.py` — Runs on every template render to provide `cart_item_count` and `nav_categories`.
2. `store/templatetags/store_tags.py` — Custom filters: `inr` (Indian comma formatting), `category_icon` (Bootstrap icon mapping), and `status_badge` (non-blue order badge mapping).
3. `store/templates/store/base.html` — Master shell (Liquid backdrop orbs, navbar, category bar, flash alerts, `{% block content %}`, footer).
4. `store/templates/store/includes/product_card.html` — Reusable card partial included in both Home and Product Detail.
5. Feature templates in order: `home.html` → `product_detail.html` → `cart.html` → `checkout.html` → `order_history.html` → `accounts/login.html` → `accounts/signup.html`.

### Stage 6 — Liquid Glass CSS & Progressive JavaScript
Learn how visual polish and UX interactivity work without heavy frameworks.
1. `store/static/store/css/style.css` — CSS custom properties (`:root`), Bootstrap overrides (removing all blue), ambient `.liquid-orb` backdrop, frosted glass tokens (`backdrop-filter`, specular `inset` borders, layered shadows), responsive grids, checkout steps, auth split-card.
2. `store/static/store/js/main.js` — Progressive enhancement:
   - `[data-stepper]` quantity `−` / `+` buttons
   - `[data-toggle-password]` show/hide password eye toggle
   - `[data-auto-submit]` instant sort/category/in-stock filter submits
   - `form[data-confirm]` confirmation dialog on Clear Cart
   - `[data-auto-dismiss]` auto-closing success/info flash alerts after 5 seconds

### Stage 7 — Admin Panel, Data Seeding & Automated Tests
Learn how to manage and verify the app.
1. `store/admin.py` — `ProductAdmin` (`list_editable`), `CategoryAdmin` (`product_count`), `OrderAdmin` with `OrderItemInline`, `CartAdmin`, `OrderItemAdmin`.
2. `store/management/commands/seed_store.py` — Custom idempotent management command using `get_or_create`.
3. `store/tests.py` & `accounts/tests.py` — 30 unit & integration tests covering auth, cart ownership, stock locking, checkout, sorting, search, redirects, and INR formatting.

---

## 3. Project Folder Structure

```text
django_shopingsite-main/
├── manage.py                     # Django CLI runner
├── requirements.txt              # Python package list
├── .env.example                  # Sample environment variables
├── README.md                     # Quick setup guide
├── DOCUMENTATION.md              # This structured learning guide
├── db.sqlite3                    # Local SQLite database
├── media/products/               # Uploaded product images
├── shop_project/                 # Project-wide configuration
│   ├── settings.py               # Apps, middleware, DB, static/media, messages
│   ├── urls.py                   # Root URL configuration
│   ├── wsgi.py / asgi.py         # Production server entry points
├── accounts/                     # User authentication app
│   ├── forms.py                  # Styled login & signup forms
│   ├── views.py                  # Signup view
│   ├── urls.py                   # Auth URLs
│   ├── tests.py                  # Auth tests
│   └── templates/accounts/
│       ├── login.html
│       └── signup.html
└── store/                        # Main shopping app
    ├── models.py                 # Category, Product, Cart, Order, OrderItem
    ├── forms.py                  # CheckoutForm
    ├── views.py                  # Catalog, cart, checkout, order history
    ├── urls.py                   # Store URLs
    ├── admin.py                  # Customized Django admin
    ├── context_processors.py     # Global cart badge count & nav categories
    ├── tests.py                  # 28 store tests
    ├── migrations/               # Database schema history (0001–0005)
    ├── templatetags/
    │   └── store_tags.py         # inr, category_icon, status_badge filters
    ├── management/commands/
    │   └── seed_store.py         # Idempotent sample catalog seeder
    ├── static/store/
    │   ├── css/style.css         # Liquid Glass design system (zero blue)
    │   └── js/main.js            # Steppers, toggles, auto-submit, confirms
    └── templates/store/
        ├── base.html             # Master layout
        ├── home.html             # Hero, filters, category chips, product grid
        ├── product_detail.html   # Item details, stock, stepper, related items
        ├── cart.html             # Cart management & order summary
        ├── checkout.html         # Shipping form, payment method, summary
        ├── order_history.html    # Receipts, status badges, reorder buttons
        └── includes/
            └── product_card.html # Reusable card component
```

---

## 4. High-Level Request-Response Flow

Every click in the browser follows this lifecycle:

```mermaid
sequenceDiagram
    actor User
    participant Browser
    participant URLs as URLConf (urls.py)
    participant MW as Middleware (Session/CSRF/Auth)
    participant View as View Function (views.py)
    participant DB as Database (models.py)
    participant CP as Context Processor
    participant Tpl as Template + Static CSS/JS

    User->>Browser: Clicks link or submits form
    Browser->>URLs: HTTP GET / POST request
    URLs->>MW: Match route pattern
    MW->>View: Attach request.user & verify CSRF token
    View->>DB: Query / update models (atomic if writing)
    DB-->>View: QuerySet / model instances
    View->>CP: Request cart_item_count & nav_categories
    CP-->>View: Global template context
    View->>Tpl: render(request, template, context)
    Tpl-->>Browser: HTML + CSS + JS response (or HTTP 302 Redirect)
    Browser-->>User: Updated Liquid Glass UI + flash message
```

---

## 5. Database Design (ER Diagram & Models)

```mermaid
erDiagram
    AUTH_USER ||--o{ CART : "has"
    AUTH_USER ||--o{ ORDER : "places"
    CATEGORY ||--o{ PRODUCT : "groups"
    PRODUCT ||--o{ CART : "referenced in"
    ORDER ||--|{ ORDER_ITEM : "contains"
    PRODUCT ||--o{ ORDER_ITEM : "linked (nullable)"

    CATEGORY {
        int id PK
        string name UK
    }
    PRODUCT {
        int id PK
        string name
        decimal price
        text description
        string image
        int category_id FK
        uint stock
    }
    CART {
        int id PK
        int user_id FK
        int product_id FK
        uint quantity
    }
    ORDER {
        int id PK
        int user_id FK
        datetime created_at
        decimal total_amount
        string status
        string payment_method
        string full_name
        string email
        string phone
        string address
        string city
        string state
        string postal_code
    }
    ORDER_ITEM {
        int id PK
        int order_id FK
        int product_id FK
        string product_name
        uint quantity
        decimal unit_price
    }
```

### Important Design Decisions to Learn
- **Why `DecimalField` instead of `FloatField` for money?** Floating-point math produces rounding bugs like `19.99 * 3 = 59.970000000000006`. `Decimal` gives exact base-10 arithmetic.
- **Why duplicate `product_name` and `unit_price` inside `OrderItem`?** If an admin changes a product's price next month (or deletes the product), old receipts in `OrderHistory` must still show the exact name and price the customer originally paid.
- **Why `on_delete=models.SET_NULL` on `Product.category` and `OrderItem.product`?** Deleting a category or product should never wipe out historical products or past orders.
- **Why `UniqueConstraint(fields=['user', 'product'])` on `Cart`?** Guarantees each user has at most one cart row per product — adding again increments `quantity` instead of duplicating rows.

---

## 6. Complete URL Routing Map

| URL Pattern | Name | HTTP Methods | Auth Required | View Function | Purpose |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `/` | `home` | GET | No | `store.views.home` | Catalog, search (`?q=`), category (`?category=`), sort (`?sort=`), in-stock (`?in_stock=1`) |
| `/products/<id>/` | `product_detail` | GET | No | `store.views.product_detail` | Full item view, stock status, quantity stepper, related items |
| `/add/<id>/` | `add_to_cart` | GET, POST | Yes | `store.views.add_to_cart` | Add/merge item into user's cart with atomic stock check |
| `/cart/` | `cart` | GET | Yes | `store.views.cart` | View items, line totals, grand total, stock warnings |
| `/cart/<id>/update/` | `update_cart_item` | POST | Yes | `store.views.update_cart_item` | Update quantity of an owned cart item |
| `/cart/<id>/remove/` | `remove_from_cart` | POST | Yes | `store.views.remove_from_cart` | Remove an owned cart item |
| `/cart/clear/` | `clear_cart` | POST | Yes | `store.views.clear_cart` | Remove all items from the current user's cart |
| `/checkout/` | `checkout` | GET, POST | Yes | `store.views.checkout` | Review order, enter shipping/payment, place order atomically |
| `/orders/` | `order_history` | GET | Yes | `store.views.order_history` | View placed orders, status, payment, shipping, reorder |
| `/accounts/signup/` | `signup` | GET, POST | No | `accounts.views.signup` | Register user, auto-login, optional email |
| `/accounts/login/` | `login` | GET, POST | No | Django `LoginView` | Sign in with `StyledAuthenticationForm` |
| `/accounts/logout/` | `logout` | POST | Yes | Django `LogoutView` | Log out securely via CSRF-protected POST |
| `/admin/` | `admin:index` | GET, POST | Staff | Django Admin | Manage categories, products, carts, and orders |

---

## 7. Core Feature Flows (Step-by-Step)

### A. Search, Category Filter & Sorting Flow
1. Browser sends `GET /?q=phone&category=1&sort=price_asc&in_stock=1`.
2. `store.views.home` validates `sort` against the `SORT_OPTIONS` dictionary (prevents arbitrary `order_by` injection).
3. Applies `Q` filters on `name`, `description`, and `category__name`, optional `category_id`, and optional `stock__gt=0`.
4. Annotates categories with `Count('products')` for the pill badges.
5. Renders `store/home.html` with `has_active_filters` (which hides the hero banner when actively searching so results appear immediately above the fold).

### B. Add-to-Cart Flow
```mermaid
flowchart TD
    A["User clicks Add to Cart"] --> B{"Logged in?"}
    B -- No --> C["Redirect to /accounts/login/?next=..."]
    B -- Yes --> D["Parse & validate quantity >= 1"]
    D --> E{"Invalid quantity?"}
    E -- Yes --> F["Flash error & safe redirect"]
    E -- No --> G["Open transaction.atomic()"]
    G --> H["Lock Product row (select_for_update)"]
    H --> I{"stock < 1?"}
    I -- Yes --> J["Flash 'out of stock' error"]
    I -- No --> K["Compute new_quantity = existing + requested"]
    K --> L{"new_quantity > stock?"}
    L -- Yes --> M["Flash 'Only X available' error"]
    L -- No --> N["Update or create Cart row"]
    N --> O["Flash success & safe redirect"]
```

### C. Atomic Checkout Flow
```mermaid
flowchart TD
    A["POST /checkout/"] --> B["Validate CheckoutForm"]
    B -- Invalid --> C["Re-render checkout with field errors"]
    B -- Valid --> D["Start transaction.atomic()"]
    D --> E["Lock user's Cart rows (select_for_update)"]
    E --> F{"Cart empty?"}
    F -- Yes --> G["Flash error -> redirect /cart/"]
    F -- No --> H["Lock all involved Product rows ordered by id"]
    H --> I{"Every product has enough stock?"}
    I -- No --> J["Rollback -> flash error -> redirect /cart/"]
    I -- Yes --> K["Create Order record (status=confirmed)"]
    K --> L["bulk_create OrderItem price/name snapshots"]
    L --> M["Decrement Product.stock for each product"]
    M --> N["Delete only checked-out Cart rows"]
    N --> O["Commit transaction -> flash success -> redirect /orders/"]
```

> **Tip to learn:** Locking products `.order_by('id')` inside `transaction.atomic()` prevents **deadlocks** if two users check out the same products simultaneously on PostgreSQL.

---

## 8. Templates, Context Processors & Custom Tags

### Template Inheritance Tree
```text
store/base.html  (backdrop orbs, navbar, category bar, alerts, footer)
├── store/home.html                (includes store/includes/product_card.html)
├── store/product_detail.html      (includes store/includes/product_card.html)
├── store/cart.html
├── store/checkout.html
├── store/order_history.html
├── accounts/login.html
└── accounts/signup.html
```

### Global Context Processor (`store/context_processors.py`)
Every template automatically receives:
- `cart_item_count` — sum of quantities in the signed-in user's cart (drives the amber pill badge in the navbar).
- `nav_categories` — first 8 categories (drives the top category strip and footer links).

### Custom Template Filters (`store/templatetags/store_tags.py`)
Use `{% load store_tags %}` at the top of a template:
- `{{ value|inr }}` → formats `134900` as `₹ 1,34,900` and `1499.5` as `₹ 1,499.50`.
- `{{ category.name|category_icon }}` → returns a Bootstrap Icon class (e.g., `bi-phone`, `bi-laptop`, `bi-headphones`).
- `{{ order.status|status_badge }}` → maps order statuses to non-blue Bootstrap badge colors (`dark`, `warning`, `secondary`, `success`, `danger`).

---

## 9. Frontend: Liquid Glass Design System & JavaScript

### Color Palette (Zero Blue)
| Role | Token | Value |
| :--- | :--- | :--- |
| Background gradient | `body` | Warm stone / linen (`#f3f2ed` → `#eaece6` → `#f1efe7`) |
| Primary brand | `--brand` | Deep Emerald (`#047857`) |
| Brand hover | `--brand-dark` | Forest Emerald (`#065f46`) |
| CTA / highlight | `--accent` | Warm Amber (`#f59e0b` → `#ea580c`) |
| Ink / dark glass | `--text-primary` | Obsidian (`#18181b`) |
| Glass surface | `--glass-bg` | `rgba(255, 255, 255, 0.56)` + `blur(22px) saturate(185%)` |

### How the Liquid Glass Effect Works
1. **Ambient Backdrop (`.liquid-backdrop` in `base.html`)**: Four softly blurred emerald, amber, moss, and warm terracotta radial orbs sit behind the page (`position: fixed; z-index: -1`) and gently float via CSS `@keyframes`. Animations disable automatically under `prefers-reduced-motion`.
2. **Frosted Refraction Panels**: Navbar, filter panel, product cards, product detail card, cart/checkout panels, order cards, dropdowns, flash alerts, and auth cards use translucent white fills paired with `backdrop-filter: blur(22px) saturate(185%)`.
3. **Specular Highlights**: Layered `box-shadow` with `inset 0 1px 0 rgba(255, 255, 255, 0.94)` simulates light catching the top beveled edge of glass.
4. **Smoked Glass Contrast**: The hero banner, auth side panel, navbar cart pill, and footer use dark obsidian-emerald smoked glass with an angled light sheen overlay for strong depth and text contrast.
5. **Bootstrap Variable Overrides**: Setting `--bs-primary`, `--bs-link-color`, `.alert-info`, `.btn-outline-primary`, etc. inside `style.css` ensures no default Bootstrap blue leaks through anywhere.

### JavaScript Enhancements (`store/static/store/js/main.js`)
- Quantity `−` / `+` steppers respecting `min` and `max` stock limits.
- Show/hide password toggle buttons on Login and Signup.
- Instant auto-submit on category, sort, and in-stock controls.
- `data-confirm` dialog before destructive actions (Clear Cart).
- Auto-dismiss for non-error flash alerts after 5 seconds.

---

## 10. Security, Concurrency & Data Integrity Patterns

| Pattern | Where Used | What It Protects Against |
| :--- | :--- | :--- |
| CSRF Tokens (`{% csrf_token %}`) | Every POST form (cart, checkout, auth, logout) | Cross-Site Request Forgery |
| `@require_POST` | `update_cart_item`, `remove_from_cart`, `clear_cart`, `logout` | Accidental state changes via links/GET |
| User Scoping (`user=request.user`) | Cart & order queries | One user viewing/modifying another user's cart or orders |
| `_safe_redirect_url()` | `add_to_cart`, `signup` | Open redirect vulnerabilities (`?next=https://evil.com`) |
| `SORT_OPTIONS` whitelist | `home` view | Arbitrary column sorting / query errors |
| `transaction.atomic()` + `select_for_update()` | `add_to_cart`, `checkout` | Race conditions / overselling stock under concurrent requests |
| Django ORM parameterized queries | All views | SQL injection |
| Template auto-escaping | All templates | Cross-Site Scripting (XSS) |

---

## 11. Seeding Data & Django Admin

### Seeding Sample Products
Run the idempotent management command to populate 5 categories and 8 sample products (reusing the 3 images in `media/products/`):

```bash
python manage.py seed_store
```

Running it multiple times is safe — it uses `get_or_create` and never duplicates records.

### Using Django Admin
1. Create a superuser:
   ```bash
   python manage.py createsuperuser
   ```
2. Start the server and open `http://127.0.0.1:8000/admin/`.
3. Manage:
   - **Categories** (shows product count per category)
   - **Products** (inline-edit price and stock directly from the list view!)
   - **Orders** (filter by status/payment, inspect line items via inline table)
   - **Carts** & **Order Items**

---

## 12. Automated Testing Guide

Run the full suite:

```bash
python manage.py test -v 2
```

### What Is Tested (30 Tests Total)
- **`accounts/tests.py` (2 tests)**: Signup with optional email & auto-login; login preserving `?next=` redirect.
- **`store/tests.py` (28 tests)**:
  - Signup, login, logout flows
  - Login protection on cart
  - User-scoped cart isolation & quantity merging
  - Line totals, grand total & Indian INR formatting (`inr` filter)
  - Cart updates, invalid quantities, stock cap enforcement, remove, clear cart
  - Cross-user cart update/remove blocked (404)
  - Add-to-cart POST quantity, safe `next` redirect, external redirect blocking, out-of-stock rejection
  - Search, category filter, sorting (`price_asc` / `price_desc`), in-stock filter
  - Product detail description, category, stock, `cart_qty`, `max_addable`, related products
  - Checkout GET review, empty cart block, stock-shortage rollback, stock decrement, shipping & payment persistence, invalid email rejection
  - Private order history per user

---

## 13. Environment Variables & Deployment

| Variable | Purpose | Default |
| :--- | :--- | :--- |
| `DJANGO_SECRET_KEY` | Cryptographic signing key | Local dev key (override in prod!) |
| `DATABASE_URL` | Database connection URL | `sqlite:///db.sqlite3` |
| `DEBUG` | Enable debug mode & local media serving | `True` |
| `ALLOWED_HOSTS` | Comma-separated hostnames | Render hostname + localhost |

Production checklist:
- Set a strong random `DJANGO_SECRET_KEY`.
- Set `DEBUG=False` and configure proper `ALLOWED_HOSTS`.
- Point `DATABASE_URL` to PostgreSQL.
- Run `python manage.py collectstatic` and `python manage.py migrate`.
- Serve media files via object storage or a web server (Django only serves `MEDIA_URL` when `DEBUG=True`).

---

## 14. Common Commands Cheat Sheet

```bash
# Activate virtual environment
source venv/bin/activate

# System checks & migrations
python manage.py check
python manage.py makemigrations
python manage.py migrate

# Seed sample catalog (idempotent)
python manage.py seed_store

# Run tests
python manage.py test

# Open interactive Django shell
python manage.py shell

# Start dev server
python manage.py runserver
```

---

## 15. Hands-On Practice Exercises

Once you've read Stages 1–7, try building these features yourself to lock in your understanding:

1. **Easy — Add a custom accent color switcher**: Extract emerald vs. crimson vs. amber into a data attribute on `<body>` in `style.css`.
2. **Easy — Add a Coupon Code model**: Add a `Coupon` table (`code`, `discount_percent`, `active`) and apply it in `store/views.py`'s `checkout()` view.
3. **Medium — Wishlist feature**: Add a `Wishlist` model (`UniqueConstraint` on `user` + `product`), toggle view, heart icon on `product_card.html`, and a `/wishlist/` page.
4. **Medium — Pagination**: Wrap `products` in Django's `Paginator` inside `home()` so the grid shows 8–12 products per page while preserving query params.
5. **Advanced — Order Cancellation**: Add a POST-only `cancel_order` view that checks ownership, flips status from `confirmed` to `cancelled`, and atomically restores `Product.stock`.
6. **Advanced — Product Reviews**: Add a `Review` model (`product`, `user`, `rating` 1–5, `comment`, `created_at`), display average rating on `product_detail.html`, and write tests.
