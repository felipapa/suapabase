from fastapi import Depends, HTTPException
import psycopg
from aplicacion import app
from peliculamodel import usuariomodel
from abstracts import Manager
from conexion import getconexion
from dependencias import getmanager


@app.post("/agregar_usuario", status_code=201)
def postUsuario(
    usuario: usuariomodel,
    conexion: psycopg.Connection = Depends(getconexion),
    manager: Manager = Depends(getmanager),
):
    res = manager.agregarUsuario(usuario, conexion)
    if res == "duplicado":
        raise HTTPException(status_code=409, detail="Ya existe un usuario con ese username")
    return res
