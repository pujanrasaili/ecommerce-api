# Changelog

## [1.1.0] - 2026-12-20

### Added

- Application factory and isolated test environments.
- Administrator provisioning through Flask CLI.
- Product and cart input validation.
- Cart quantity update endpoint.
- Authentication rate limiting.
- JSON HTTP error handlers.
- Environment configuration template.
- Automated Windows and Linux CI.
- 168 automated tests.

### Changed

- Improved product pagination and deterministic ordering.
- Replaced legacy SQLAlchemy primary key queries.
- Introduced decimal arithmetic for monetary calculations.
- Streamlined backend dependencies.
- Expanded API documentation.

### Fixed

- Administrator privilege escalation during registration.
- Malformed registration and login requests.
- Registration integrity conflicts.
- Unrestricted product field updates.
- Invalid shopping cart quantities.
- Cart quantities exceeding available stock.
- Checkout inventory consistency and transaction rollback.

### Security

- Customer-specific cart and order access.
- Environment-based application and JWT secrets.
- One-hour JWT access token expiration.
- IP-based authentication request limits.

## [1.0.0]

- Initial e-commerce REST API implementation.
