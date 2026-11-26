from fastapi import FastAPI
# https://fastapi.tiangolo.com/tutorial/cors/
from fastapi.middleware.cors import CORSMiddleware

# La app vive acá para que todos los archivos de rutas (router...py) puedan usar
# el mismo "app" con @app.get, @app.post, etc.
app = FastAPI()

# CORS: por defecto el navegador NO deja que una página (el frontend) llame a la API
# si están en direcciones distintas (por ejemplo la página abierta desde un archivo
# y la API en http://127.0.0.1:8000). Con esto la API le dice al navegador que sí puede.
# "*" significa "desde cualquier dirección".
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)
