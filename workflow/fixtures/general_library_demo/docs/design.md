# Design

The system uses a Vue frontend, a Spring Boot backend, and MySQL for business data.

## Architecture

- frontend pages handle login, catalog management, borrowing forms, and query feedback
- backend services provide user APIs, book APIs, borrow-order APIs, and audit logging
- database stores book master data, borrow orders, return results, and operation audit logs

## Testing

- verify login and role boundary
- verify catalog maintenance and inventory update
- verify borrow and return workflow
- verify query, statistics, and audit feedback
