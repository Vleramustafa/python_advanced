from pydantic import BaseModel

class ChefBase(BaseModel):
    name: str

class ChefCreate(ChefBase):
    pass

class Chef(ChefBase):
    id: int

