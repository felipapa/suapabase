from fastapi import Depends, HTTPException
import psycopg
from aplicacion import app
from peliculamodel import peliculamodel, peliculamodel2, relaciongeneromodel
from abstracts import Manager
from conexion import getconexion
from dependencias import getmanager

# En "manager: Manager = Depends(getmanager)": funciona igual que
# "conexion = Depends(getconexion)". FastAPI llama a getmanager() y entrega el resultado.
# La ruta pide un "Manager" (la interfaz de abstracts.py) y no sabe cuál es el de verdad.


# Estos parámetros (buscar, generoid, etc.) NO están en la ruta, así que FastAPI los toma
# de lo que viene después del "?" en la dirección. Por ejemplo:
#   /peliculas?buscar=matrix&aniodesde=1990&aniohasta=2005&orden=estreno&direccion=desc
# El valor que está después del "=" es el que se usa si el cliente no manda nada.
# "" (texto vacío) y 0 quieren decir "este filtro no se usa".
@app.get("/peliculas")
def getPeliculas(
    buscar: str = "",
    generoid: int = 0,
    aniodesde: int = 0,
    aniohasta: int = 0,
    puntajeminimo: float = 0,
    orden: str = "titulo",
    direccion: str = "asc",
    conexion: psycopg.Connection = Depends(getconexion),
    manager: Manager = Depends(getmanager),
):
    if aniohasta != 0 and aniodesde > aniohasta:
        raise HTTPException(status_code=422, detail="aniodesde no puede ser mayor que aniohasta")

    return manager.listarPeliculas(buscar, generoid, aniodesde, aniohasta, puntajeminimo, orden, direccion, conexion)


@app.get("/peliculas/{peliculaid}")
def getPelicula(
    peliculaid: int,
    conexion: psycopg.Connection = Depends(getconexion),
    manager: Manager = Depends(getmanager),
):
    res = manager.leerPelicula(peliculaid, conexion)
    if res == "sinpelicula":
        raise HTTPException(status_code=404, detail="No existe la película")
    return res


@app.post("/relacionar_pelicula_genero", status_code=201)
def postRelacionGenero(
    datos: relaciongeneromodel,
    conexion: psycopg.Connection = Depends(getconexion),
    manager: Manager = Depends(getmanager),
):
    res = manager.genero(datos, conexion)
    if res == "sinpelicula":
        raise HTTPException(status_code=404, detail="No existe la película")
    if res == "singenero":
        raise HTTPException(status_code=404, detail="No existe el género")
    if res == "duplicado":
        raise HTTPException(status_code=409, detail="Esa película ya tiene ese género")
    return res


@app.post("/agregar_pelicula", status_code=201)
def postDataTest(
    pelicula: peliculamodel,
    conexion: psycopg.Connection = Depends(getconexion),
    manager: Manager = Depends(getmanager),
):
    return manager.agregarPelicula(pelicula, conexion)


@app.delete("/eliminar_pelicula/{id}", status_code=204)
def deleteDataTest(
    id: int,
    conexion: psycopg.Connection = Depends(getconexion),
    manager: Manager = Depends(getmanager),
):
    if manager.eliminar(id, conexion) == 0:
        raise HTTPException(status_code=404, detail="No existe la película")


@app.put("/actualizar_pelicula/{id}")
def updateDataTest(
    id: int,
    pelicula: peliculamodel2,
    conexion: psycopg.Connection = Depends(getconexion),
    manager: Manager = Depends(getmanager),
):
    if manager.actualizar(id, pelicula, conexion) == 0:
        raise HTTPException(status_code=404, detail="No existe la película")
