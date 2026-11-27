const api = "http://127.0.0.1:8000"

function aviso(texto) {
    document.querySelector(".mensaje").textContent = texto
}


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

function enviar(direccion, metodo, datos) {
    return fetch(api + direccion, {
        method: metodo,
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(datos)
    })
}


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

    // leer géneros
    fetch(api + "/peliculas/" + id + "/generos")
        .then(function (respuesta) { return respuesta.json() })
        .then(function (generos) {
            document.querySelector(".generos").textContent = "Géneros: " + generos
        })

    // leer reseñas
    fetch(api + "/peliculas/" + id + "/resenas")
        .then(function (respuesta) { return respuesta.json() })
        .then(function (resenas) {
            var texto = ""
            for (var i = 0; i < resenas.length; i++) {
                var resena = resenas[i]
                texto = texto + resena.username + ": " + resena.puntaje + " de 5 " + resena.comentario + "</li>"
            }
            document.querySelector(".listaresenas").innerHTML = texto
        })
}

// borrar película
function borrar(id) {
    fetch(api + "/eliminar_pelicula/" + id, { method: "DELETE" })
        .then(function (respuesta) {
            avisar(respuesta, "Película borrada")
            cargarPeliculas()
        })
}

// mostrar películas en la tabla
function mostrarPeliculas(lista) {
    document.querySelector(".tabla").innerHTML = ""

    for (var i = 0; i < lista.length; i++) {
        var pelicula = lista[i]

        // director vacío
        var director = pelicula.director
        if (director == null) {
            director = " X "
        }

        // botones de la fila (cada uno lleva escrito el id de su película)
        document.querySelector(".tabla").innerHTML += "<tr>" +
            "<td>" + pelicula.id + "</td>" +
            "<td><img src='" + pelicula.portada + "' alt='portada'></td>" +
            "<td>" + pelicula.titulo + "</td>" +
            "<td>" + pelicula.estreno + "</td>" +
            "<td>" + director + "</td>" +
            "<td><button onclick='verResenas(" + pelicula.id + ")'>Reseñas</button></td>" +
            "<td><button onclick='borrar(" + pelicula.id + ")'>Borrar</button></td>" +
            "</tr>"
    }

    document.querySelector(".cantidad").textContent = "Se encontraron " + lista.length + " películas."
}

// leer películas 
function pedirPeliculas(direccion) {
    fetch(direccion)
        .then(function (respuesta) { return respuesta.json() })
        .then(function (datos) { mostrarPeliculas(datos) })
        .catch(function () { aviso("No hay conexion con la api") })
}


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


// leer géneros
function cargarGeneros() {
    fetch(api + "/generos")
        .then(function (respuesta) { return respuesta.json() })
        .then(function (generos) {
            var opciones = ""
            for (var i = 0; i < generos.length; i++) {
                var genero = generos[i]
                opciones = opciones + "<option value='" + genero.id + "'>" + genero.nombre + "</option>"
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
                var usuario = usuarios[i]
                opciones = opciones + "<option value='" + usuario.id + "'>" + usuario.username + "</option>"
            }
            document.querySelector(".resenausuario").innerHTML = opciones
        })
}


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
            avisar(respuesta, "Pelicula agregada")
            document.querySelector("form").reset()
            cargarPeliculas()
        })
}
document.querySelector(".agregar").onclick = agregarPelicula

// actualizar película 
function actualizarPelicula() {
    const id = document.querySelector(".idpelicula").value
    enviar("/actualizar_pelicula/" + id, "PUT", leerFormulario())
        .then(function (respuesta) {
            avisar(respuesta, "Película actualizada")
            cargarPeliculas()
        })
}
document.querySelector(".actualizar").onclick = actualizarPelicula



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



// agregar reseña 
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



cargarGeneros()
cargarUsuarios()
