from pydantic import BaseModel, ConfigDict
from typing import Optional
from datetime import datetime

# ==========================================
# 1. SCHÉMAS POUR LES ITEMS (VEILLE TECHNO)
# ==========================================
class ItemBase(BaseModel):
    title: str
    technology: str
    url: Optional[str] = None

class ItemCreate(ItemBase):
    pass

class ItemResponse(ItemBase):
    id: int
    is_completed: bool
    created_at: datetime
    owner_id: Optional[int] = None

    model_config = ConfigDict(from_attributes=True)


# ==========================================
# 2. SCHÉMAS POUR LES UTILISATEURS (AUTH)
# ==========================================
class UserCreate(BaseModel):
    email: str
    password: str

class UserResponse(BaseModel):
    id: int
    email: str
    is_active: bool

    model_config = ConfigDict(from_attributes=True)


# ==========================================
# 3. SCHÉMAS POUR LES JETONS JWT
# ==========================================
class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    email: Optional[str] = None