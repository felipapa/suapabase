
DROP TABLE IF EXISTS resenas, peliculas_generos, generos, peliculas, usuarios CASCADE;
DROP TABLE IF EXISTS rewiews, relaciongeneros, users CASCADE;


CREATE TABLE usuarios (
    id        BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    username  TEXT NOT NULL UNIQUE
);


CREATE TABLE peliculas (
    id        BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    titulo    TEXT NOT NULL,
    estreno   INT  NOT NULL,
    portada   TEXT NOT NULL,
    director  TEXT,
    sinopsis  TEXT
);


CREATE TABLE generos (
    id      BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    nombre  TEXT NOT NULL UNIQUE
);


CREATE TABLE peliculas_generos (
    pelicula_id  BIGINT NOT NULL REFERENCES peliculas(id) ON DELETE CASCADE,
    genero_id    BIGINT NOT NULL REFERENCES generos(id)   ON DELETE CASCADE,
    PRIMARY KEY (pelicula_id, genero_id)
);


CREATE TABLE resenas (
    id           BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    usuario_id   BIGINT   NOT NULL REFERENCES usuarios(id)  ON DELETE CASCADE,
    pelicula_id  BIGINT   NOT NULL REFERENCES peliculas(id) ON DELETE CASCADE,
    puntaje      SMALLINT NOT NULL CHECK (puntaje BETWEEN 1 AND 5),
    comentario   TEXT,
    UNIQUE (usuario_id, pelicula_id)   
);

CREATE INDEX idx_peliculas_estreno          ON peliculas(estreno);
CREATE INDEX idx_peliculas_titulo           ON peliculas(LOWER(titulo));
CREATE INDEX idx_peliculas_generos_genero   ON peliculas_generos(genero_id);
CREATE INDEX idx_resenas_pelicula           ON resenas(pelicula_id);
