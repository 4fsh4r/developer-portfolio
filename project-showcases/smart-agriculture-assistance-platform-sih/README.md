# Smart Agriculture Assistance Platform — runnable portfolio baseline

**Stack:** Java 17, Spring Boot, REST API, HTML, CSS, JavaScript

This portfolio implementation accepts soil and weather inputs and ranks a small sample crop catalogue using a transparent rule-based scoring baseline.

## Run
Requires Java 17 and Maven:
```bash
cd backend
mvn spring-boot:run
```
Open `frontend/index.html`. Backend listens on port 8080.

## API
`POST /api/recommendations`
```json
{"soilType":"red","ph":6.5,"rainfallMm":650,"temperatureC":27,"nitrogen":40,"phosphorus":25,"potassium":30}
```
`GET /api/health`

## Method
The demo compares soil category, rainfall range, temperature range and pH against a small crop catalogue. Output includes a transparent explanation and numeric demo score. Nutrient values are accepted but are not currently weighted.

## Scope and attribution
This is a new portfolio implementation based on the SIH project description, not the original team repository or its source. It uses an in-memory catalogue and rule-based scoring; it does not connect to MySQL, live weather/soil APIs or a trained model. Recommendations are illustrative and must be checked against local agricultural expertise and current district/season guidance.
