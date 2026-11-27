const api = "http://127.0.0.1:8000"

/*
  ORDEN DEL ARCHIVO (como en Python: primero se define, después se usa):
    1. cosas que usan todas las demás (aviso, avisar, enviar)
    2. las funciones que llaman los botones de cada fila de la tabla (verResenas y borrar)
    3. la tabla de películas (mostrarPeliculas, pedirPeliculas)
    4. las búsquedas
    5. las listas desplegables
    6. agregar y actualizar películas
    7. géneros y usuarios nuevos
    8. asignar género
    9. agregar reseña
   10. lo que se ejecuta al abrir la página (siempre al final)
  Cada botón se conecta a su función justo debajo de ella.
*/

/*
  Clases que tiene que tener tu HTML (cada nombre en UN solo elemento).
  Están todas en el index.html que armé; si lo rehacés, usá estas.

  Avisos:           mensaje, cantidad
  Tabla:            tabla (el <tbody>)
  Buscar:           cargar, buscartitulo + filtrotitulo, buscardirector + filtrodirector,
                    buscargenero + filtrogenero, buscaranios + filtroaniodesde + filtroaniohasta,
                    buscarpuntaje + filtropuntaje
  Reseñas de una película: resenastitulo, estadisticas, listaresenas
  Agregar / actualizar película (el primer <form>): idpelicula, titulo, estreno, portada,
                    director, sinopsis, agregar, actualizar
  Asignar género:   relacionpelicula, relaciongenero, relacionar
  Nueva reseña:     resenapelicula, resenausuario, resenapuntaje, resenacomentario, agregarresena
  Nuevo género:     nuevogenero, agregargenero
  Nuevo usuario:    nuevousuario, agregarusuario
*/


// ---------- 1. cosas que usan varias funciones ----------

// mostrar aviso
function aviso(texto) {
    document.querySelector(".mensaje").textContent = texto
}

// mostrar aviso según la respuesta de la api
// (404 = no existe, 409 = ya existe)
function avisar(respuesta, textoexito) {
    if (respuesta.ok) {
        aviso(textoexito)
    } else if (respuesta.status == 404) {
        aviso("No existe lo que indicaste (revisá el id)")
    } else if (respuesta.status == 409) {
        aviso("Eso ya estaba cargado")
    } else {
        aviso("Los datos no son válidos")
    }
}

// enviar datos a la api ("metodo" es "POST" o "PUT")
function enviar(direccion, metodo, datos) {
    return fetch(api + direccion, {
        method: metodo,
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(datos)
    })
}


// ---------- 2. botones de cada fila de la tabla ----------
// Los botones "Reseñas" y "Borrar" de cada fila llaman a estas dos funciones.
// Por eso están definidas ANTES de la tabla, que es la que arma esos botones.

// leer reseñas y estadísticas de una película
function verResenas(id) {
    document.querySelector(".resenastitulo").textContent = "Reseñas de la película " + id

    // leer estadísticas
    fetch(api + "/peliculas/" + id + "/estadisticas")
        .then(function (respuesta) { return respuesta.json() })
        .then(function (datos) {
            // sin reseñas
            var promedio = datos.promedio
            if (promedio == null) {
                promedio = "todavía no tiene"
            }
            document.querySelector(".estadisticas").textContent =
                "Cantidad de reseñas: " + datos.cantidad + "  Promedio: " + promedio
        })

    // leer reseñas
    fetch(api + "/peliculas/" + id + "/resenas")
        .then(function (respuesta) { return respuesta.json() })
        .then(function (resenas) {
            var texto = ""
            for (var i = 0; i < resenas.length; i++) {
                texto = texto + "<li>" + resenas[i].username + ": " + resenas[i].puntaje + "/5 - " + resenas[i].comentario + "</li>"
            }
            document.querySelector(".listaresenas").innerHTML = texto
        })
}

// borrar película
function borrar(id) {
    fetch(api + "/eliminar_pelicula/" + id, { method: "DELETE" })
        .then(function (respuesta) {
            avisar(respuesta, "Película borrada")
            // cargarPeliculas se define más abajo. No hay problema: esta línea recién se ejecuta
            // cuando apretás el botón "Borrar", y para ese momento todo el archivo ya se leyó.
            cargarPeliculas()
        })
}


// ---------- 3. tabla de películas ----------

// mostrar películas en la tabla
function mostrarPeliculas(lista) {
    document.querySelector(".tabla").innerHTML = ""

    for (var i = 0; i < lista.length; i++) {
        var pelicula = lista[i]

        // director vacío
        var director = pelicula.director
        if (director == null) {
            director = "-"
        }

        // botones de la fila (cada uno lleva escrito el id de su película)
        document.querySelector(".tabla").innerHTML += "<tr>" +
            "<td>" + pelicula.id + "</td>" +
            "<td>" + pelicula.titulo + "</td>" +
            "<td>" + pelicula.estreno + "</td>" +
            "<td>" + director + "</td>" +
            "<td><button onclick='verResenas(" + pelicula.id + ")'>Reseñas</button></td>" +
            "<td><button onclick='borrar(" + pelicula.id + ")'>Borrar</button></td>" +
            "</tr>"
    }

    document.querySelector(".cantidad").textContent = "Se encontraron " + lista.length + " películas."
}

// leer películas (de la dirección que le pasen) y mostrarlas
function pedirPeliculas(direccion) {
    fetch(direccion)
        .then(function (respuesta) { return respuesta.json() })
        .then(function (datos) { mostrarPeliculas(datos) })
        .catch(function () { aviso("No hay conexion con la api") })
}


// ---------- 4. búsquedas de películas ----------

// leer todas las películas
function cargarPeliculas() {
    pedirPeliculas(api + "/peliculas")
}
document.querySelector(".cargar").onclick = cargarPeliculas

// leer películas por título
function buscarTitulo() {
    const titulo = document.querySelector(".filtrotitulo").value
    pedirPeliculas(api + "/leer_peliculas_titulo?titulo=" + titulo)
}
document.querySelector(".buscartitulo").onclick = buscarTitulo

// leer películas por director
function buscarDirector() {
    const director = document.querySelector(".filtrodirector").value
    pedirPeliculas(api + "/leer_peliculas_director?director=" + director)
}
document.querySelector(".buscardirector").onclick = buscarDirector

// leer películas por género
function buscarGenero() {
    const genero = document.querySelector(".filtrogenero").value
    pedirPeliculas(api + "/leer_peliculas_genero/" + genero)
}
document.querySelector(".buscargenero").onclick = buscarGenero

// leer películas por años
function buscarAnios() {
    const desde = Number(document.querySelector(".filtroaniodesde").value)
    const hasta = Number(document.querySelector(".filtroaniohasta").value)

    // controlar años
    if (desde > hasta) {
        aviso("El año desde no puede ser mayor que el año hasta")
        return
    }
    pedirPeliculas(api + "/leer_peliculas_anios?aniodesde=" + desde + "&aniohasta=" + hasta)
}
document.querySelector(".buscaranios").onclick = buscarAnios

// leer películas por puntaje
function buscarPuntaje() {
    const puntaje = Number(document.querySelector(".filtropuntaje").value)
    pedirPeliculas(api + "/leer_peliculas_puntaje?puntajeminimo=" + puntaje)
}
document.querySelector(".buscarpuntaje").onclick = buscarPuntaje


// ---------- 5. listas desplegables (géneros y usuarios) ----------

// leer géneros
function cargarGeneros() {
    fetch(api + "/generos")
        .then(function (respuesta) { return respuesta.json() })
        .then(function (generos) {
            var opciones = ""
            for (var i = 0; i < generos.length; i++) {
                opciones = opciones + "<option value='" + generos[i].id + "'>" + generos[i].nombre + "</option>"
            }
            document.querySelector(".filtrogenero").innerHTML = opciones
            document.querySelector(".relaciongenero").innerHTML = opciones
        })
}

// leer usuarios
function cargarUsuarios() {
    fetch(api + "/usuarios")
        .then(function (respuesta) { return respuesta.json() })
        .then(function (usuarios) {
            var opciones = ""
            for (var i = 0; i < usuarios.length; i++) {
                opciones = opciones + "<option value='" + usuarios[i].id + "'>" + usuarios[i].username + "</option>"
            }
            document.querySelector(".resenausuario").innerHTML = opciones
        })
}


// ---------- 6. películas: agregar y actualizar ----------

// leer formulario de la película
function leerFormulario() {
    return {
        titulo: document.querySelector(".titulo").value,
        estreno: Number(document.querySelector(".estreno").value),
        portada: document.querySelector(".portada").value,
        director: document.querySelector(".director").value,
        sinopsis: document.querySelector(".sinopsis").value
    }
}

// agregar película
function agregarPelicula() {
    enviar("/agregar_pelicula", "POST", leerFormulario())
        .then(function (respuesta) {
            avisar(respuesta, "Película agregada")
            document.querySelector("form").reset()
            cargarPeliculas()
        })
}
document.querySelector(".agregar").onclick = agregarPelicula

// actualizar película (la del id que escribiste en el formulario)
function actualizarPelicula() {
    const id = document.querySelector(".idpelicula").value
    enviar("/actualizar_pelicula/" + id, "PUT", leerFormulario())
        .then(function (respuesta) {
            avisar(respuesta, "Película actualizada")
            cargarPeliculas()
        })
}
document.querySelector(".actualizar").onclick = actualizarPelicula


// ---------- 7. géneros y usuarios nuevos ----------

// agregar género
function agregarGenero() {
    const nombre = document.querySelector(".nuevogenero").value
    enviar("/agregar_genero", "POST", { nombre: nombre })
        .then(function (respuesta) {
            avisar(respuesta, "Género agregado")
            document.querySelector(".nuevogenero").value = ""
            cargarGeneros()
        })
}
document.querySelector(".agregargenero").onclick = agregarGenero

// agregar usuario
function agregarUsuario() {
    const username = document.querySelector(".nuevousuario").value
    enviar("/agregar_usuario", "POST", { username: username })
        .then(function (respuesta) {
            avisar(respuesta, "Usuario agregado")
            document.querySelector(".nuevousuario").value = ""
            cargarUsuarios()
        })
}
document.querySelector(".agregarusuario").onclick = agregarUsuario


// ---------- 8. relacionar una película con un género ----------

// asignar género a película
function asignarGenero() {
    const datos = {
        peliculaid: Number(document.querySelector(".relacionpelicula").value),
        generoid: Number(document.querySelector(".relaciongenero").value)
    }
    enviar("/relacionar_pelicula_genero", "POST", datos)
        .then(function (respuesta) { avisar(respuesta, "Género asignado a la película") })
}
document.querySelector(".relacionar").onclick = asignarGenero


// ---------- 9. agregar reseña ----------

// agregar reseña (la película va en la dirección y el resto de los datos en el cuerpo)
function agregarResena() {
    const peliculaid = document.querySelector(".resenapelicula").value
    const resena = {
        usuarioid: Number(document.querySelector(".resenausuario").value),
        puntaje: Number(document.querySelector(".resenapuntaje").value),
        comentario: document.querySelector(".resenacomentario").value
    }
    enviar("/peliculas/" + peliculaid + "/resenas", "POST", resena)
        .then(function (respuesta) {
            avisar(respuesta, "Reseña agregada")
            if (respuesta.ok) {
                verResenas(peliculaid)
            }
        })
}
document.querySelector(".agregarresena").onclick = agregarResena


// ---------- 10. al abrir la página (siempre al final, cuando todo ya está definido) ----------

// leer géneros y leer usuarios (para llenar las listas desplegables)
cargarGeneros()
cargarUsuarios()
