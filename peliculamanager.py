import psycopg
from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel

from conexion import getconexion

from peliculamodel import peliculamodel
from peliculamodel import peliculamodel2
from peliculamodel import generomodel
from peliculamodel import generoagregar
from peliculamodel import relaciongeneromodel
from peliculamodel import usuariomodel
from peliculamodel import resenamodel

from abstracts import Manager

# https://supabase.com/docs/guides/database/joins-and-nesting?queryGroups=language&language=python

class peliculasmanager2(Manager):
    def peliculas(self, conexion: psycopg.Connection):
        return conexion.execute("SELECT * FROM peliculas").fetchall()
    
    #relaciongenero
    def genero(self, datos: relaciongeneromodel, conexion: psycopg.Connection):
        pelicula = conexion.execute(
            "SELECT id FROM peliculas WHERE id = %s", (datos.peliculaid,)
        ).fetchone()
        if pelicula is None:
            return "sinpelicula"

        genero = conexion.execute(
            "SELECT id FROM generos WHERE id = %s", (datos.generoid,)
        ).fetchone()
        if genero is None:
            return "singenero"

        #ejemplo: pelicula id: 1 = astronautas
        #genero id: 2 = accion

        existente = conexion.execute(
            "SELECT pelicula_id FROM peliculas_generos WHERE pelicula_id = %s AND genero_id = %s",
            (datos.peliculaid, datos.generoid),
        ).fetchone()
        if existente is not None:
            return "duplicado"

        conexion.execute(
            "INSERT INTO peliculas_generos (pelicula_id, genero_id) VALUES (%s, %s)",
            (datos.peliculaid, datos.generoid),
        )
        return {"agregado"}

    def agregarPelicula(self, pelicula: peliculamodel, conexion: psycopg.Connection):
        res = conexion.execute("INSERT INTO peliculas (titulo, estreno, portada, sinopsis, director) VALUES (%s, %s, %s, %s, %s) RETURNING id",
            (pelicula.titulo, pelicula.estreno, pelicula.portada, pelicula.sinopsis, pelicula.director),
        )
        return res.fetchone()

    def agregarGenero(self, genero: generoagregar, conexion: psycopg.Connection):
        existente = conexion.execute(
            "SELECT id FROM generos WHERE nombre = %s", (genero.nombre,)
        ).fetchone()
        if existente is not None:
            return "duplicado"

        res = conexion.execute("INSERT INTO generos (nombre) VALUES (%s) RETURNING id",
                (genero.nombre,),
            )
        return res.fetchone()

    def leerGeneros(self, conexion: psycopg.Connection):
        return conexion.execute("SELECT id, nombre FROM generos ORDER BY nombre").fetchall()

    # leer los géneros de UNA película: devuelve una lista con los nombres, por ejemplo ["drama", "terror"].
    # Son dos SELECT normales: primero los ids de género de esa película (tabla peliculas_generos)
    # y después, por cada id, el nombre del género (tabla generos).
    def leerGenerosDePelicula(self, peliculaid: int, conexion: psycopg.Connection):
        pelicula = conexion.execute(
            "SELECT id FROM peliculas WHERE id = %s", (peliculaid,)
        ).fetchone()
        if pelicula is None:
            return "sinpelicula"

        relaciones = conexion.execute(
            "SELECT genero_id FROM peliculas_generos WHERE pelicula_id = %s", (peliculaid,)
        ).fetchall()

        nombres = []
        for relacion in relaciones:
            genero = conexion.execute(
                "SELECT nombre FROM generos WHERE id = %s", (relacion["genero_id"],)
            ).fetchone()
            nombres.append(genero["nombre"])
        return nombres

    # Todas las peliculas.
    def leerPeliculas(self, conexion: psycopg.Connection):
        return conexion.execute("SELECT * FROM peliculas ORDER BY titulo").fetchall()

    # titulo
    def leerPeliculasTitulo(self, titulo: str, conexion: psycopg.Connection):
        return conexion.execute("SELECT * FROM peliculas WHERE titulo = %s", (titulo,)).fetchall()

    # director
    def leerPeliculasDirector(self, director: str, conexion: psycopg.Connection):
        return conexion.execute("SELECT * FROM peliculas WHERE director = %s", (director,)).fetchall()

    #genero
    def leerPeliculasGenero(self, generoid: int, conexion: psycopg.Connection):
        return conexion.execute(
            "SELECT p.* FROM peliculas AS p "
            "JOIN peliculas_generos AS pg ON pg.pelicula_id = p.id "
            "WHERE pg.genero_id = %s ORDER BY p.titulo",
            (generoid,),
        ).fetchall()

    # Filtro por rango de años de estreno.
    def leerPeliculasAnios(self, aniodesde: int, aniohasta: int, conexion: psycopg.Connection):
        return conexion.execute(
            "SELECT * FROM peliculas WHERE estreno >= %s AND estreno <= %s ORDER BY estreno",
            (aniodesde, aniohasta),
        ).fetchall()

    #filtro por puntaje
    def leerPeliculasPuntaje(self, puntajeminimo: float, conexion: psycopg.Connection):
        return conexion.execute(
            "SELECT p.* FROM peliculas AS p "
            "JOIN resenas AS r ON r.pelicula_id = p.id "
            "GROUP BY p.id "
            "HAVING AVG(r.puntaje) >= %s ORDER BY p.titulo",
            (puntajeminimo,),
        ).fetchall()

    def eliminar(self, id: int, conexion: psycopg.Connection):
       res = conexion.execute("DELETE FROM peliculas WHERE id = %s", (id,))
       return res.rowcount
    
    def actualizar(
        self, id: int, pelicula: peliculamodel2, conexion: psycopg.Connection
    ):
        res = conexion.execute("UPDATE peliculas SET titulo = %s, estreno = %s, portada = %s, sinopsis = %s, director = %s WHERE id = %s",
            (pelicula.titulo, pelicula.estreno, pelicula.portada, pelicula.sinopsis, pelicula.director, id),
        )
        return res.rowcount

    def leerUsuarios(self, conexion: psycopg.Connection):
        return conexion.execute("SELECT id, username FROM usuarios ORDER BY username").fetchall()

    def agregarUsuario(self, usuario: usuariomodel, conexion: psycopg.Connection):
        existente = conexion.execute(
            "SELECT id FROM usuarios WHERE username = %s", (usuario.username,)
        ).fetchone()
        if existente is not None:
            return "duplicado"

        return conexion.execute(
            "INSERT INTO usuarios (username) VALUES (%s) RETURNING id",
            (usuario.username,),
        ).fetchone()

    def agregarResena(self, peliculaid: int, resena: resenamodel, conexion: psycopg.Connection):
        pelicula = conexion.execute(
            "SELECT id FROM peliculas WHERE id = %s", (peliculaid,)
        ).fetchone()
        if pelicula is None:
            return "sinpelicula"

        usuario = conexion.execute(
            "SELECT id FROM usuarios WHERE id = %s", (resena.usuarioid,)
        ).fetchone()
        if usuario is None:
            return "sinusuario"

        existente = conexion.execute(
            "SELECT id FROM resenas WHERE usuario_id = %s AND pelicula_id = %s",
            (resena.usuarioid, peliculaid),
        ).fetchone()
        if existente is not None:
            return "duplicado"

        return conexion.execute(
            "INSERT INTO resenas (usuario_id, pelicula_id, puntaje, comentario) "
            "VALUES (%s, %s, %s, %s) RETURNING id",
            (resena.usuarioid, peliculaid, resena.puntaje, resena.comentario),
        ).fetchone()

    def leerResenas(self, peliculaid: int, conexion: psycopg.Connection):
        pelicula = conexion.execute(
            "SELECT id FROM peliculas WHERE id = %s", (peliculaid,)
        ).fetchone()
        if pelicula is None:
            return "sinpelicula"

        return conexion.execute(
            "SELECT r.id, u.username, r.puntaje, r.comentario "
            "FROM resenas AS r "
            "JOIN usuarios AS u ON u.id = r.usuario_id "
            "WHERE r.pelicula_id = %s "
            "ORDER BY r.id",
            (peliculaid,),
        ).fetchall()

    def leerEstadisticas(self, peliculaid: int, conexion: psycopg.Connection):
        pelicula = conexion.execute(
            "SELECT id FROM peliculas WHERE id = %s", (peliculaid,)
        ).fetchone()
        if pelicula is None:
            return "sinpelicula"

        filas = conexion.execute(
            "SELECT puntaje FROM resenas WHERE pelicula_id = %s", (peliculaid,)
        ).fetchall()

        cantidad = len(filas)
        if cantidad == 0:
            return {"cantidad": 0, "promedio": None}

        suma = 0
        for fila in filas:
            suma = suma + fila["puntaje"]
        promedio = suma / cantidad

        return {"cantidad": cantidad, "promedio": promedio}


manager = peliculasmanager2()
