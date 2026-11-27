from abc import ABC, abstractmethod
import psycopg
from peliculamodel import peliculamodel, peliculamodel2, generoagregar
from peliculamodel import relaciongeneromodel, usuariomodel, resenamodel

class Manager(ABC):

    @abstractmethod
    def agregarPelicula(self, pelicula: peliculamodel, conexion: psycopg.Connection):
        pass

    @abstractmethod
    def leerPeliculas(self, conexion: psycopg.Connection):
        pass

    @abstractmethod
    def leerPeliculasTitulo(self, titulo: str, conexion: psycopg.Connection):
        pass

    @abstractmethod
    def leerPeliculasDirector(self, director: str, conexion: psycopg.Connection):
        pass

    @abstractmethod
    def leerPeliculasGenero(self, generoid: int, conexion: psycopg.Connection):
        pass

    @abstractmethod
    def leerPeliculasAnios(self, aniodesde: int, aniohasta: int, conexion: psycopg.Connection):
        pass

    @abstractmethod
    def leerPeliculasPuntaje(self, puntajeminimo: float, conexion: psycopg.Connection):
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
    def leerUsuarios(self, conexion: psycopg.Connection):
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

    @abstractmethod
    def leerGenerosDePelicula(self, peliculaid: int, conexion: psycopg.Connection):
        pass
