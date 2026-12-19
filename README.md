# E-Commerce REST API

[![Python API Tests](https://github.com/pujanrasaili/ecommerce-api/actions/workflows/python-tests.yml/badge.svg)](https://github.com/pujanrasaili/ecommerce-api/actions/workflows/python-tests.yml)
![Python](https://img.shields.io/badge/Python-3.13-blue)
![Framework](https://img.shields.io/badge/Framework-Flask-green)
![Tests](https://img.shields.io/badge/Tests-168-success)

A RESTful e-commerce backend built with Flask, SQLAlchemy and JWT authentication. The API supports product management, customer accounts, shopping carts and order processing.

## Features

- Customer registration and JWT authentication
- Role-based administrator authorization
- Secure administrator provisioning through Flask CLI
- Product creation, updates and deletion
- Product search, filtering and pagination
- Shopping cart management and quantity updates
- Inventory validation and transactional checkout
- Customer-specific order history
- Decimal arithmetic for monetary calculations
- Authentication rate limiting
- JSON HTTP error responses
- Automated testing on Windows and Linux

## Technology Stack

| Component | Technology |
|---|---|
| Language | Python 3.13 |
| Framework | Flask |
| ORM | SQLAlchemy |
| Default database | SQLite |
| Authentication | Flask-JWT-Extended |
| Rate limiting | Flask-Limiter |
| API documentation | Flasgger |
| Testing | unittest |
| CI | GitHub Actions |

## Installation

```bash
git clone https://github.com/pujanrasaili/ecommerce-api.git
cd ecommerce-api
python -m venv venv
```

Activate the virtual environment on Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

On Linux or macOS:

```bash
source venv/bin/activate
```

Install dependencies and start the application:

```bash
python -m pip install -r requirements.txt
python app.py
```

The development API runs at http://127.0.0.1:5000.

## Environment Configuration

| Variable | Purpose |
|---|---|
| SECRET_KEY | Flask application secret |
| JWT_SECRET_KEY | JWT signing secret |
| DATABASE_URL | SQLAlchemy database connection URL |
| RATELIMIT_STORAGE_URI | Rate limiter storage backend |

Set these variables in the operating system environment.
The .env.example file is a configuration reference and is not automatically loaded by the application configuration.

Development secrets are generated when environment secrets are absent. Persistent secrets must be configured for deployed applications.

## Administrator Setup

After initializing the database by running the application, create an administrator using:

```bash
python -m flask --app app create-admin
```

Public registration creates customer accounts only.

## API Endpoints

| Method | Endpoint | Access |
|---|---|---|
| POST | /api/register | Public |
| POST | /api/login | Public |
| GET | /api/products | Public |
| GET | /api/products/{id} | Public |
| POST | /api/products | Admin |
| PUT | /api/products/{id} | Admin |
| DELETE | /api/products/{id} | Admin |
| GET | /api/cart | Authenticated |
| POST | /api/cart | Authenticated |
| PUT | /api/cart/{item_id} | Owner |
| DELETE | /api/cart/{item_id} | Owner |
| POST | /api/orders | Authenticated |
| GET | /api/orders | Authenticated |
| GET | /api/orders/{order_id} | Owner |

Protected endpoints require an authorization header:

```text
Authorization: Bearer YOUR_ACCESS_TOKEN
```

## Product Pagination

Example request:

```text
GET /api/products?page=1&per_page=10&category=Electronics&search=keyboard
```

The maximum page size is 100 products.

## Authentication Rate Limits

- Login: 10 requests per minute per IP address.
- Registration: 5 requests per minute per IP address.

## Testing

Run the automated test suite:

```bash
python -B -m unittest discover -v
```

The suite contains 168 tests covering authentication, authorization, configuration, product management, pagination, shopping carts, checkout, order ownership, monetary calculations and error handling.

GitHub Actions runs the suite on Windows and Linux.

## Security and Deployment Limitations

- Passwords are stored using secure password hashing.
- JWT access tokens expire after one hour.
- Checkout uses conditional inventory updates and transaction rollback.
- Cart quantities do not reserve inventory.
- Concurrent checkout behavior requires further integration testing.
- Database monetary fields remain floating-point values.
- Production rate limiting requires shared storage.
- Production deployment requires HTTPS, persistent secrets, database migrations and a production WSGI server.
- Existing administrator accounts should be audited when upgrading.

This project is intended for educational and portfolio purposes and requires additional hardening before commercial deployment.

## Author

Pujan Rasaili

GitHub: https://github.com/pujanrasaili
