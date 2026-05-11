# Design

The system uses a Vue frontend, a Spring Boot backend, and MySQL for business data.

## Architecture

- frontend pages handle login, dashboard overview, metric query, report export, and warning feedback
- backend services provide user APIs, dashboard-metric APIs, report-export APIs, warning-rule APIs, and feedback-log APIs
- database stores metric definitions, dashboard widget data, warning results, export records, and feedback logs

## Testing

- verify login and role boundary
- verify metric/widget maintenance and dashboard publication
- verify warning-rule configuration and result processing
- verify report query, export, and panel feedback flow
- verify personal result visibility and dashboard summary display
