from fastapi import FastAPI
from database import create_database
from routers import chefs, recipes, api_key

app = FastAPI(
    title="Recipe Management System",
    description="An API for managing chefs and recipes.",
    version="1.0.0",
)

app.include_router(chefs.router, prefix="/api/chefs", tags=["Chefs"])
app.include_router(recipes.router, prefix="/api/recipes", tags=["Recipes"])
app.include_router(api_key.router, prefix="/api/validate_key", tags=["Auth"])

@app.on_event("startup")
def startup():
    create_database()

