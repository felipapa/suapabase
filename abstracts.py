from abc import ABC, abstractmethod
import psycopg
from peliculamodel import peliculamodel, peliculamodel2, generoagregar
from peliculamodel import relaciongeneromodel, usuariomodel, resenamodel

class Manager(ABC):

    @abstractmethod
    def agregarPelicula(self, pelicula: peliculamodel, conexion: psycopg.Connection):
        pass

    @abstractmethod
    def leerPelicula(self, id: int, conexion: psycopg.Connection):
        pass

    @abstractmethod
    def listarPeliculas(self, buscar, generoid, aniodesde, aniohasta, puntajeminimo, orden, direccion, conexion: psycopg.Connection):
        pass

    @abstractmethod
    def leerGeneros(self, conexion: psycopg.Connection):
        pass

    @abstractmethod
    def eliminar(self, id: int, conexion: psycopg.Connection):
        pass

    @abstractmethod
    def actualizar(self, id: int, pelicula: peliculamodel2, conexion: psycopg.Connection):
        pass

    @abstractmethod
    def agregarGenero(self, genero: generoagregar, conexion: psycopg.Connection):
        pass

    @abstractmethod
    def genero(self, datos: relaciongeneromodel, conexion: psycopg.Connection):
        pass

    @abstractmethod
    def agregarUsuario(self, usuario: usuariomodel, conexion: psycopg.Connection):
        pass

    @abstractmethod
    def agregarResena(self, peliculaid: int, resena: resenamodel, conexion: psycopg.Connection):
        pass

    @abstractmethod
    def leerResenas(self, peliculaid: int, conexion: psycopg.Connection):
        pass

    @abstractmethod
    def leerEstadisticas(self, peliculaid: int, conexion: psycopg.Connection):
        pass
