from pydantic import BaseModel
from typing import List, Optional

class RecipeBase(BaseModel):
    title: str
    chef_id: int
    recipe_link: str = ""
    cuisines: List[str]
    ingredients: List[str]
    difficulty: Optional[str] = None   # e.g. Easy/Medium/Hard
    prep_time_minutes: Optional[int] = None

class RecipeCreate(RecipeBase):
    pass

class Recipe(RecipeBase):
    id: int

