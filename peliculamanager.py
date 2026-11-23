import psycopg
from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel

from conexion import getconexion

from peliculamodel import peliculamodel
from peliculamodel import peliculamodel2
from peliculamodel import generomodel
from peliculamodel import generoagregar
from peliculamodel import relaciongeneromodel


from abstracts import Manager

# https://supabase.com/docs/guides/database/joins-and-nesting?queryGroups=language&language=python

class peliculasmanager2(Manager):
    def peliculas(self, conexion: psycopg.Connection):
        return conexion.execute("SELECT * FROM peliculas").fetchall()

    def leerPeliculas(self, conexion: psycopg.Connection):
        return conexion.execute("""
        SELECT
            p.titulo AS titulopelicula,
            p.estreno,
            p.portada,
            p.sinopsis,
            p.director,
            g.genero AS nombregenero
        FROM peliculas AS p
        LEFT JOIN relaciongeneros AS rg ON rg.peliculaid = p.id
        LEFT JOIN generos AS g ON g.id = rg.generoid;

        """).fetchall()

    def genero(self, datos: relaciongeneromodel, conexion: psycopg.Connection):
        conexion.execute(
            "INSERT INTO relaciongeneros (peliculaid, generoid) VALUES (%s, %s)",
            (datos.peliculaid, datos.generoid),
        )
        return {"agregado"}

    def agregarPelicula(self, pelicula: peliculamodel, conexion: psycopg.Connection):
        res = conexion.execute("INSERT INTO peliculas (titulo, estreno, portada, sinopsis, director) VALUES (%s, %s, %s, %s, %s) RETURNING id",
            (pelicula.titulo, pelicula.estreno, pelicula.portada, pelicula.sinopsis, pelicula.director),
        )
        return {"agregado"}

    def agregarGenero(self, genero: generoagregar, conexion: psycopg.Connection):
        res = conexion.execute("INSERT INTO generos (genero) VALUES (%s) RETURNING id",
            (genero.nombre,),
        )
        return {"agregado"}

    def eliminar(self, id: int, conexion: psycopg.Connection):
        conexion.execute("DELETE FROM peliculas WHERE id = %s", (id,))
        return f"Se eliminó {id}"

    def actualizar(
        self, id: int, pelicula: peliculamodel2, conexion: psycopg.Connection
    ):
        conexion.execute("UPDATE peliculas SET titulo = %s, estreno = %s, portada = %s, sinopsis = %s, director = %s WHERE id = %s",
            (pelicula.titulo, pelicula.estreno, pelicula.portada, pelicula.sinopsis, pelicula.director, id),
        )
        return f"Se actualizó {id}"
    
manager = peliculasmanager2()
