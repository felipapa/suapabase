from pydantic import BaseModel


class peliculamodel(BaseModel):
    titulo: str
    estreno: int
    portada: str
    sinopsis: str
    director: str

class peliculamodel2(BaseModel):
    titulo: str
    estreno: int
    portada: str
    sinopsis: str
    director: str
    id: int


class generomodel(BaseModel):
    generoid: int
    peliculaid: int

class generoagregar(BaseModel):
     nombre: str

class relaciongeneromodel(BaseModel):
    peliculaid: int
    generoid: int
