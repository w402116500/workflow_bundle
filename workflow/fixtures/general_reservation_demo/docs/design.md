# Design

The system uses a Vue frontend, a Spring Boot backend, and MySQL for business data.

## Architecture

- frontend pages handle login, venue publishing, reservation forms, and schedule query
- backend services provide user APIs, venue/time-slot APIs, reservation-order APIs, and audit logging
- database stores venue master data, reservation orders, approval results, and operation audit logs

## Testing

- verify login and role boundary
- verify venue/time-slot maintenance and publishing
- verify reservation submission, approval, and cancellation flow
- verify query, schedule feedback, and audit visibility
