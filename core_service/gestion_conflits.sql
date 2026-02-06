-- -- Database: gestion_conflits

-- -- DROP DATABASE IF EXISTS gestion_conflits;

-- -- CREATE DATABASE gestion_conflits
-- --     WITH
-- --     OWNER = postgres
-- --     ENCODING = 'UTF8'
-- --     LC_COLLATE = 'French_France.1252'
-- --     LC_CTYPE = 'French_France.1252'
-- --     LOCALE_PROVIDER = 'libc'
-- --     TABLESPACE = pg_default
-- --     CONNECTION LIMIT = -1
-- --     IS_TEMPLATE = False;

	 
-- 	CREATE TABLE users (
-- 	    id SERIAL PRIMARY KEY,
-- 	    nom VARCHAR(100) NOT NULL,
-- 	    email VARCHAR(100),
-- 	    role VARCHAR(50),
-- 	    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
-- 	);
	
-- 	CREATE TABLE projects (
-- 	    id SERIAL PRIMARY KEY,
-- 	    slug VARCHAR(100) UNIQUE NOT NULL,
-- 	    nom VARCHAR(200) NOT NULL,
-- 	    description TEXT,
-- 	    created_by INT REFERENCES users(id),
-- 	    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
-- 	);
	
-- 	CREATE TABLE conflicts (
-- 	    id SERIAL PRIMARY KEY,
-- 	    project_id INT REFERENCES projects(id),
-- 	    titre VARCHAR(200) NOT NULL,
-- 	    description TEXT NOT NULL,
-- 	    auteur_id INT REFERENCES users(id),
-- 	    categorie VARCHAR(100),
-- 	    statut VARCHAR(50) DEFAULT 'ouvert',
-- 	    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
-- 	);
	
-- 	CREATE TABLE solutions (
-- 	    id SERIAL PRIMARY KEY,
-- 	    conflict_id INT REFERENCES conflicts(id),
-- 	    auteur_id INT REFERENCES users(id),
-- 	    texte TEXT NOT NULL,
-- 	    score_ia INT DEFAULT 0,
-- 	    score_humain INT DEFAULT 0,
-- 	    votes_up INT DEFAULT 0,
-- 	    votes_down INT DEFAULT 0,
-- 	    accepted BOOLEAN DEFAULT FALSE,
-- 	    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
-- 	);
	
-- 	CREATE TABLE comments (
-- 	    id SERIAL PRIMARY KEY,
-- 	    solution_id INT REFERENCES solutions(id),
-- 	    auteur_id INT REFERENCES users(id),
-- 	    texte TEXT NOT NULL,
-- 	    rating INT,
-- 	    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
-- 	);

-- 	SELECT * FROM comments


-- -- 2️⃣ Donner les privilèges
-- GRANT ALL PRIVILEGES ON DATABASE gestion_conflits TO postgres;

--  ajouter des mdp haché aux comptes existants

-- UPDATE projects
-- SET password_hash = E'mdp_haché'
-- WHERE id = 4;