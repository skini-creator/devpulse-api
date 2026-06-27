from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from typing import List
import jwt

from .database import engine, Base, get_db
from . import models, schemas, security

# Crée les tables dans PostgreSQL si elles n'existent pas encore
models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="DevPulse API")

# Outil FastAPI pour extraire le token Bearer des en-têtes HTTP
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")


# --- FONCTION DÉPENDANCE POUR PROTÉGER LES ROUTES ---
def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Token de connexion invalide ou expiré",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, security.SECRET_KEY, algorithms=[security.ALGORITHM])
        email: str = payload.get("sub")
        if email is None:
            raise credentials_exception
    except jwt.PyJWTError:
        raise credentials_exception
        
    user = db.query(models.User).filter(models.User.email == email).first()
    if user is None:
        raise credentials_exception
    return user


# --- ROUTES AUTHENTIFICATION ---

@app.post("/auth/register", response_model=schemas.UserResponse, status_code=201, tags=["Auth"])
def register(user_in: schemas.UserCreate, db: Session = Depends(get_db)):
    # Vérifier si l'email existe déjà
    db_user = db.query(models.User).filter(models.User.email == user_in.email).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Cet email est déjà utilisé")
    
    # Créer l'utilisateur avec le mot de passe haché
    hashed_pwd = security.hash_password(user_in.password)
    new_user = models.User(email=user_in.email, hashed_password=hashed_pwd)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user


@app.post("/auth/login", response_model=schemas.Token, tags=["Auth"])
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    # Rechercher l'utilisateur (FastAPI utilise 'username' pour le champ de login du formulaire)
    user = db.query(models.User).filter(models.User.email == form_data.username).first()
    if not user or not security.verify_password(form_data.password, user.hashed_password):
        raise HTTPException(status_code=400, detail="Email ou mot de passe incorrect")
    
    # Générer le jeton JWT
    access_token = security.create_access_token(data={"sub": user.email})
    return {"access_token": access_token, "token_type": "bearer"}


# --- ROUTES ITEMS (VEILLE TECHNO SÉCURISÉE) ---

@app.post("/items/", response_model=schemas.ItemResponse, status_code=201, tags=["Items"])
def create_item(
    item: schemas.ItemCreate, 
    db: Session = Depends(get_db), 
    current_user: models.User = Depends(get_current_user) # Route protégée !
):
    # On enregistre l'item en lui assignant l'id de l'utilisateur connecté
    db_item = models.Item(**item.model_dump(), owner_id=current_user.id)
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    return db_item


@app.get("/items/", response_model=List[schemas.ItemResponse], tags=["Items"])
def read_items(db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    # Un utilisateur ne voit QUE ses propres veilles technologiques
    return db.query(models.Item).filter(models.Item.owner_id == current_user.id).all()


@app.put("/items/{item_id}", response_model=schemas.ItemResponse, tags=["Items"])
def update_item(item_id: int, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    db_item = db.query(models.Item).filter(models.Item.id == item_id, models.Item.owner_id == current_user.id).first()
    if db_item is None:
        raise HTTPException(status_code=404, detail="Veille techno introuvable ou non autorisée")
    
    db_item.is_completed = True
    db.commit()
    db.refresh(db_item)
    return db_item


@app.delete("/items/{item_id}", status_code=204, tags=["Items"])
def delete_item(item_id: int, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    db_item = db.query(models.Item).filter(models.Item.id == item_id, models.Item.owner_id == current_user.id).first()
    if db_item is None:
        raise HTTPException(status_code=404, detail="Veille techno introuvable ou non autorisée")
    
    db.delete(db_item)
    db.commit()
    return {"message": "Élément supprimé avec succès"}


# --- ROUTE SYSTEM ---
@app.get("/", tags=["System"])
def read_root():
    return {"status": "healthy", "project": "DevPulse API"}