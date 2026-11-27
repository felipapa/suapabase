from fastapi import APIRouter, Depends, HTTPException
import psycopg
from peliculamodel import peliculamodel, peliculamodel2, relaciongeneromodel
from abstracts import Manager
from conexion import getconexion
from dependencias import getmanager


router = APIRouter()

# tdas 
@router.get("/peliculas")
def getPeliculas(
    conexion: psycopg.Connection = Depends(getconexion),
    manager: Manager = Depends(getmanager),
):
    return manager.leerPeliculas(conexion)


# titulo
@router.get("/leer_peliculas_titulo")
def getPeliculasTitulo(
    titulo: str,
    conexion: psycopg.Connection = Depends(getconexion),
    manager: Manager = Depends(getmanager),
):
    return manager.leerPeliculasTitulo(titulo, conexion)


# director
@router.get("/leer_peliculas_director")
def getPeliculasDirector(
    director: str,
    conexion: psycopg.Connection = Depends(getconexion),
    manager: Manager = Depends(getmanager),
):
    return manager.leerPeliculasDirector(director, conexion)


# genero
@router.get("/leer_peliculas_genero/{generoid}")
def getPeliculasGenero(
    generoid: int,
    conexion: psycopg.Connection = Depends(getconexion),
    manager: Manager = Depends(getmanager),
):
    return manager.leerPeliculasGenero(generoid, conexion)


# años
@router.get("/leer_peliculas_anios")
def getPeliculasAnios(
    aniodesde: int,
    aniohasta: int,
    conexion: psycopg.Connection = Depends(getconexion),
    manager: Manager = Depends(getmanager),
):
    # al revez
    if aniodesde > aniohasta:
        raise HTTPException(status_code=422, detail="aniodesde no puede ser mayor que aniohasta")
    return manager.leerPeliculasAnios(aniodesde, aniohasta, conexion)


# puntaje
@router.get("/leer_peliculas_puntaje")
def getPeliculasPuntaje(
    puntajeminimo: float,
    conexion: psycopg.Connection = Depends(getconexion),
    manager: Manager = Depends(getmanager),
):
    return manager.leerPeliculasPuntaje(puntajeminimo, conexion)


# géneros de una película (la película viaja en la dirección, como en las reseñas)
@router.get("/peliculas/{peliculaid}/generos")
def getGenerosDePelicula(
    peliculaid: int,
    conexion: psycopg.Connection = Depends(getconexion),
    manager: Manager = Depends(getmanager),
):
    res = manager.leerGenerosDePelicula(peliculaid, conexion)
    if res == "sinpelicula":
        raise HTTPException(status_code=404, detail="No existe la película")
    return res


# relacionar

@router.post("/relacionar_pelicula_genero", status_code=201)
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


@router.post("/agregar_pelicula", status_code=201)
def postDataTest(
    pelicula: peliculamodel,
    conexion: psycopg.Connection = Depends(getconexion),
    manager: Manager = Depends(getmanager),
):
    return manager.agregarPelicula(pelicula, conexion)


@router.delete("/eliminar_pelicula/{id}", status_code=204)
def deleteDataTest(
    id: int,
    conexion: psycopg.Connection = Depends(getconexion),
    manager: Manager = Depends(getmanager),
):
    if manager.eliminar(id, conexion) == 0:
        raise HTTPException(status_code=404, detail="No existe la película")


@router.put("/actualizar_pelicula/{id}")
def updateDataTest(
    id: int,
    pelicula: peliculamodel2,
    conexion: psycopg.Connection = Depends(getconexion),
    manager: Manager = Depends(getmanager),
):
    if manager.actualizar(id, pelicula, conexion) == 0:
        raise HTTPException(status_code=404, detail="No existe la película")
