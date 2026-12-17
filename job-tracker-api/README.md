# Job Application Tracker API

A Spring Boot REST API starter for tracking job applications. Uses an in-memory H2 database for easy local demos.

## Run
```bash
cd job-tracker-api
mvn spring-boot:run
```
Requires Java 17+ and Maven. Base endpoint: http://localhost:8080/api/applications

## Example
```bash
curl -X POST http://localhost:8080/api/applications -H "Content-Type: application/json" -d '{"company":"Example","role":"Backend Intern","status":"APPLIED"}'
curl http://localhost:8080/api/applications
```
