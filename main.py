from aplicacion import app

# Cada archivo router...py tiene las rutas de un tema (@app.get, @app.post, etc.).
# Al importarlo, Python ejecuta el archivo y esas rutas quedan registradas en la app.
# (Por eso estos imports no se usan en ningún lado: lo que importa es que se ejecuten.)
import routerpeliculas
import routergeneros
import routerusuarios
import routerresenas
