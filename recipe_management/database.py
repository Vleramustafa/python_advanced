import os
import sqlite3
from dotenv import load_dotenv

load_dotenv()
DB_FILE = os.getenv("DATABASE_URL", "recipes.db")

def get_db_connection():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

def create_database():
    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS chefs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS recipes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT,
            chef_id INTEGER,
            recipe_link TEXT,
            cuisines TEXT,
            ingredients TEXT,
            difficulty TEXT,
            prep_time_minutes INTEGER,
            FOREIGN KEY (chef_id) REFERENCES chefs(id)
        )
    """)

    conn.commit()
    conn.close()

def insert_chefs(chef_names, cur):
    chef_ids = {}
    for name in chef_names:
        cur.execute("INSERT OR IGNORE INTO chefs (name) VALUES (?)", (name,))
        cur.execute("SELECT id FROM chefs WHERE name=?", (name,))
        chef_ids[name] = cur.fetchone()[0]
    return chef_ids

def insert_recipes(recipes, chef_ids, cur):
    for r in recipes:
        cuisines_str = ", ".join(r.get("cuisines") or [])
        ingredients_str = ", ".join(r.get("ingredients") or [])
        chef = r.get("chef") or "Unknown"
        cur.execute(
            "INSERT INTO recipes (title, chef_id, recipe_link, cuisines, ingredients, difficulty, prep_time_minutes) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            (
                r.get("title"),
                chef_ids[chef],
                r.get("recipe_link", "") or "",
                cuisines_str,
                ingredients_str,
                r.get("difficulty"),
                r.get("prep_time_minutes"),
            )
        )

def seed_from_api():
    from recipes_seed import fetch_meals

    create_database()
    conn = get_db_connection()
    cur = conn.cursor()

    recipes = fetch_meals(search_term="chicken", limit=20)
    chefs = sorted({r.get("chef") or "Unknown" for r in recipes})
    chef_ids = insert_chefs(chefs, cur)
    insert_recipes(recipes, chef_ids, cur)

    conn.commit()
    conn.close()

if __name__ == "__main__":
    seed_from_api()
    print(f"Database seeded: {DB_FILE}")

