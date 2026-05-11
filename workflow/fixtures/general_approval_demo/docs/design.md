# Design

The system uses a Vue frontend, a Spring Boot backend, and MySQL for business data.

## Architecture

- frontend pages handle login, application submission, approval timeline query, and notice/result feedback
- backend services provide user APIs, workflow-template APIs, approval-order APIs, approval-node APIs, and feedback-log APIs
- database stores workflow templates, approval orders, node records, leave categories, and result feedback logs

## Testing

- verify login and role boundary
- verify workflow template and approval-node maintenance
- verify application submission and approval routing flow
- verify approval/rejection/resubmission result processing
- verify progress query, notice delivery, and result visibility
