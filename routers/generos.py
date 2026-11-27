from fastapi import APIRouter, Depends, HTTPException
import psycopg
from peliculamodel import generoagregar
from abstracts import Manager
from conexion import getconexion
from dependencias import getmanager

router = APIRouter()


@router.get("/generos")
def getGeneros(
    conexion: psycopg.Connection = Depends(getconexion),
    manager: Manager = Depends(getmanager),
):
    return manager.leerGeneros(conexion)


@router.post("/agregar_genero", status_code=201)
def postBala(
    genero: generoagregar,
    conexion: psycopg.Connection = Depends(getconexion),
    manager: Manager = Depends(getmanager),
):
    res = manager.agregarGenero(genero, conexion)
    if res == "duplicado":
        raise HTTPException(status_code=409, detail="Ya existe ese género")
    return res
