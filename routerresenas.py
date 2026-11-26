from fastapi import Depends, HTTPException
import psycopg
from aplicacion import app
from peliculamodel import resenamodel
from abstracts import Manager
from conexion import getconexion
from dependencias import getmanager


# RUTAS ANIDADAS: la película viaja en la dirección (/peliculas/{peliculaid}/...),
# no en el cuerpo del pedido. Así no puede haber dos ids contradictorios.
@app.post("/peliculas/{peliculaid}/resenas", status_code=201)
def postResena(
    peliculaid: int,
    resena: resenamodel,
    conexion: psycopg.Connection = Depends(getconexion),
    manager: Manager = Depends(getmanager),
):
    res = manager.agregarResena(peliculaid, resena, conexion)
    if res == "sinpelicula":
        raise HTTPException(status_code=404, detail="No existe la película")
    if res == "sinusuario":
        raise HTTPException(status_code=404, detail="No existe el usuario")
    if res == "duplicado":
        raise HTTPException(status_code=409, detail="El usuario ya reseñó esta película")
    return res


@app.get("/peliculas/{peliculaid}/resenas")
def getResenas(
    peliculaid: int,
    conexion: psycopg.Connection = Depends(getconexion),
    manager: Manager = Depends(getmanager),
):
    res = manager.leerResenas(peliculaid, conexion)
    if res == "sinpelicula":
        raise HTTPException(status_code=404, detail="No existe la película")
    return res


@app.get("/peliculas/{peliculaid}/estadisticas")
def getEstadisticas(
    peliculaid: int,
    conexion: psycopg.Connection = Depends(getconexion),
    manager: Manager = Depends(getmanager),
):
    res = manager.leerEstadisticas(peliculaid, conexion)
    if res == "sinpelicula":
        raise HTTPException(status_code=404, detail="No existe la película")
    return res
