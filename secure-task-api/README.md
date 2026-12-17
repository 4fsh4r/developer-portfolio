# Secure Task API — CRUD foundation

A compact Spring Boot API demonstrating a layered controller/service/repository design with in-memory persistence. This starter intentionally does not claim production authentication: add Spring Security, JWT key management, rate limiting, and persistent storage before deployment.

## Run
```bash
cd secure-task-api
mvn spring-boot:run
```
Requires Java 17+ and Maven. Try GET /api/tasks and POST /api/tasks with JSON {"title":"Review API design"}.
