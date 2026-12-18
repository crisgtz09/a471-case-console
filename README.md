# A471 Case Console

A small full-stack lab for managing synthetic security cases. Python HTTP API, SQLite persistence and accessible HTML/JavaScript UI. Demonstrates API design, input validation, parameterized SQL, state updates, error handling and integration testing.

## Run locally
Python 3.11+; no packages required.
```bash
python server.py
python -m unittest discover -s tests -v
```
Open http://127.0.0.1:8080. Create a synthetic case and change its state. All data remains in a local SQLite file.

## API
- GET /api/cases — list cases
- POST /api/cases — JSON object with title
- POST /api/cases/{id} — JSON object with state: new, review, closed

## Scope and limitations
The application binds to localhost only and has no authentication, authorization, multi-user workflow, or production deployment support. Never expose it to a network or enter real incident data. This lab demonstrates full-stack fundamentals and API automation; it does not demonstrate Spring Boot, Angular or MySQL specifically. Those need independently validated implementations. Related portfolio: https://crisgtz09.github.io/#proyectos
