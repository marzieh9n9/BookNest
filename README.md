# BookNest — Bookstore Backend API

BookNest is a bookstore backend API built with **Python, Django, Django REST Framework, and PostgreSQL**. It provides book and category management, JWT authentication, customer-specific shopping carts, saved delivery addresses, order checkout, and a simulated payment flow.

> **Payment notice:** The payment endpoint is for demonstration purposes only. It does not connect to a bank or charge real money.

## Features

- Book listing, details, search, filtering, sorting, and pagination
- Admin-only book creation, update, and deletion
- Category management through Django Admin
- Registration with email and password
- Email/password login with JWT access and refresh tokens
- Password reset using a six-digit email OTP
  - OTP is stored as a hash
  - OTP expires after five minutes
  - Maximum of five verification attempts
  - A verified reset token expires after five minutes and can be used once
- A separate shopping cart for each authenticated user
- Add, update, and remove cart items
- Saved delivery addresses, including a default address
- Checkout from the authenticated user's cart
- Server-side price calculation and stock validation
- Atomic order creation and stock reduction
- Order listing, detail, and cancellation
- Stock restoration when an eligible order is cancelled
- Simulated payment status update (no real payment processing)
- OpenAPI schema, Swagger UI, and ReDoc
- Automated API and checkout/security tests

## Tech Stack

- Python 3.13
- Django 6
- Django REST Framework
- PostgreSQL
- Simple JWT
- drf-spectacular (OpenAPI / Swagger / ReDoc)
- django-cors-headers
- python-decouple
- dj-database-url

## Project Structure

```text
BookNest/
├── booknest/
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
├── inventory/
│   ├── migrations/
│   ├── auth_views.py
│   ├── models.py
│   ├── permissions.py
│   ├── serializers.py
│   ├── tests.py
│   ├── test_checkout_security.py
│   ├── urls.py
│   └── views.py
├── .env.example
├── .gitignore
├── .python-version
├── manage.py
├── requirements.txt
├── schema.yml
└── README.md
```

## Local Development Setup

The commands below use Windows PowerShell. Run them from the project root.

### 1. Clone the repository

```powershell
git clone https://github.com/marzieh9n9/BookNest.git
cd BookNest
```

### 2. Create and activate a virtual environment

```powershell
py -3.13 -m venv venv
.\venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, use the activation method allowed by your local PowerShell policy, or run the commands using the virtual environment's Python executable directly.

### 3. Install dependencies

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 4. Configure environment variables

Copy the example file:

```powershell
Copy-Item .env.example .env
```

Open `.env` and set the values for your local environment. Do not commit `.env` or paste its secrets into public issues, screenshots, or source code.

Required Django settings:

```dotenv
SECRET_KEY=replace-with-a-long-random-secret-key
DEBUG=True
ENVIRONMENT=development
ALLOWED_HOSTS=127.0.0.1,localhost
```

For local PostgreSQL, leave `DATABASE_URL` empty and configure the `DB_*` values:

```dotenv
DATABASE_URL=
DB_NAME=booknest
DB_USER=postgres
DB_PASSWORD=your-local-postgres-password
DB_HOST=localhost
DB_PORT=5432
DB_SSLMODE=prefer
```

Alternatively, set `DATABASE_URL` to a PostgreSQL connection URL. When `DATABASE_URL` is set, it takes precedence over the individual `DB_*` variables.

Configure local frontend origins as needed:

```dotenv
FRONTEND_URL=http://localhost:3000
CORS_ALLOWED_ORIGINS=http://localhost:3000,http://127.0.0.1:3000,http://localhost:5173,http://127.0.0.1:5173
CSRF_TRUSTED_ORIGINS=http://localhost:3000,http://127.0.0.1:3000
```

### 5. Apply database migrations

```powershell
python manage.py migrate
```

### 6. Create an administrator

```powershell
python manage.py createsuperuser
```

### 7. Start the development server

```powershell
python manage.py runserver
```

The local API is available at:

```text
http://127.0.0.1:8000/api/
```

## Email Configuration

For local development, the project can use SMTP settings from `.env`:

```dotenv
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_USE_SSL=False
EMAIL_HOST_USER=your-gmail-address@gmail.com
EMAIL_HOST_PASSWORD=your-google-app-password
DEFAULT_FROM_EMAIL=your-gmail-address@gmail.com
EMAIL_TIMEOUT=20
```

For Gmail SMTP, use a Google **App Password** generated for the account after 2-Step Verification is enabled. Do not use the account's normal Google password. The sender address should match `EMAIL_HOST_USER`.

Vercel permits outbound SMTP connections except on port 25, but recommends a dedicated transactional email provider for more reliable production delivery. Gmail SMTP is retained here for low-volume project testing and demonstration; it is not a high-volume email service.

Keep all SMTP passwords and sender credentials in environment variables. Never commit them to Git.

## API Base URL

Local development:

```text
http://127.0.0.1:8000/api/
```

After deployment, replace this with the deployed backend's `/api/` URL.

## API Endpoints

All paths below are relative to the API base URL. Endpoints marked **Auth** require a JWT access token in the `Authorization` header:

```http
Authorization: Bearer <access_token>
```

### Books

| Method | Endpoint | Access | Description |
|---|---|---|---|
| GET | `/books/` | Public | List books |
| POST | `/books/` | Staff | Create a book |
| GET | `/books/{id}/` | Public | Retrieve a book |
| PUT | `/books/{id}/` | Staff | Replace a book |
| PATCH | `/books/{id}/` | Staff | Partially update a book |
| DELETE | `/books/{id}/` | Staff | Delete a book |

Book listing supports these query parameters:

- `search`: search by title or author
- `stock`: filter by exact stock quantity
- `price`: filter by exact price
- `category`: filter by category ID
- `ordering`: one of `price`, `-price`, `stock`, `-stock`, `title`, `-title`
- `page`: page number

Example:

```text
GET /api/books/?search=django&ordering=price&page=1
```

### Authentication

| Method | Endpoint | Access | Description |
|---|---|---|---|
| POST | `/auth/register/` | Public | Register with email and password |
| POST | `/auth/login/` | Public | Login with email and password; returns JWT tokens |
| POST | `/token/` | Public | Simple JWT token endpoint |
| POST | `/token/refresh/` | Public | Refresh an access token |
| POST | `/auth/password-reset/` | Public | Request a password-reset OTP by email |
| POST | `/auth/password-reset/verify/` | Public | Verify the six-digit OTP |
| POST | `/auth/password-reset/confirm/` | Public | Set a new password using the reset token |

Registration request:

```json
{
  "email": "customer@example.com",
  "password": "A-strong-password-123",
  "password_confirm": "A-strong-password-123"
}
```

Email login request:

```json
{
  "email": "customer@example.com",
  "password": "A-strong-password-123"
}
```

The custom email login endpoint returns `access` and `refresh` tokens.

Password reset requests:

```json
{
  "email": "customer@example.com"
}
```

OTP verification request:

```json
{
  "email": "customer@example.com",
  "code": "123456"
}
```

The verification response includes a short-lived `reset_token`. Use it to confirm the new password:

```json
{
  "reset_token": "<reset-token-from-verification-response>",
  "new_password": "Another-strong-password-123",
  "confirm_password": "Another-strong-password-123"
}
```

### Shopping Cart

| Method | Endpoint | Access | Description |
|---|---|---|---|
| GET | `/cart/` | Auth | Retrieve the current user's cart |
| DELETE | `/cart/` | Auth | Clear the current user's cart |
| POST | `/cart/items/` | Auth | Add a book to the cart |
| PATCH | `/cart/items/{id}/` | Auth | Change the quantity of a cart item |
| DELETE | `/cart/items/{id}/` | Auth | Remove a cart item |

Add a book request:

```json
{
  "book_id": 1,
  "quantity": 2
}
```

Update quantity request:

```json
{
  "quantity": 3
}
```

The server checks stock and calculates cart totals. A user's cart is not accessible to another user.

### Checkout and Orders

| Method | Endpoint | Access | Description |
|---|---|---|---|
| POST | `/checkout/` | Auth | Create an order from the current user's cart |
| GET | `/orders/` | Auth | List the current user's orders; staff can view all orders |
| GET | `/orders/{id}/` | Auth | Retrieve an order owned by the current user; staff can view all orders |
| POST | `/orders/{id}/cancel/` | Auth | Cancel an eligible pending order |
| POST | `/orders/{id}/simulate-payment/` | Auth | Simulate payment for the current user's pending order |

Checkout request:

```json
{
  "recipient_first_name": "Alex",
  "recipient_last_name": "Customer",
  "phone_number": "+12345678900",
  "city": "Example City",
  "postal_code": "12345",
  "shipping_address": "Example Street, Building 1, Unit 2"
}
```

Checkout uses the authenticated user's cart. The server checks current stock, calculates prices from the database, stores the order-item price snapshot, decreases stock in a database transaction, and clears the cart after successful order creation.

The simulated payment endpoint only changes the order's demo payment status. It does not process a real payment.

### Saved Addresses

| Method | Endpoint | Access | Description |
|---|---|---|---|
| GET | `/addresses/` | Auth | List the current user's saved addresses |
| POST | `/addresses/` | Auth | Create a saved address |
| GET | `/addresses/{id}/` | Auth | Retrieve an address owned by the current user |
| PATCH | `/addresses/{id}/` | Auth | Update an address owned by the current user |
| DELETE | `/addresses/{id}/` | Auth | Delete an address owned by the current user |

Address request example:

```json
{
  "label": "Home",
  "recipient_first_name": "Alex",
  "recipient_last_name": "Customer",
  "phone_number": "+12345678900",
  "city": "Example City",
  "postal_code": "12345",
  "address_line": "Example Street, Building 1, Unit 2",
  "is_default": true
}
```

### API Documentation

When the server is running, use:

| Resource | URL |
|---|---|
| OpenAPI schema | `http://127.0.0.1:8000/api/schema/` |
| Swagger UI | `http://127.0.0.1:8000/api/docs/` |
| ReDoc | `http://127.0.0.1:8000/api/redoc/` |

The generated OpenAPI file can be refreshed with:

```powershell
python manage.py spectacular --file schema.yml --validate
```

## Django Admin

Open:

```text
http://127.0.0.1:8000/admin/
```

Sign in with the superuser created by `python manage.py createsuperuser` to manage books, categories, and orders through Django Admin.

## Running Tests

Run the complete test suite:

```powershell
python manage.py test
```

Run the main API tests:

```powershell
python manage.py test inventory.tests --verbosity 2
```

Run the checkout and security tests:

```powershell
python manage.py test inventory.test_checkout_security --verbosity 2
```

Check installed package compatibility:

```powershell
python -m pip check
```

Run Django's system checks:

```powershell
python manage.py check
```

## Production Environment Variables

Configure these as environment variables in the hosting platform. Values shown here are names and descriptions only; use private values in the hosting dashboard.

| Variable | Purpose |
|---|---|
| `SECRET_KEY` | Private Django signing key |
| `DEBUG` | Set to `False` |
| `ENVIRONMENT` | Set to `production` |
| `ALLOWED_HOSTS` | Allowed backend hostnames, comma-separated; Vercel also provides `VERCEL_URL` |
| `DATABASE_URL` | PostgreSQL connection URL; use the pooled URL for normal serverless requests |
| `FRONTEND_URL` | Public React frontend URL |
| `CORS_ALLOWED_ORIGINS` | Exact frontend origins allowed to call the API |
| `CSRF_TRUSTED_ORIGINS` | Trusted HTTPS origins, comma-separated |
| `EMAIL_HOST` | `smtp.gmail.com` |
| `EMAIL_PORT` | `587` |
| `EMAIL_USE_TLS` | `True` |
| `EMAIL_USE_SSL` | `False` |
| `EMAIL_HOST_USER` | Gmail sender address |
| `EMAIL_HOST_PASSWORD` | Google App Password (not the regular account password) |
| `DEFAULT_FROM_EMAIL` | Same Gmail sender address |

Do not commit real environment values to the repository. For database migrations, use a direct/unpooled PostgreSQL connection where required by the database provider; do not run migrations concurrently from multiple deployment instances.

## Deployment Status

The source repository is the canonical place for the backend code. The production backend URL and live API documentation URL should be added here after a successful deployment and end-to-end verification.

## License

No license has been specified yet.
