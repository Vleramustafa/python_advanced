import os
import pandas as pd
import streamlit as st
import requests
import plotly.express as px
from dotenv import load_dotenv
from datetime import datetime

load_dotenv()
BASE_URL = os.getenv("BASE_URL", "http://127.0.0.1:8000/api")

st.sidebar.title("Navigation")
option = st.sidebar.selectbox("Choose a dashboard", ["Chefs Dashboard", "Recipes Dashboard", "Visualizations"])

api_key_input = st.text_input("Enter API Key", type="password")

def validate_api_key(api_key: str) -> bool:
    r = requests.get(f"{BASE_URL}/validate_key/", headers={"api-key": api_key})
    return r.status_code == 200

def get_chefs():
    r = requests.get(f"{BASE_URL}/chefs/")
    return r.json() if r.status_code == 200 else []

def add_chef(api_key: str, name: str):
    return requests.post(f"{BASE_URL}/chefs/", json={"name": name}, headers={"api-key": api_key})

def update_chef(api_key: str, chef_id: int, name: str):
    return requests.put(f"{BASE_URL}/chefs/{chef_id}", json={"name": name}, headers={"api-key": api_key})

def delete_chef(api_key: str, chef_id: int):
    return requests.delete(f"{BASE_URL}/chefs/{chef_id}", headers={"api-key": api_key})

def get_recipes():
    r = requests.get(f"{BASE_URL}/recipes/")
    return r.json() if r.status_code == 200 else []

def add_recipe(api_key: str, payload: dict):
    return requests.post(f"{BASE_URL}/recipes/", json=payload, headers={"api-key": api_key})

def update_recipe(api_key: str, recipe_id: int, payload: dict):
    return requests.put(f"{BASE_URL}/recipes/{recipe_id}", json=payload, headers={"api-key": api_key})

def delete_recipe(api_key: str, recipe_id: int):
    return requests.delete(f"{BASE_URL}/recipes/{recipe_id}", headers={"api-key": api_key})

def chefs_dashboard(api_key: str):
    st.title("Chefs Management")

    st.subheader("Existing Chefs")
    chefs = get_chefs()
    st.dataframe(pd.DataFrame(chefs), use_container_width=True)

    st.subheader("Add New Chef")
    new_name = st.text_input("Chef Name")
    if st.button("Add Chef"):
        if new_name.strip():
            r = add_chef(api_key, new_name.strip())
            if r.status_code == 200:
                st.success("Chef added successfully!")
            else:
                st.error(r.json().get("detail", r.text))
        else:
            st.error("Chef name cannot be empty.")

    action = st.radio("What would you like to do?", options=["Update Chef", "Delete Chef"])

    if action == "Update Chef" and chefs:
        selected = st.selectbox("Select Chef to Update", options=[c["name"] for c in chefs])
        new_val = st.text_input("New Chef Name", value=selected)
        if st.button("Update Chef"):
            chef_id = next((c["id"] for c in chefs if c["name"] == selected), None)
            r = update_chef(api_key, chef_id, new_val.strip())
            if r.status_code == 200:
                st.success("Chef updated successfully!")
            else:
                st.error(r.json().get("detail", r.text))

    if action == "Delete Chef" and chefs:
        selected = st.selectbox("Select Chef to Delete", options=[c["name"] for c in chefs])
        if st.button("Delete Chef"):
            chef_id = next((c["id"] for c in chefs if c["name"] == selected), None)
            r = delete_chef(api_key, chef_id)
            if r.status_code == 200:
                st.success("Chef deleted successfully!")
            else:
                st.error(r.json().get("detail", r.text))

def recipes_dashboard(api_key: str):
    st.title("Recipes Management")

    st.subheader("Existing Recipes")
    recipes = get_recipes()
    chefs = get_chefs()
    id_to_name = {c["id"]: c["name"] for c in chefs}

    display = []
    for r in recipes:
        row = dict(r)
        row["chef"] = id_to_name.get(r["chef_id"], "Unknown")
        row["cuisines"] = ", ".join(r.get("cuisines", []))
        row["ingredients"] = ", ".join(r.get("ingredients", []))
        display.append(row)
    st.dataframe(pd.DataFrame(display), use_container_width=True)

    st.subheader("Add New Recipe")
    title = st.text_input("Title")
    chef_name = st.selectbox("Select Chef", options=[c["name"] for c in chefs] if chefs else [])
    cuisines_txt = st.text_input("Cuisines (comma-separated)")
    ingredients_txt = st.text_area("Ingredients (comma-separated)", height=80)
    difficulty = st.selectbox("Difficulty", options=["Easy", "Medium", "Hard"])
    prep = st.number_input("Prep time (minutes)", min_value=1, max_value=600, step=1, value=30)

    if st.button("Add Recipe"):
        if title.strip() and chefs and ingredients_txt.strip():
            chef_id = next((c["id"] for c in chefs if c["name"] == chef_name), None)
            payload = {
                "title": title.strip(),
                "chef_id": chef_id,
                "recipe_link": "",
                "cuisines": [x.strip() for x in cuisines_txt.split(",") if x.strip()],
                "ingredients": [x.strip() for x in ingredients_txt.split(",") if x.strip()],
                "difficulty": difficulty,
                "prep_time_minutes": int(prep)
            }
            r = add_recipe(api_key, payload)
            if r.status_code == 200:
                st.success("Recipe added successfully!")
            else:
                st.error(r.json().get("detail", r.text))
        else:
            st.error("Title, Ingredients, and an existing Chef are required.")

    action = st.radio("What would you like to do?", options=["Update Recipe", "Delete Recipe"], key="recipe_action")

    if action == "Update Recipe" and recipes and chefs:
        selected_title = st.selectbox("Select Recipe to Update", options=[r["title"] for r in recipes])
        recipe = next((r for r in recipes if r["title"] == selected_title), None)

        if recipe:
            title2 = st.text_input("Title", value=recipe["title"])
            chef2 = st.selectbox(
                "Select Chef",
                options=[c["name"] for c in chefs],
                index=max(0, [c["id"] for c in chefs].index(recipe["chef_id"])) if recipe["chef_id"] in [c["id"] for c in chefs] else 0
            )
            cuisines2 = st.text_input("Cuisines (comma-separated)", value=", ".join(recipe.get("cuisines", [])))
            ingredients2 = st.text_area("Ingredients (comma-separated)", value=", ".join(recipe.get("ingredients", [])), height=80)
            difficulty2 = st.selectbox("Difficulty", options=["Easy", "Medium", "Hard"], index=["Easy","Medium","Hard"].index(recipe.get("difficulty") or "Medium"))
            prep2 = st.number_input("Prep time (minutes)", min_value=1, max_value=600, step=1, value=int(recipe.get("prep_time_minutes") or 30))

            if st.button("Update Recipe"):
                chef_id2 = next((c["id"] for c in chefs if c["name"] == chef2), None)
                payload = {
                    "title": title2.strip(),
                    "chef_id": chef_id2,
                    "recipe_link": recipe.get("recipe_link", ""),
                    "cuisines": [x.strip() for x in cuisines2.split(",") if x.strip()],
                    "ingredients": [x.strip() for x in ingredients2.split(",") if x.strip()],
                    "difficulty": difficulty2,
                    "prep_time_minutes": int(prep2)
                }
                r = update_recipe(api_key, recipe["id"], payload)
                if r.status_code == 200:
                    st.success("Recipe updated successfully!")
                else:
                    st.error(r.json().get("detail", r.text))

    if action == "Delete Recipe" and recipes:
        selected = st.selectbox("Select Recipe to Delete", options=[r["title"] for r in recipes], key="delete_recipe")
        if st.button("Delete Recipe"):
            recipe_id = next((r["id"] for r in recipes if r["title"] == selected), None)
            r = delete_recipe(api_key, recipe_id)
            if r.status_code == 200:
                st.success("Recipe deleted successfully!")
            else:
                st.error(r.json().get("detail", r.text))

def visualizations_dashboard():
    st.title("Visualizations Dashboard")

    recipes = get_recipes()
    chefs = get_chefs()
    if not recipes:
        st.warning("No recipe data available for visualizations.")
        return

    df = pd.DataFrame(recipes)
    id_to_name = {c["id"]: c["name"] for c in chefs}
    df["chef"] = df["chef_id"].map(id_to_name).fillna("Unknown")

    # Expand cuisines for simple charts
    df["cuisine_primary"] = df["cuisines"].apply(lambda x: x[0] if isinstance(x, list) and len(x) else "Unknown")

    st.sidebar.title("Filters")
    chef_options = ["All"] + sorted(df["chef"].unique().tolist())
    selected_chef = st.sidebar.selectbox("Select Chef", options=chef_options)

    diff_options = ["All"] + ["Easy", "Medium", "Hard"]
    selected_diff = st.sidebar.selectbox("Difficulty", options=diff_options)

    min_prep = int(df["prep_time_minutes"].dropna().min()) if df["prep_time_minutes"].notna().any() else 1
    max_prep = int(df["prep_time_minutes"].dropna().max()) if df["prep_time_minutes"].notna().any() else 60
    if min_prep == max_prep:
        st.sidebar.info(f"All recipes have prep time = {min_prep} minutes")
        selected_prep = (min_prep, max_prep)
    else:
        selected_prep = st.sidebar.slider(
            "Prep time range",
            min_value=min_prep,
            max_value=max_prep,
            value=(min_prep, max_prep),
    )

    filtered = df.copy()
    if selected_chef != "All":
        filtered = filtered[filtered["chef"] == selected_chef]
    if selected_diff != "All":
        filtered = filtered[filtered["difficulty"] == selected_diff]
    filtered = filtered[(filtered["prep_time_minutes"].fillna(min_prep) >= selected_prep[0]) & (filtered["prep_time_minutes"].fillna(max_prep) <= selected_prep[1])]

    if filtered.empty:
        st.warning("No recipes match the selected filters.")
        return

    st.subheader("Recipes by Prep Time (minutes)")
    by_prep = filtered.groupby("prep_time_minutes").size().reset_index(name="Count")
    st.plotly_chart(px.bar(by_prep, x="prep_time_minutes", y="Count", text="Count"), use_container_width=True)

    st.subheader("Recipes by Cuisine")
    by_cuisine = filtered.groupby("cuisine_primary").size().reset_index(name="Count").sort_values("Count", ascending=False).head(20)
    st.plotly_chart(px.bar(by_cuisine, x="cuisine_primary", y="Count", text="Count"), use_container_width=True)

if option == "Visualizations":
    visualizations_dashboard()
elif api_key_input and validate_api_key(api_key_input):
    if option == "Chefs Dashboard":
        chefs_dashboard(api_key_input)
    elif option == "Recipes Dashboard":
        recipes_dashboard(api_key_input)
else:
    st.error("Invalid API Key or API Key is missing.")

