# Design

The system uses a Vue frontend, a Spring Boot backend, and MySQL for business data.

## Architecture

- frontend pages handle login, work-order submission, notice publishing, and progress query
- backend services provide user APIs, repair-order APIs, dispatch/status APIs, and audit logging
- database stores repair master data, work orders, result feedback, and operation audit logs

## Testing

- verify login and role boundary
- verify repair category maintenance and notice publishing
- verify work-order submission, dispatch, and status flow
- verify query, feedback, and audit visibility
