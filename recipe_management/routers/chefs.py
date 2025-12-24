import sqlite3
from typing import List
from fastapi import APIRouter, HTTPException, status, Depends
from models.chef import Chef, ChefCreate
from database import get_db_connection
from auth.security import get_api_key

router = APIRouter()

@router.get("/", response_model=List[Chef])
def get_chefs():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT id, name FROM chefs")
    rows = cur.fetchall()
    conn.close()
    return [{"id": r[0], "name": r[1]} for r in rows]

@router.post("/", response_model=Chef)
def create_chef(chef: ChefCreate, _: str = Depends(get_api_key)):
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute("INSERT INTO chefs (name) VALUES (?)", (chef.name,))
        conn.commit()
        new_id = cur.lastrowid
        return Chef(id=new_id, name=chef.name)
    except sqlite3.IntegrityError:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=f"The chef '{chef.name}' already exists.")
    finally:
        conn.close()

@router.put("/{chef_id}", response_model=Chef)
def update_chef(chef_id: int, chef: ChefCreate, _: str = Depends(get_api_key)):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("UPDATE chefs SET name=? WHERE id=?", (chef.name, chef_id))
    if cur.rowcount == 0:
        conn.close()
        raise HTTPException(status_code=404, detail="Chef not found")
    conn.commit()
    conn.close()
    return Chef(id=chef_id, name=chef.name)

@router.delete("/{chef_id}")
def delete_chef(chef_id: int, _: str = Depends(get_api_key)):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM chefs WHERE id=?", (chef_id,))
    if cur.rowcount == 0:
        conn.close()
        raise HTTPException(status_code=404, detail="Chef not found")
    conn.commit()
    conn.close()
    return {"detail": "Chef deleted"}

