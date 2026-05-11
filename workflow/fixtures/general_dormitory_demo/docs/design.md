# Design

The system uses a Vue frontend, a Spring Boot backend, and MySQL for business data.

## Architecture

- frontend pages handle login, dormitory room lookup, repair submission, accommodation forms, and progress query
- backend services provide user APIs, dormitory-room APIs, accommodation-order APIs, repair-work-order APIs, and notice feedback APIs
- database stores dormitory room master data, accommodation orders, repair work orders, complaint records, and result feedback logs

## Testing

- verify login and role boundary
- verify dormitory room data maintenance and notice publishing
- verify accommodation application and approval flow
- verify repair submission, dispatch, and completion feedback flow
- verify query, complaint result, and status visibility
