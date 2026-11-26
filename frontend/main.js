/* https://fastapi.tiangolo.com/tutorial/cors/ */

/*
  const y var:
  - const es para lo que se guarda UNA vez y no se vuelve a cambiar (una dirección, un elemento, un valor).
    Si intentás cambiarlo, JavaScript da error.
  - var es para lo que sí cambia: los contadores de los for (i) y las variables
    a las que se les asigna otro valor más abajo (director, promedio, generos, peliculas).

  document.querySelector(".tabla") busca el PRIMER elemento que tenga class="tabla"
  (el punto quiere decir "clase"; con el # buscaría por id).
*/
const api = "http://127.0.0.1:8000"
var peliculas = []

/*
  Clases que tiene que tener tu HTML (poné class="nombre" en cada elemento).
  Cada nombre tiene que usarse en UN solo elemento, porque querySelector devuelve el primero que encuentra.

  
  tabla            -> el <tbody> donde se escriben las filas de las películas
  mensaje          -> un <p> o <span> para mostrar avisos
  cargar           -> botón "Cargar películas"

  Filtros (los inputs y selects que usa buscarPeliculas):
  filtrotexto      -> input de texto (busca en título o director)
  filtrogenero     -> <select> de géneros (lo llena cargarGeneros)
  filtroaniodesde  -> input número
  filtroaniohasta  -> input número
  filtropuntaje    -> input número (puntaje promedio mínimo)
  filtroorden      -> <select> con 2 opciones: value="titulo" y value="estreno"
  filtrodireccion  -> <select> con 2 opciones: value="asc" y value="desc"
  buscar           -> botón "Buscar"

  Formulario para agregar (tiene que ser el primer <form> de la página):
  titulo, estreno, portada, director, sinopsis  -> inputs
  agregar          -> botón "Agregar"
*/


// Junta los nombres de los géneros de una película en un solo texto: "drama comedia ".
// Es una función aparte para que su for pueda usar su propia "i" sin chocar con la "i"
// del for de renderizarTabla (si un for está adentro de otro, no pueden llamarse igual).
function juntarGeneros(listageneros) {
    var texto = ""
    for (var i = 0; i < listageneros.length; i++) {
        texto = texto + listageneros[i].nombre + " "
    }
    return texto
}


// Dibuja las filas de la tabla. Es la misma idea que renderizarTabla de tu frontend viejo.
function renderizarTabla(listapeliculas) {
    const tabla = document.querySelector(".tabla")
    tabla.innerHTML = ""

    for (var i = 0; i < listapeliculas.length; i++) {

        // director y promedio pueden venir vacíos (null). Si vienen vacíos se muestra "-".
        var director = listapeliculas[i].director
        if (director == null) {
            director = "-"
        }
        var promedio = listapeliculas[i].promedio
        if (promedio == null) {
            promedio = "-"
        }

        // Cada película trae una lista de géneros; juntarGeneros arma el texto con los nombres.
        var generos = juntarGeneros(listapeliculas[i].generos)

        tabla.innerHTML += "<tr>" +
            "<td>" + listapeliculas[i].id + "</td>" +
            "<td>" + listapeliculas[i].titulo + "</td>" +
            "<td>" + listapeliculas[i].estreno + "</td>" +
            "<td>" + director + "</td>" +
            "<td>" + generos + "</td>" +
            "<td>" + listapeliculas[i].cantidadresenas + "</td>" +
            "<td>" + promedio + "</td>" +
            "<td><button class='borrar" + listapeliculas[i].id + "'>Borrar</button></td>" +
            "</tr>"
    }

    for (var i = 0; i < listapeliculas.length; i++) {
        document.querySelector(".borrar" + listapeliculas[i].id).onclick = function () {
            borrar(this.className.replace("borrar", ""))
        }
    }

    document.querySelector(".mensaje").textContent =
        "Se cargaron " + listapeliculas.length + " películas."
}


// Si la api responde con un error (404, 409, 422...), muestra el mensaje que mandó.
// "respuesta.ok" es true si todo salió bien (códigos 200, 201, 204) y false si hubo un error.
// En los errores la api manda un "detail": casi siempre es un texto, pero a veces es una lista
// (cuando falta un dato o es inválido); en ese caso se muestra un aviso general.
function mostrarError(respuesta) {
    respuesta.json().then(function (datos) {
        if (typeof datos.detail == "string") {
            document.querySelector(".mensaje").textContent = datos.detail
        } else {
            document.querySelector(".mensaje").textContent = "Hay datos inválidos en el formulario"
        }
    })
}


// Trae todas las películas (igual que cargarArmas).
// La api devuelve {"total": 14, "items": [...]}, por eso se usa datos.items.
function cargarPeliculas() {
    fetch(api + "/peliculas")
        .then(function (respuesta) { return respuesta.json() })
        .then(function (datos) {
            peliculas = datos.items
            renderizarTabla(peliculas)
        })
        .catch(function () {
            document.querySelector(".mensaje").textContent = "No hay conexion con la api"
        })
}


// Trae los géneros y los pone como opciones en el select de filtro (igual que cargar, pero para un <select>).
function cargarGeneros() {
    fetch(api + "/generos")
        .then(function (respuesta) { return respuesta.json() })
        .then(function (generos) {
            const lista = document.querySelector(".filtrogenero")
            // value="0" es "todos": para la api, 0 quiere decir "no filtrar por género".
            lista.innerHTML = "<option value='0'>Todos</option>"
            for (var i = 0; i < generos.length; i++) {
                lista.innerHTML += "<option value='" + generos[i].id + "'>" + generos[i].nombre + "</option>"
            }
        })
        .catch(function () {
            document.querySelector(".mensaje").textContent = "No hay conexion con la api"
        })
}


// Busca con los filtros (igual que LeerPrecio, pero con más filtros a la vez).
// Number("") da 0, y para la api 0 significa "no filtrar por esto". Por eso si dejás un
// campo vacío, ese filtro simplemente no se usa.
function buscarPeliculas() {
    const texto = document.querySelector(".filtrotexto").value
    const genero = document.querySelector(".filtrogenero").value
    const aniodesde = Number(document.querySelector(".filtroaniodesde").value)
    const aniohasta = Number(document.querySelector(".filtroaniohasta").value)
    const puntaje = Number(document.querySelector(".filtropuntaje").value)
    const orden = document.querySelector(".filtroorden").value
    const direccion = document.querySelector(".filtrodireccion").value

    fetch(api + "/peliculas?buscar=" + texto +
        "&generoid=" + genero +
        "&aniodesde=" + aniodesde +
        "&aniohasta=" + aniohasta +
        "&puntajeminimo=" + puntaje +
        "&orden=" + orden +
        "&direccion=" + direccion)
        .then(function (respuesta) {
            if (respuesta.ok) {
                respuesta.json().then(function (datos) {
                    renderizarTabla(datos.items)
                })
            } else {
                mostrarError(respuesta)
            }
        })
        .catch(function () {
            document.querySelector(".mensaje").textContent = "No hay conexion con la api"
        })
}


// Agrega una película (igual que agregarArma).
function agregarPelicula() {
    const pelicula = {
        titulo: document.querySelector(".titulo").value,
        estreno: Number(document.querySelector(".estreno").value),
        portada: document.querySelector(".portada").value,
        director: document.querySelector(".director").value,
        sinopsis: document.querySelector(".sinopsis").value
    }

    // director y sinopsis son opcionales. Si los dejaste vacíos, se mandan como null (nada)
    // en vez de texto vacío.
    if (pelicula.director == "") {
        pelicula.director = null
    }
    if (pelicula.sinopsis == "") {
        pelicula.sinopsis = null
    }

    fetch(api + "/agregar_pelicula", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(pelicula)
    }).then(function (respuesta) {
        if (respuesta.ok) {
            document.querySelector("form").reset()
            cargarPeliculas()
        } else {
            mostrarError(respuesta)
        }
    })
}


// Borra una película (igual que borrar). La ruta es /eliminar_pelicula/ + el id.
function borrar(id) {
    fetch(api + "/eliminar_pelicula/" + id, { method: "DELETE" })
        .then(function (respuesta) {
            if (respuesta.ok) {
                cargarPeliculas()
            } else {
                mostrarError(respuesta)
            }
        })
}


// Cada botón llama a su función cuando se le hace click (igual que antes).
document.querySelector(".cargar").onclick = cargarPeliculas
document.querySelector(".agregar").onclick = agregarPelicula
document.querySelector(".buscar").onclick = buscarPeliculas

// Apenas se abre la página se llenan los géneros del filtro.
cargarGeneros()
