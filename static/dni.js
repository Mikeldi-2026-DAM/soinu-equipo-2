const LETRAS = "TRWAGMYFPDXBNJZSQVHLCKE"

function letraDNI(numero) {
  return LETRAS[numero % 23]
}

function validarDNI(dni) {
  const limpio = dni.trim().toUpperCase()
  if (!/^\d{8}[A-Z]$/.test(limpio)) return false
  const numero = Number(limpio.slice(0, 8))
  return limpio[8] === letraDNI(numero)
}

function validarNIE(nie) {
  const limpio = nie.trim().toUpperCase()
  if (!/^[XYZ]\d{7}[A-Z]$/.test(limpio)) return false
  const inicial = "XYZ".indexOf(limpio[0])
  const numero = Number(inicial + limpio.slice(1, 8))
  return limpio[8] === letraDNI(numero)
}

function validarDocumento(documento) {
  const limpio = documento.trim().toUpperCase()
  if ("XYZ".includes(limpio[0])) {
    return validarNIE(limpio)
  }
  return validarDNI(limpio)
}

function generarDNI() {
  const numero = Math.floor(Math.random() * 100000000)
  return String(numero).padStart(8, "0") + letraDNI(numero)
}

function generarNIE() {
  const inicial = Math.floor(Math.random() * 3)
  const cifras = String(Math.floor(Math.random() * 10000000)).padStart(7, "0")
  return "XYZ"[inicial] + cifras + letraDNI(Number(inicial + cifras))
}

function prepararCampo(campo) {
  const aviso = document.createElement("small")
  aviso.style.display = "block"
  aviso.style.marginTop = "4px"
  campo.insertAdjacentElement("afterend", aviso)

  function comprobar() {
    const valor = campo.value.trim()
    if (valor === "") {
      campo.setCustomValidity("")
      aviso.textContent = ""
      return
    }
    if (validarDocumento(valor)) {
      campo.setCustomValidity("")
      aviso.textContent = "✔ Documento válido"
      aviso.style.color = "#0b6e62"
    } else {
      campo.setCustomValidity("El DNI o NIE no es válido: revisa las cifras y la letra")
      aviso.textContent = "✘ DNI o NIE no válido"
      aviso.style.color = "#b42318"
    }
  }

  campo.addEventListener("input", comprobar)
  campo.addEventListener("blur", () => {
    campo.value = campo.value.trim().toUpperCase()
    comprobar()
  })
  comprobar()
}

document.addEventListener("DOMContentLoaded", () => {
  for (const campo of document.querySelectorAll("input[data-dni]")) {
    prepararCampo(campo)
  }
})