from fastapi import FastAPI, Depends
import psycopg
from peliculamodel import peliculamodel, peliculamodel2, generoagregar
from peliculamanager import peliculasmanager2
from conexion import getconexion  
from peliculamodel import relaciongeneromodel

app = FastAPI()
manager = peliculasmanager2()


@app.get("/relacion")
def get_data_test(
    conexion: psycopg.Connection = Depends(getconexion),
):
    return manager.leerPeliculas(conexion)

@app.post("/relacionar_pelicula_genero")
def postRelacionGenero(
    datos: relaciongeneromodel,
    conexion: psycopg.Connection = Depends(getconexion),
):
    return manager.genero(datos, conexion)


@app.post("/agregar_pelicula")
def postDataTest(
    pelicula: peliculamodel,
    conexion: psycopg.Connection = Depends(getconexion),
):
    return manager.agregarPelicula(pelicula, conexion)


@app.post("/agregar_genero")
def postBala(
    genero: generoagregar,
    conexion: psycopg.Connection = Depends(getconexion),
):
    return manager.agregarGenero(genero, conexion)


@app.delete("/eliminar_pelicula/{id}")
def deleteDataTest(
    id: int,
    conexion: psycopg.Connection = Depends(getconexion),
):
    return manager.eliminar(id, conexion)


@app.put("/actualizar_pelicula/{id}")
def updateDataTest(
    id: int,
    pelicula: peliculamodel2,
    conexion: psycopg.Connection = Depends(getconexion),
):
    return manager.actualizar(id, pelicula, conexion)
