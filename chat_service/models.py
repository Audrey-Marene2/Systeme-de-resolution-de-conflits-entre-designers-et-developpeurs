# Modèle de données pour les messages dans un service de chat
from sqlalchemy import Column, Integer, String, Text, ForeignKey, TIMESTAMP
from sqlalchemy.sql import func
from .database import Base

class Message(Base):
    __tablename__ = "messages"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"))
    auteur_id = Column(Integer, ForeignKey("users.id"))
    role = Column(String(50))
    contenu = Column(Text, nullable=False)
    created_at = Column(TIMESTAMP, server_default=func.now())
    
