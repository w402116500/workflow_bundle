# Design

The system uses a Vue frontend, a Spring Boot backend, and MySQL for business data.

## Architecture

- frontend pages handle login, asset list, and result feedback
- backend services provide asset APIs, role checks, and audit logging
- database stores asset master data and operation audit logs

## Testing

- verify login and role boundary
- verify create and update asset flow
- verify query and audit feedback
