import requests

def fetch_meals(search_term: str = "chicken", limit: int = 20):
    """Fetch a small list of meals from TheMealDB public API."""
    url = f"https://www.themealdb.com/api/json/v1/1/search.php?s={search_term}"
    r = requests.get(url, timeout=30)
    r.raise_for_status()
    data = r.json()
    meals = data.get("meals") or []
    out = []
    for m in meals[:limit]:
        title = m.get("strMeal") or "Untitled"
        link = m.get("strSource") or m.get("strYoutube") or ""
        cuisine = m.get("strArea") or ""
        # collect ingredients (up to 20 fields)
        ingredients = []
        for i in range(1, 21):
            ing = (m.get(f"strIngredient{i}") or "").strip()
            if ing:
                ingredients.append(ing)
        out.append({
            "title": title,
            "recipe_link": link,
            "cuisines": [cuisine] if cuisine else [],
            "ingredients": ingredients,
            "difficulty": "Medium",
            "prep_time_minutes": 30,
            "chef": "TheMealDB"
        })
    return out

if __name__ == "__main__":
    meals = fetch_meals()
    print(f"Fetched {len(meals)} meals")
    print(meals[:2])

