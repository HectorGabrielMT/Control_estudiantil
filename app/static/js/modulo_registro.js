// SECCIÓN DE AFECCIONES

function obtenerAfecciones() {
    const campo = document.getElementById('afecciones_json');
    return JSON.parse(campo.value || '[]');
}

function guardarAfecciones(listaAfecciones) {
    document.getElementById('afecciones_json').value = JSON.stringify(listaAfecciones);
}

function mostrarTablaAfecciones() {
    const lista = obtenerAfecciones();
    const cuerpoTabla = document.querySelector('#tablaSalud tbody');
    cuerpoTabla.innerHTML = '';

    lista.forEach((afeccion, indice) => {
        const fila = document.createElement('tr');
        fila.innerHTML = `
            <td>${afeccion.tipo}</td>
            <td>${afeccion.nombre_afeccion}</td>
            <td>${afeccion.tratamiento}</td>
            <td>
                <button type="button" class="btn btn-sm btn-outline-danger" onclick="eliminarAfeccion(${indice})">
                    <i class="bi bi-trash"></i>
                </button>
            </td>
        `;
        cuerpoTabla.appendChild(fila);
    });
}

function agregarAfeccion() {
    const tipo = document.getElementById('tipo').value.trim();
    const nombre = document.getElementById('nombre_afeccion').value.trim();
    const tratamiento = document.getElementById('tratamiento').value.trim();

    if (!tipo || !nombre) {
        Swal.fire({
            icon: 'warning',
            title: 'Campos incompletos',
            text: 'Debes completar el tipo y el nombre de la afección.',
            confirmButtonText: 'Entendido'
        });
        return;
    }

    const lista = obtenerAfecciones();
    const duplicado = lista.some(a => a.tipo === tipo && a.nombre_afeccion.toLowerCase() === nombre.toLowerCase());

    if (duplicado) {
        Swal.fire({
            icon: 'info',
            title: 'Afección duplicada',
            text: 'Ya has registrado esa combinación de tipo y nombre.',
            confirmButtonText: 'Ok'
        });
        return;
    }

    lista.push({ tipo, nombre_afeccion: nombre, tratamiento });
    guardarAfecciones(lista);
    mostrarTablaAfecciones();

    // Limpiar campos
    document.getElementById('tipo').value = '';
    document.getElementById('nombre_afeccion').value = '';
    document.getElementById('tratamiento').value = '';
}

function eliminarAfeccion(indice) {
    const lista = obtenerAfecciones();
    Swal.fire({
        title: '¿Eliminar esta afección?',
        text: 'Esta acción no se puede deshacer.',
        icon: 'warning',
        showCancelButton: true,
        confirmButtonText: 'Sí, eliminar',
        cancelButtonText: 'Cancelar',
        reverseButtons: true, // 🔹 Esto pone "Cancelar" como botón por defecto
        focusCancel: true     // 🔹 Esto asegura que el foco inicial esté en "Cancelar"
    }).then((result) => {
        if (result.isConfirmed) {
            lista.splice(indice, 1);
            guardarAfecciones(lista);
            mostrarTablaAfecciones();

            Swal.fire({
                icon: 'success',
                title: 'Eliminado',
                text: 'La afección ha sido eliminada.',
                timer: 1200,
                showConfirmButton: false
            });
        }
    });
}

window.addEventListener('DOMContentLoaded', mostrarTablaAfecciones);




    
// SECCION DE FAMILIARES

function obtenerFamiliares() {
    const campo = document.getElementById('familiares_json');
    return JSON.parse(campo.value || '[]');
}

function guardarFamiliares(listaFamiliares) {
    document.getElementById('familiares_json').value = JSON.stringify(listaFamiliares);
}

function mostrarTablaFamiliares() {
    const lista = obtenerFamiliares();
    const cuerpoTabla = document.querySelector('#tablaFamiliares tbody');
    cuerpoTabla.innerHTML = '';
    lista.forEach((familiar, indice) => {
        const fila = document.createElement('tr');
        fila.innerHTML = `
            <td>${familiar.cedula}</td>
            <td>${familiar.nombre}</td>
            <td>${familiar.apellido}</td>
            <td>${familiar.telefono}</td>
            <td>${familiar.parentesco}</td>
            <td>
                <button type="button" class="btn btn-sm btn-outline-danger" onclick="eliminarFamiliar(${indice})">
                    <i class="bi bi-trash"></i>
                </button>
            </td>
        `;
        cuerpoTabla.appendChild(fila);
    });
}

function agregarFamiliar() {
    const cedula = document.getElementById('fam_cedula').value.trim();
    const nombre = document.getElementById('fam_primer_nombre').value.trim();
    const apellido = document.getElementById('fam_primer_apellido').value.trim();
    const telefono = document.getElementById('fam_telefono').value.trim();
    const parentesco = document.getElementById('fam_parentesco').value.trim();

    if (!cedula || !nombre || !apellido || !parentesco) {
        Swal.fire({
            icon: 'warning',
            title: 'Campos incompletos',
            text: 'Debes completar cédula, nombre, apellido y parentesco.',
            confirmButtonText: 'Entendido'
        });
        return;
    }

    if (telefono && !/^\d+$/.test(telefono)) {
        Swal.fire({
            icon: 'error',
            title: 'Teléfono inválido',
            text: 'El teléfono debe contener solo números.',
            confirmButtonText: 'Corregir'
        });
        return;
    }

    const lista = obtenerFamiliares();
    const duplicado = lista.some(f => f.cedula === cedula);
    if (duplicado) {
        Swal.fire({
            icon: 'info',
            title: 'Familiar duplicado',
            text: 'Ya has registrado un familiar con esa cédula.',
            confirmButtonText: 'Ok'
        });
        return;
    }

    lista.push({ cedula, nombre, apellido, telefono, parentesco });
    guardarFamiliares(lista);
    mostrarTablaFamiliares();

    // Limpiar campos
    document.getElementById('fam_cedula').value = '';
    document.getElementById('fam_primer_nombre').value = '';
    document.getElementById('fam_primer_apellido').value = '';
    document.getElementById('fam_telefono').value = '';
    document.getElementById('fam_parentesco').value = '';
}

function eliminarFamiliar(indice) {
    const lista = obtenerFamiliares();
    Swal.fire({
        title: '¿Eliminar este familiar?',
        text: 'Esta acción no se puede deshacer.',
        icon: 'warning',
        showCancelButton: true,
        confirmButtonText: 'Sí, eliminar',
        cancelButtonText: 'Cancelar',
        reverseButtons: true,
        focusCancel: true
    }).then((result) => {
        if (result.isConfirmed) {
            lista.splice(indice, 1);
            guardarFamiliares(lista);
            mostrarTablaFamiliares();

            Swal.fire({
                icon: 'success',
                title: 'Eliminado',
                text: 'El familiar ha sido eliminado.',
                timer: 1200,
                showConfirmButton: false
            });
        }
    });
}

// 🔹 Inicializar tablas al cargar
window.addEventListener('DOMContentLoaded', () => {
    mostrarTablaFamiliares();
});





// SECCIÓN DE ALUMNO-REPRESENTANTE-INSCRIPCIÓN

// 🔹 Validación de alumno
function validarAlumno() {
    const errores = [];

    const campos = {
        'alu_cedula': 'La cédula del alumno es obligatoria.',
        'alu_primer_nombre': 'El primer nombre del alumno es obligatorio.',
        'alu_segundo_nombre': 'El segundo nombre del alumno es obligatorio.',
        'alu_primer_apellido': 'El primer apellido del alumno es obligatorio.',
        'alu_segundo_apellido': 'El segundo apellido del alumno es obligatorio.',
        'alu_genero': 'Debes seleccionar el género del alumno.',
        'alu_fecha_nacimiento': 'La fecha de nacimiento del alumno es obligatoria.',
        'alu_direccion': 'La dirección del alumno es obligatoria.',
    };

    for (const id in campos) {
        const valor = document.getElementById(id)?.value.trim();
        if (!valor) errores.push(campos[id]);
    }

    const fechaInput = document.getElementById('alu_fecha_nacimiento').value;
    if (fechaInput) {
        const fechaNacimiento = new Date(fechaInput);
        const hoy = new Date();
        const minimo = new Date('1900-01-01');

        if (fechaNacimiento > hoy) {
            errores.push('La fecha de nacimiento del alumno no puede ser futura.');
        } else if (fechaNacimiento < minimo) {
            errores.push('La fecha de nacimiento del alumno es demasiado antigua.');
        }
    }

    return errores;
}

// 🔹 Validación de representante
function validarRepresentante() {
    const errores = [];

    const campos = {
        'rep_cedula': 'La cédula del representante es obligatoria.',
        'rep_primer_nombre': 'El primer nombre del representante es obligatorio.',
        'rep_primer_apellido': 'El primer apellido del representante es obligatorio.',
        'rep_direccion': 'La dirección del representante es obligatoria.'
    };

    for (const id in campos) {
        const valor = document.getElementById(id)?.value.trim();
        if (!valor) errores.push(campos[id]);
    }

    const telefono = document.getElementById('rep_telefono').value.trim();
    if (telefono && !/^\d+$/.test(telefono)) {
        errores.push('El teléfono del representante debe contener solo números.');
    }

    const email = document.getElementById('rep_email').value.trim();
    if (email && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) {
        errores.push('El correo electrónico del representante no tiene un formato válido.');
    }

    return errores;
}

// 🔹 Validación de inscripción
function validarInscripcion() {
    const errores = [];

    const campos = {
        'fecha_inscripcion': 'La fecha de inscripción es obligatoria.',
        'seccion': 'La sección es obligatoria.',
        'anno': 'El año académico es obligatorio.'
    };

    for (const id in campos) {
        const valor = document.getElementById(id)?.value.trim();
        if (!valor) errores.push(campos[id]);
    }

    const fecha = document.getElementById('fecha_inscripcion').value;
    if (fecha) {
        const fechaInscripcion = new Date(fecha);
        const hoy = new Date();
        if (fechaInscripcion > hoy) {
            errores.push('La fecha de inscripción no puede ser posterior a la fecha actual.');
        }
    }

    return errores;
}

// 🔹 Validación al enviar el formulario
document.querySelector('form').addEventListener('submit', function(e) {
    const erroresAlumno = validarAlumno();
    const erroresRepresentante = validarRepresentante();
    const erroresInscripcion = validarInscripcion();

    const todosLosErrores = [...erroresAlumno, ...erroresRepresentante, ...erroresInscripcion];

    if (todosLosErrores.length > 0) {
        e.preventDefault();

        Swal.fire({
            icon: 'error',
            title: 'Errores en el formulario',
            html: `
                <p>Por favor corrige los siguientes campos antes de continuar:</p>
                <ul style="text-align: left;">
                    ${todosLosErrores.map(e => `<li>${e}</li>`).join('')}
                </ul>
            `,
            confirmButtonText: 'Entendido'
        });
    }
});





// CARGAR FOTO EN EL CONTROL

document.addEventListener('DOMContentLoaded', function() {
    const campoFotoAlumno = document.getElementById('alu_foto');
    const vistaPreviaImagen = document.getElementById('img-preview');
    const textoMarcadorImagen = document.getElementById('img-placeholder-text');

    function inicializarVistaPreviaImagen() {
        const tieneImagen = vistaPreviaImagen.src && vistaPreviaImagen.src.includes('http') && !vistaPreviaImagen.src.includes('placeholder-profile');

        if (tieneImagen) {
            if (textoMarcadorImagen) textoMarcadorImagen.style.display = 'none';
        } else {
            vistaPreviaImagen.src = '';
            if (textoMarcadorImagen) textoMarcadorImagen.style.display = 'block';
        }
    }

    inicializarVistaPreviaImagen();

    if (campoFotoAlumno && vistaPreviaImagen) {
        campoFotoAlumno.addEventListener('change', function(evento) {
            const archivo = evento.target.files[0];
            if (archivo) {
                const lector = new FileReader();
                lector.onload = function(e) {
                    vistaPreviaImagen.src = e.target.result;
                    if (textoMarcadorImagen) {
                        textoMarcadorImagen.style.display = 'none';
                    }
                };
                lector.readAsDataURL(archivo);
            } else {
                inicializarVistaPreviaImagen();
            }
        });
    }
});













