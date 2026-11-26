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
            return "sin pelicula"

        genero = conexion.execute(
            "SELECT id FROM generos WHERE id = %s", (datos.generoid,)
        ).fetchone()
        if genero is None:
            return "sin genero"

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

    def leerPelicula(self, id: int, conexion: psycopg.Connection):
        pelicula = conexion.execute(
            "SELECT id, titulo, estreno, portada, director, sinopsis FROM peliculas WHERE id = %s",
            (id,),
        ).fetchone()
        if pelicula is None:
            return "sinpelicula"

        pelicula["generos"] = conexion.execute(
            "SELECT g.id, g.nombre "
            "FROM peliculas_generos AS pg "
            "JOIN generos AS g ON g.id = pg.genero_id "
            "WHERE pg.pelicula_id = %s ORDER BY g.nombre",
            (id,),
        ).fetchall()
        return pelicula

## sacar lo de arriba

    def listarPeliculas(self, buscar, generoid, aniodesde, aniohasta, puntajeminimo, orden, direccion, conexion: psycopg.Connection):
        # ---- 1) ORDEN: solo se aceptan estas opciones (lista cerrada) ----
        # Lo que el cliente escribe NUNCA se pega en la consulta. Se usa solo para
        # ELEGIR una de estas columnas, que las escribimos nosotros acá.
        columnas = {
            "titulo": "p.titulo",
            "estreno": "p.estreno",
        }
        # Si el orden que mandan no está en la lista, se usa "titulo".
        if orden not in columnas:
            orden = "titulo"

        columna = columnas[orden]
        # Si la dirección no es "desc" (por ejemplo "asc" o cualquier otra cosa), queda ASC.
        if direccion == "desc":
            sentido = "DESC"
        else:
            sentido = "ASC"

        # ---- 2) FILTROS ----
        # "WHERE 1 = 1" siempre es verdadero: sirve de base para ir pegando
        # " AND ..." solo por cada filtro que el cliente haya mandado.
        # Los datos del cliente van en la lista "valores" y la consulta los
        # recibe con %s (nunca se escriben dentro del texto de la consulta).
        where = "WHERE 1 = 1"
        valores = []

        # Cada filtro se aplica solo si el cliente lo mandó. Si no lo mandó,
        # tiene su valor "vacío" ("" para el texto y 0 para los números).
        if buscar != "":
            # ILIKE es como LIKE pero sin distinguir mayúsculas de minúsculas.
            # Los % de los costados significan "cualquier cosa antes y después".
            where = where + " AND (p.titulo ILIKE %s OR p.director ILIKE %s)"
            valores.append("%" + buscar + "%")
            valores.append("%" + buscar + "%")

        if generoid != 0:
            # EXISTS pregunta: "¿existe al menos una fila así?". Con esto el filtro
            # por género NO repite películas, aunque tengan varios géneros.
            where = where + (
                " AND EXISTS (SELECT 1 FROM peliculas_generos AS pg "
                "WHERE pg.pelicula_id = p.id AND pg.genero_id = %s)"
            )
            valores.append(generoid)

        if aniodesde != 0:
            where = where + " AND p.estreno >= %s"
            valores.append(aniodesde)

        if aniohasta != 0:
            where = where + " AND p.estreno <= %s"
            valores.append(aniohasta)

        # HAVING es como WHERE pero para cálculos (acá, el promedio).
        having = ""
        if puntajeminimo != 0:
            having = "HAVING AVG(r.puntaje) >= %s"
            valores.append(puntajeminimo)

        # ---- 3) LA CONSULTA ----
        # LEFT JOIN resenas: une cada película con sus reseñas (las que no tienen
        #   ninguna también aparecen).
        # GROUP BY p.id: junta todas las reseñas de una película en UNA sola fila,
        #   para poder contarlas (COUNT) y promediarlas (AVG).
        # NULLS LAST: las películas sin reseñas (promedio vacío) van al final.
        consulta = (
            "SELECT p.id, p.titulo, p.estreno, p.portada, p.director, p.sinopsis, "
            "COUNT(r.id) AS cantidadresenas, ROUND(AVG(r.puntaje), 2) AS promedio "
            "FROM peliculas AS p "
            "LEFT JOIN resenas AS r ON r.pelicula_id = p.id "
            + where +
            " GROUP BY p.id "
            + having +
            " ORDER BY " + columna + " " + sentido + " NULLS LAST, p.id"
        )
        
        items = conexion.execute(consulta, valores).fetchall()  # type: ignore
        # A cada película se le agrega la lista de sus géneros.
        for pelicula in items:
            pelicula["generos"] = conexion.execute(
                "SELECT g.id, g.nombre "
                "FROM peliculas_generos AS pg "
                "JOIN generos AS g ON g.id = pg.genero_id "
                "WHERE pg.pelicula_id = %s ORDER BY g.nombre",
                (pelicula["id"],),
            ).fetchall()

        return {"total": len(items), "items": items}


# sacar lo de arriba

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
