from fastapi import FastAPI
#https://fastapi.tiangolo.com/tutorial/cors/
from fastapi.middleware.cors import CORSMiddleware
from routers import peliculas, generos, usuarios, resenas

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(peliculas.router)
app.include_router(generos.router)
app.include_router(usuarios.router)
app.include_router(resenas.router)
