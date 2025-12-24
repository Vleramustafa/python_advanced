import sqlite3
from typing import List
from fastapi import APIRouter, HTTPException, status, Depends
from models.recipe import Recipe, RecipeCreate
from database import get_db_connection
from auth.security import get_api_key

router = APIRouter()

@router.get("/", response_model=List[Recipe])
def get_recipes():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT id, title, chef_id, recipe_link, cuisines, ingredients, difficulty, prep_time_minutes FROM recipes")
    rows = cur.fetchall()
    conn.close()

    def split_csv(s):
        return [x.strip() for x in (s or "").split(",") if x.strip()]

    return [
        {
            "id": r[0],
            "title": r[1],
            "chef_id": r[2],
            "recipe_link": r[3] or "",
            "cuisines": split_csv(r[4]),
            "ingredients": split_csv(r[5]),
            "difficulty": r[6],
            "prep_time_minutes": r[7],
        }
        for r in rows
    ]

@router.post("/", response_model=Recipe)
def create_recipe(recipe: RecipeCreate, _: str = Depends(get_api_key)):
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cuisines_str = ",".join(recipe.cuisines)
        ingredients_str = ",".join(recipe.ingredients)
        cur.execute(
            "INSERT INTO recipes (title, chef_id, recipe_link, cuisines, ingredients, difficulty, prep_time_minutes) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            (
                recipe.title,
                recipe.chef_id,
                recipe.recipe_link,
                cuisines_str,
                ingredients_str,
                recipe.difficulty,
                recipe.prep_time_minutes,
            ),
        )
        conn.commit()
        new_id = cur.lastrowid
        return Recipe(id=new_id, **recipe.model_dump())
    except sqlite3.IntegrityError:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=f"The recipe '{recipe.title}' already exists.")
    finally:
        conn.close()

@router.put("/{recipe_id}", response_model=Recipe)
def update_recipe(recipe_id: int, recipe: RecipeCreate, _: str = Depends(get_api_key)):
    conn = get_db_connection()
    cur = conn.cursor()
    cuisines_str = ",".join(recipe.cuisines)
    ingredients_str = ",".join(recipe.ingredients)
    cur.execute(
        "UPDATE recipes SET title=?, chef_id=?, recipe_link=?, cuisines=?, ingredients=?, difficulty=?, prep_time_minutes=? "
        "WHERE id=?",
        (
            recipe.title,
            recipe.chef_id,
            recipe.recipe_link,
            cuisines_str,
            ingredients_str,
            recipe.difficulty,
            recipe.prep_time_minutes,
            recipe_id,
        ),
    )
    if cur.rowcount == 0:
        conn.close()
        raise HTTPException(status_code=404, detail="Recipe not found")
    conn.commit()
    conn.close()
    return Recipe(id=recipe_id, **recipe.model_dump())

@router.delete("/{recipe_id}")
def delete_recipe(recipe_id: int, _: str = Depends(get_api_key)):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM recipes WHERE id=?", (recipe_id,))
    if cur.rowcount == 0:
        conn.close()
        raise HTTPException(status_code=404, detail="Recipe not found")
    conn.commit()
    conn.close()
    return {"detail": "Recipe deleted"}

