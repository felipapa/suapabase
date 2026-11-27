from typing import Optional
from pydantic import BaseModel, Field



class peliculamodel(BaseModel):
    titulo: str
    estreno: int
    portada: str
    sinopsis: Optional[str] = None
    director: Optional[str] = None

class peliculamodel2(BaseModel):
    titulo: str
    estreno: int
    portada: str
    sinopsis: Optional[str] = None
    director: Optional[str] = None


class generomodel(BaseModel):
    generoid: int
    peliculaid: int

class generoagregar(BaseModel):
     nombre: str

class relaciongeneromodel(BaseModel):
    peliculaid: int
    generoid: int

class usuariomodel(BaseModel):
    username: str

class resenamodel(BaseModel):
    usuarioid: int
    puntaje: int = Field(ge=1, le=5)
    comentario: str
