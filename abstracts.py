from abc import ABC, abstractmethod
import sqlite3
from peliculamodel import peliculamodel, peliculamodel2
class Manager(ABC):

    @abstractmethod
    def agregarPelicula(self, pelicula: peliculamodel, conexion: sqlite3.Connection):
        pass

    @abstractmethod
    def leerPeliculas(self, conexion: sqlite3.Connection):
        pass
    
    @abstractmethod
    def eliminar(self, id, conexion: sqlite3.Connection):
        pass

    @abstractmethod
    def actualizar(self, arma: peliculamodel2, conexion: sqlite3.Connection):
        pass

   