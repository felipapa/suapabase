from fastapi import APIRouter, Depends, HTTPException
import psycopg
from peliculamodel import usuariomodel
from abstracts import Manager
from conexion import getconexion
from dependencias import getmanager

router = APIRouter()


@router.get("/usuarios")
def getUsuarios(
    conexion: psycopg.Connection = Depends(getconexion),
    manager: Manager = Depends(getmanager),
):
    return manager.leerUsuarios(conexion)


@router.post("/agregar_usuario", status_code=201)
def postUsuario(
    usuario: usuariomodel,
    conexion: psycopg.Connection = Depends(getconexion),
    manager: Manager = Depends(getmanager),
):
    res = manager.agregarUsuario(usuario, conexion)
    if res == "duplicado":
        raise HTTPException(status_code=409, detail="Ya existe un usuario con ese username")
    return res
