-- ============================================================
-- seed.sql  -  Datos de ejemplo. Ejecutar DESPUES de schema.sql
-- Se puede correr varias veces: no repite lo que ya existe.
-- No usa ids fijos: relaciona todo por nombre.
-- ============================================================

-- ---------- usuarios ----------
INSERT INTO usuarios (username) VALUES
    ('ana'), ('bruno'), ('carla'), ('diego'), ('eva')
ON CONFLICT (username) DO NOTHING;

-- ---------- generos ----------
INSERT INTO generos (nombre) VALUES
    ('drama'), ('ciencia ficcion'), ('comedia'), ('terror'), ('accion')
ON CONFLICT (nombre) DO NOTHING;

-- ---------- peliculas ----------
-- Algunas sin director o sin sinopsis (son opcionales).
INSERT INTO peliculas (titulo, estreno, portada, director, sinopsis)
SELECT v.titulo, v.estreno, v.portada, v.director, v.sinopsis
FROM (VALUES
    ('El Padrino',                 1972, 'https://example.com/padrino.jpg',    'Francis Ford Coppola',   'La saga de una familia mafiosa.'),
    ('Blade Runner',              1982, 'https://example.com/bladerunner.jpg', 'Ridley Scott',           'Un cazador de androides en un futuro distopico.'),
    ('Matrix',                    1999, 'https://example.com/matrix.jpg',      'Lana Wachowski',         'Un hacker descubre la verdad sobre su realidad.'),
    ('Parasite',                  2019, 'https://example.com/parasite.jpg',    'Bong Joon-ho',           'Dos familias de clases opuestas se entrelazan.'),
    ('Mad Max: Furia en el camino', 2015, 'https://example.com/madmax.jpg',    'George Miller',          NULL),
    ('El Resplandor',             1980, 'https://example.com/resplandor.jpg',  'Stanley Kubrick',        'Una familia en un hotel aislado.'),
    ('Volver al futuro',          1985, 'https://example.com/bttf.jpg',        'Robert Zemeckis',        NULL),
    ('Relatos salvajes',          2014, 'https://example.com/relatos.jpg',     'Damian Szifron',         'Seis historias sobre la violencia cotidiana.'),
    ('Pulp Fiction',              1994, 'https://example.com/pulp.jpg',        'Quentin Tarantino',      'Historias cruzadas de criminales en Los Angeles.'),
    ('Interestelar',              2014, 'https://example.com/interestelar.jpg','Christopher Nolan',      'Un grupo viaja por un agujero de gusano.'),
    ('Scream',                    1996, 'https://example.com/scream.jpg',      'Wes Craven',             NULL),
    ('Superbad',                  2007, 'https://example.com/superbad.jpg',    NULL,                     'Dos amigos quieren conseguir alcohol para una fiesta.')
) AS v(titulo, estreno, portada, director, sinopsis)
WHERE NOT EXISTS (SELECT 1 FROM peliculas p WHERE p.titulo = v.titulo);

-- ---------- peliculas_generos (relacion N a M) ----------
INSERT INTO peliculas_generos (pelicula_id, genero_id)
SELECT p.id, g.id
FROM (VALUES
    ('El Padrino', 'drama'),
    ('Blade Runner', 'ciencia ficcion'), ('Blade Runner', 'drama'),
    ('Matrix', 'ciencia ficcion'), ('Matrix', 'accion'),
    ('Parasite', 'drama'), ('Parasite', 'comedia'),
    ('Mad Max: Furia en el camino', 'accion'), ('Mad Max: Furia en el camino', 'ciencia ficcion'),
    ('El Resplandor', 'terror'),
    ('Volver al futuro', 'ciencia ficcion'), ('Volver al futuro', 'comedia'),
    ('Relatos salvajes', 'comedia'), ('Relatos salvajes', 'drama'),
    ('Pulp Fiction', 'drama'), ('Pulp Fiction', 'accion'),
    ('Interestelar', 'ciencia ficcion'), ('Interestelar', 'drama'),
    ('Scream', 'terror'),
    ('Superbad', 'comedia')
) AS v(titulo, genero)
JOIN peliculas p ON p.titulo = v.titulo
JOIN generos g ON g.nombre = v.genero
ON CONFLICT DO NOTHING;

-- ---------- resenas ----------
-- Una por usuario y pelicula (la base no deja repetir).
INSERT INTO resenas (usuario_id, pelicula_id, puntaje, comentario)
SELECT u.id, p.id, v.puntaje, v.comentario
FROM (VALUES
    ('ana',   'El Padrino', 5, 'Una obra maestra.'),
    ('bruno', 'El Padrino', 5, 'Insuperable.'),
    ('carla', 'El Padrino', 4, 'Muy buena, un poco lenta.'),
    ('ana',   'Blade Runner', 4, 'Visualmente increible.'),
    ('diego', 'Blade Runner', 3, 'Me aburrio un poco.'),
    ('bruno', 'Matrix', 5, 'Cambio el cine de accion.'),
    ('carla', 'Matrix', 3, 'Buena, pero la segunda me gusto menos.'),
    ('eva',   'Matrix', 4, 'Muy entretenida.'),
    ('ana',   'Parasite', 5, 'Giro final perfecto.'),
    ('eva',   'Parasite', 5, 'Brillante.'),
    ('bruno', 'El Resplandor', 4, 'Muy inquietante.'),
    ('carla', 'Relatos salvajes', 5, 'Genial, argentina y brillante.'),
    ('diego', 'Relatos salvajes', 4, 'Muy divertida.'),
    ('ana',   'Pulp Fiction', 5, 'Dialogos geniales.'),
    ('diego', 'Pulp Fiction', 4, 'Muy original.'),
    ('eva',   'Interestelar', 5, 'Me emociono mucho.'),
    ('bruno', 'Interestelar', 4, 'Gran musica.'),
    ('carla', 'Scream', 2, 'No me asusto.'),
    ('diego', 'Scream', 3, 'Entretenida.'),
    ('eva',   'Superbad', 2, 'Humor flojo.'),
    ('ana',   'Mad Max: Furia en el camino', 4, 'Pura accion.'),
    ('diego', 'Volver al futuro', 5, 'Un clasico.')
) AS v(username, titulo, puntaje, comentario)
JOIN usuarios u ON u.username = v.username
JOIN peliculas p ON p.titulo = v.titulo
ON CONFLICT (usuario_id, pelicula_id) DO NOTHING;
