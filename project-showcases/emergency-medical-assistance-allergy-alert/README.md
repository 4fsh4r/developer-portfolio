# Emergency Medical Assistance & Allergy Alert — runnable portfolio prototype

**Stack:** Java 17, Spring Boot REST API, HTML, CSS, JavaScript

A small browser interface and backend for recording simulated emergency alerts and exploring an illustrative environmental sensitivity score.

## Run
Requires Java 17 and Maven:
```bash
cd backend
mvn spring-boot:run
```
Open `frontend/index.html`. Backend runs at `http://localhost:8080`.

## API
- `POST /api/alerts` — create a simulated alert.
- `GET /api/alerts` — list alerts in server memory.
- `DELETE /api/alerts/{id}` — delete an alert.
- `GET /api/risk?pollen=20&aqi=30&sensitivity=20` — calculate an illustrative score.

Example request:
```json
{"name":"Alex","message":"Need assistance","allergy":"pollen","location":"Bengaluru"}
```

## Included features
- Record, list and delete demo alerts.
- Store name, message, allergy and optional location in memory.
- Calculate an illustrative score from pollen, AQI and user-entered sensitivity.
- Responsive browser interface; no API keys required.

## Scope and safety
This is a newly authored educational portfolio implementation based on the project description, not a copy of the original team source. Alerts are not sent to anyone and no help is dispatched. The score is a toy formula, not a validated health model. No emergency dispatch, diagnosis, treatment advice, live API integrations or computer-vision gesture recognition are implemented in this baseline.
