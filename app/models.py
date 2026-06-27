from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from .database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    is_active = Column(Boolean, default=True)

    # Relation : Un utilisateur peut avoir plusieurs veilles technologiques
    items = relationship("Item", back_populates="owner")


# On met à jour le modèle Item pour le lier à un utilisateur
class Item(Base):
    __tablename__ = "items"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True, nullable=False)
    technology = Column(String, index=True, nullable=False)
    url = Column(String, nullable=True)
    is_completed = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Clé étrangère pour lier l'item à un utilisateur
    owner_id = Column(Integer, ForeignKey("users.id"))
    
    # Relation inverse
    owner = relationship("User", back_populates="items")