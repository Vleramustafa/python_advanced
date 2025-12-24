# Recipe Management System (FastAPI + SQLite + Streamlit)

Same features as your Book Management project, but with a different topic:
- Entities: Chefs and Recipes
- SQLite database
- FastAPI backend with API-key protection for POST/PUT/DELETE
- Streamlit dashboard for CRUD + visualizations + filters
- API key generator that appends keys to `.env`
- Optional seeding script that fetches starter recipes from TheMealDB public API

## 1) Setup
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

Create `.env`:
```bash
cp .env.example .env
```

## 2) Generate an API key (optional)
```bash
python generate_key.py
```

## 3) Seed database with starter data (optional)
```bash
python database.py
```
This calls TheMealDB public API and inserts a small starter dataset.
If your network blocks external requests, just skip this step and add data from the dashboard.

## 4) Run backend
```bash
uvicorn main:app --reload
```
Swagger: http://127.0.0.1:8000/docs

## 5) Run dashboard
```bash
streamlit run app.py
```

## Protected endpoints
Use header:
`api-key: <your-key>`

## Endpoints
- GET    /api/chefs/
- POST   /api/chefs/             (protected)
- PUT    /api/chefs/{id}         (protected)
- DELETE /api/chefs/{id}         (protected)

- GET    /api/recipes/
- POST   /api/recipes/           (protected)
- PUT    /api/recipes/{id}       (protected)
- DELETE /api/recipes/{id}       (protected)

- GET    /api/validate_key/      (protected)

