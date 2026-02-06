@startuml
title 🌐 Architecture du système de résolution de conflits entre designer et développeur

!theme spacelab

actor "Utilisateur (Designer / Développeur / Chef de projet)" as User

rectangle "Frontend (Streamlit)" as Frontend {
  component "Interface principale" as UI
  component "Page de Chat" as Chat
  component "Page des Conflits" as ConflitsPage
  component "Page de Connexion" as Connexion
  component "Page de Projet" as Projets
}

rectangle "Backend (Flask API)" as Backend {
  component "Contrôleur REST" as Controller
  component "Service de gestion des conflits" as ConflictService
  component "Module d'appel à l'IA" as AIService
  component "Connecteur PostgreSQL" as DBConnector
}

database "Base de Données PostgreSQL" as DB {
  entity "Users" as Users
  entity "Conflicts" as Conflicts
  entity "Solutions" as Solutions
  entity "Comments" as Comments
}

cloud "Module d'IA" as AI {
  component "Encodage sémantique (Embeddings)" as Embedding
  component "Calcul de similarité cosinus" as Similarity
  component "Génération de suggestions" as Suggestion
}

'==== Flux principal ===='
User --> UI : Interagit via l’interface Streamlit
UI --> ConflitsPage : Saisie ou consultation de conflits
ConflitsPage --> Controller : Envoie requêtes HTTP (POST / GET)
Controller --> ConflictService : Gère la logique métier
ConflictService --> DBConnector : Accès aux données
DBConnector --> DB : Lecture / Écriture (conflicts, users, solutions, comments)

'==== Appel à l’IA ===='
ConflictService --> AIService : Analyse le texte du conflit
AIService --> Embedding : Transforme le texte en vecteur
Embedding --> Similarity : Compare avec les conflits existants
Similarity --> DBConnector : Récupère les anciens vecteurs
Similarity --> Suggestion : Sélectionne les plus pertinents
Suggestion --> AIService : Retourne les résultats

AIService --> Controller : Envoie les résultats de similarité
Controller --> Chat : Retourne les suggestions à l’utilisateur
Chat --> User : Affiche les solutions similaires proposées

@enduml