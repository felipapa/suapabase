from fastapi import Depends, HTTPException
import psycopg
from aplicacion import app
from peliculamodel import generoagregar
from abstracts import Manager
from conexion import getconexion
from dependencias import getmanager

##el app include podemos usarlo al final

@app.get("/generos")
def getGeneros(
    conexion: psycopg.Connection = Depends(getconexion),
    manager: Manager = Depends(getmanager),
):
    return manager.leerGeneros(conexion)


@app.post("/agregar_genero", status_code=201)
def postBala(
    genero: generoagregar,
    conexion: psycopg.Connection = Depends(getconexion),
    manager: Manager = Depends(getmanager),
):
    res = manager.agregarGenero(genero, conexion)
    if res == "duplicado":
        raise HTTPException(status_code=409, detail="Ya existe ese género")
    return res
