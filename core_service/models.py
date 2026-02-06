# models.py ces classes reflètent les tables créées dans ton SQL. Les relations aident SQLAlchemy à charger les objets liés.
from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, ForeignKey, func
from sqlalchemy.orm import relationship
from .database import Base
from datetime import datetime


timestamp = Column(DateTime(timezone=True), server_default=func.now())


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    nom = Column(String)
    role = Column(String)
    email = Column(String, unique=True, nullable=False) 

    messages = relationship("Message", back_populates="user")


class Project(Base):
    __tablename__ = "projects"
    id = Column(Integer, primary_key=True, index=True)
    slug = Column(String, unique=True, index=True, nullable=False)
    nom = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    password_hash = Column(String, nullable=False)  # 👈 ajouté ici
    created_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    conflicts = relationship("Conflict", back_populates="project", cascade="all, delete-orphan")


class Conflict(Base):
    __tablename__ = "conflicts"
    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), index=True)
    titre = Column(String, nullable=False)
    description = Column(Text, nullable=False)
    auteur_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    categorie = Column(String, nullable=True)
    statut = Column(String, default="ouvert")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    project = relationship("Project", back_populates="conflicts")
    solutions = relationship("Solution", back_populates="conflict", cascade="all, delete-orphan")

class Solution(Base):
    __tablename__ = "solutions"
    id = Column(Integer, primary_key=True, index=True)
    conflict_id = Column(Integer, ForeignKey("conflicts.id"), index=True)
    auteur_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    texte = Column(Text, nullable=False)
    score_ia = Column(Integer, default=0)
    score_humain = Column(Integer, default=0)
    votes_up = Column(Integer, default=0)
    votes_down = Column(Integer, default=0)
    accepted = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    conflict = relationship("Conflict", back_populates="solutions")
    comments = relationship("Comment", back_populates="solution", cascade="all, delete-orphan")

class Comment(Base):
    __tablename__ = "comments"
    id = Column(Integer, primary_key=True, index=True)
    solution_id = Column(Integer, ForeignKey("solutions.id"), index=True)
    auteur_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    texte = Column(Text, nullable=False)
    rating = Column(Integer, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    solution = relationship("Solution", back_populates="comments")


# class Message(Base):
#     __tablename__ = "messages"

#     id = Column(Integer, primary_key=True, index=True)
#     contenu = Column(String, nullable=False)
#     timestamp = Column(DateTime, default=datetime.utcnow) 
#     user_id = Column(Integer, ForeignKey("users.id"))
#     project_id = Column(Integer, ForeignKey("projects.id"))

#     user = relationship("User", back_populates="messages")

# models.py
class MessageImage(Base):
    __tablename__ = "message_images"

    id = Column(Integer, primary_key=True, index=True)
    message_id = Column(Integer, ForeignKey("messages.id", ondelete="CASCADE"))
    file_name = Column(String(255), nullable=False)
    file_path = Column(Text, nullable=False)
    uploaded_at = Column(DateTime, default=datetime.utcnow)

    # Relation inverse : un message peut avoir plusieurs images
    message = relationship("Message", back_populates="images")


# Ajoute cette ligne dans la classe Message existante :
class Message(Base):
    __tablename__ = "messages"

    id = Column(Integer, primary_key=True, index=True)
    contenu = Column(String, nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow)
    user_id = Column(Integer, ForeignKey("users.id"))
    project_id = Column(Integer, ForeignKey("projects.id"))

    user = relationship("User", back_populates="messages")
    images = relationship("MessageImage", back_populates="message", cascade="all, delete-orphan")  # 🔹 nouveau
