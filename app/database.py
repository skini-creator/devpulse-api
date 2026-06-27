import os
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

# On récupère l'URL de la BDD injectée par Docker Compose
DATABASE_URL = os.getenv("DATABASE_URL")

# L'engine est le moteur qui gère les connexions à Postgres
engine = create_engine(DATABASE_URL)

# Chaque requête HTTP aura sa propre session de base de données isolée
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# La classe de base dont hériteront tous nos futurs modèles SQL (tables)
Base = declarative_base()


# Un "Dependency Injection" pour ouvrir/fermer la connexion proprement à chaque requête
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()