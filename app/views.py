from datetime import date, timedelta
import json, os

from django.conf import settings
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.db import transaction
from django.db.models import Q
from django.shortcuts import (
    render, redirect, get_object_or_404
)
from django.utils import timezone
from django.utils.dateparse import parse_date

from .models import tbl_Persona, tbl_Inscripcion, tbl_Salud, tbl_Parentesco

from django.contrib.auth.decorators import login_required

from django.contrib.auth import authenticate, login, logout

def autenticacion(request):
    if request.method == 'POST':
        username = request.POST['usuario']
        password = request.POST['clave']
        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect('inicio') 
        else:
            messages.error(request, 'Credenciales inválidas. Intenta de nuevo.')

    return render(request, 'login.html')


def cerrar_sesion(request):
    logout(request)
    return redirect('login') 



@login_required
def inicio(request):
    return render(request, 'inicio.html')

@login_required
def registrar(request):
    if request.method == 'POST':
        form_data = {k: v for k, v in request.POST.items()}
        archivos = request.FILES
        errores = []

        # =========================
        # 🔹 VALIDACIÓN INSCRIPCIÓN
        # =========================
        fecha_inscripcion_str = form_data.get('fecha_inscripcion')
        seccion = form_data.get('seccion')
        anno_academico = form_data.get('anno')

        fecha_inscripcion_dt = None
        if not fecha_inscripcion_str:
            errores.append("La fecha de inscripción es obligatoria.")
        else:
            fecha_inscripcion_dt = parse_date(fecha_inscripcion_str)
            if fecha_inscripcion_dt and fecha_inscripcion_dt > timezone.now().date():
                errores.append("La fecha de inscripción no puede ser posterior a la fecha actual.")

        if not seccion:
            errores.append("La sección es obligatoria.")
        if not anno_academico:
            errores.append("El año académico es obligatorio.")

        # =========================
        # 🔹 VALIDACIÓN REPRESENTANTE
        # =========================
        rep_cedula = form_data.get('rep_cedula')
        rep_nombre = form_data.get('rep_primer_nombre')
        rep_apellido = form_data.get('rep_primer_apellido')
        rep_direccion = form_data.get('rep_direccion')
        rep_telefono = form_data.get('rep_telefono')
        rep_email = form_data.get('rep_email')

        if not rep_cedula:
            errores.append("La cédula del representante es obligatoria.")
        if not rep_nombre:
            errores.append("El primer nombre del representante es obligatorio.")
        if not rep_apellido:
            errores.append("El primer apellido del representante es obligatorio.")
        if not rep_direccion:
            errores.append("La dirección del representante es obligatoria.")

        if rep_telefono and not rep_telefono.isdigit():
            errores.append("El teléfono del representante debe contener solo números.")

        if rep_email:
            try:
                validate_email(rep_email)
            except ValidationError:
                errores.append("El correo electrónico del representante no tiene un formato válido.")

        # =========================
        # 🔹 VALIDACIÓN ALUMNO
        # =========================
        alu_cedula = form_data.get('alu_cedula')
        if not alu_cedula:
            errores.append("La cédula del alumno es obligatoria.")
        elif tbl_Persona.objects.filter(cedula=alu_cedula).exists():
            errores.append("La cédula del alumno ya está registrada.")

        if alu_cedula and alu_cedula == rep_cedula:
            errores.append("La cédula del alumno no puede coincidir con la del representante.")

        campos_obligatorios_alumno = {
            'alu_primer_nombre': "El primer nombre del alumno es obligatorio.",
            'alu_segundo_nombre': "El segundo nombre del alumno es obligatorio.",
            'alu_primer_apellido': "El primer apellido del alumno es obligatorio.",
            'alu_segundo_apellido': "El segundo apellido del alumno es obligatorio.",
            'alu_genero': "Debes seleccionar el género del alumno.",
            'alu_fecha_nacimiento': "La fecha de nacimiento del alumno es obligatoria.",
            'alu_direccion': "La dirección del alumno es obligatoria.",
        }

        for campo, mensaje in campos_obligatorios_alumno.items():
            if not form_data.get(campo):
                errores.append(mensaje)

        fecha_nacimiento_dt = parse_date(form_data.get('alu_fecha_nacimiento'))
        if fecha_nacimiento_dt:
            if fecha_nacimiento_dt > timezone.now().date():
                errores.append("La fecha de nacimiento del alumno no puede ser futura.")
            elif fecha_nacimiento_dt < parse_date('1900-01-01'):
                errores.append("La fecha de nacimiento del alumno es demasiado antigua.")

        # =========================
        # 🔹 VALIDACIÓN FAMILIARES
        # =========================
        familiares_json_str = form_data.get('familiares_json')
        if familiares_json_str:
            try:
                familiares_lista = json.loads(familiares_json_str)
                for familiar in familiares_lista:
                    if familiar.get('cedula') == alu_cedula:
                        errores.append("La cédula del alumno no puede coincidir con la de un familiar.")
            except json.JSONDecodeError:
                errores.append("Error al procesar los datos de familiares.")

        # =========================
        # 🔹 SI HAY ERRORES, DEVOLVER FORMULARIO
        # =========================
        if errores:
            return render(request, 'registro.html', {
                'errores': errores,
                'datos': form_data,
                'afecciones_json': form_data.get('afecciones_json', '[]'),
                'familiares_json': form_data.get('familiares_json', '[]')
            })

        # =========================
        # 🔹 REGISTRO EN BASE DE DATOS
        # =========================
        with transaction.atomic():
            representante, _ = tbl_Persona.objects.get_or_create(
                cedula=rep_cedula,
                defaults={
                    'primer_nombre': rep_nombre,
                    'segundo_nombre': '',
                    'primer_apellido': rep_apellido,
                    'segundo_apellido': '',
                    'direccion': rep_direccion,
                    'telefono': rep_telefono,
                    'genero': '',
                    'fecha_nacimiento': None,
                    'talla_camisa': '',
                    'talla_pantalon': '',
                    'talla_calzado': '',
                    'email': rep_email,
                    'estatura': '',
                    'peso': '',
                    'foto': None
                }
            )

            alumno = tbl_Persona.objects.create(
                cedula=alu_cedula,
                primer_nombre=form_data.get('alu_primer_nombre'),
                segundo_nombre=form_data.get('alu_segundo_nombre'),
                primer_apellido=form_data.get('alu_primer_apellido'),
                segundo_apellido=form_data.get('alu_segundo_apellido'),
                direccion=form_data.get('alu_direccion'),
                telefono=form_data.get('alu_telefono'),
                genero=form_data.get('alu_genero'),
                fecha_nacimiento=fecha_nacimiento_dt,
                talla_camisa=form_data.get('alu_talla_camisa') or '',
                talla_pantalon=form_data.get('alu_talla_pantalon') or '',
                talla_calzado=form_data.get('alu_talla_calzado') or '',
                email=form_data.get('alu_email'),
                estatura=form_data.get('alu_estatura') or '',
                peso=form_data.get('alu_peso') or '',
                foto=archivos.get('alu_foto')
            )

            tbl_Inscripcion.objects.create(
                id_representante=representante,
                id_alumno=alumno,
                fecha_inscripcion=fecha_inscripcion_dt,
                seccion=seccion,
                anno=anno_academico
            )

            afecciones_json_str = form_data.get('afecciones_json')
            if afecciones_json_str:
                try:
                    afecciones_lista = json.loads(afecciones_json_str)
                    for afeccion in afecciones_lista:
                        if afeccion.get('tipo') and afeccion.get('nombre_afeccion'):
                            tbl_Salud.objects.create(
                                id_alumno=alumno,
                                tipo=afeccion['tipo'],
                                nombre_afeccion=afeccion['nombre_afeccion'],
                                tratamiento=afeccion.get('tratamiento', '')
                            )
                except json.JSONDecodeError:
                    pass

            if familiares_json_str:
                try:
                    familiares_lista = json.loads(familiares_json_str)
                    for familiar in familiares_lista:
                        if not familiar.get('cedula') or not familiar.get('nombre') or not familiar.get('apellido') or not familiar.get('parentesco'):
                            continue
                        if tbl_Persona.objects.filter(cedula=familiar['cedula']).exists():
                            continue
                        nuevo_familiar = tbl_Persona.objects.create(
                            cedula=familiar['cedula'],
                            primer_nombre=familiar['nombre'],
                            segundo_nombre='',
                            primer_apellido=familiar['apellido'],
                            segundo_apellido='',
                            direccion='',
                            telefono=familiar.get('telefono', ''),
                            genero='',
                            fecha_nacimiento=None,
                            talla_camisa='',
                            talla_pantalon='',
                            talla_calzado='',
                            email='',
                            estatura='',
                            peso='',
                            foto=None
                        )
                        tbl_Parentesco.objects.create(
                            id_familiar=nuevo_familiar,
                            id_alumno=alumno,
                            parentesco=familiar['parentesco']
                        )
                except json.JSONDecodeError:
                    pass

        messages.success(request, "REGISTRO EXITOSO")
        return redirect('registrar')  # Nombre de la URL de tu vista registrar

    return render(request, 'registro.html')

@login_required
def consultar(request):

    # 📥 Obtener parámetros de búsqueda desde la URL
    filtro_cedula_alumno = request.GET.get('cedula_alumno', '').strip()
    filtro_nombre_alumno = request.GET.get('nombre_alumno', '').strip()
    filtro_cedula_representante = request.GET.get('cedula_representante', '').strip()

    # Inicializar variables
    condiciones_busqueda = Q()
    lista_resultados = []

    # ✅ Verificar si se ingresó al menos un filtro
    if any([filtro_cedula_alumno, filtro_nombre_alumno, filtro_cedula_representante]):

        # 🔍 Filtrar por cédula del alumno
        if filtro_cedula_alumno:
            condiciones_busqueda &= Q(id_alumno__cedula__icontains=filtro_cedula_alumno)

        # 🔍 Filtrar por nombre o apellido del alumno (puede contener varias palabras)
        if filtro_nombre_alumno:
            for palabra in filtro_nombre_alumno.split():
                condiciones_busqueda &= (
                    Q(id_alumno__primer_nombre__icontains=palabra) |
                    Q(id_alumno__segundo_nombre__icontains=palabra) |
                    Q(id_alumno__primer_apellido__icontains=palabra) |
                    Q(id_alumno__segundo_apellido__icontains=palabra)
                )

        # 🔍 Filtrar por cédula del representante
        if filtro_cedula_representante:
            condiciones_busqueda &= Q(id_representante__cedula__icontains=filtro_cedula_representante)

        # 🔎 Ejecutar consulta
        lista_resultados = (
            tbl_Inscripcion.objects
            .filter(condiciones_busqueda)
            .select_related('id_alumno', 'id_representante')
        )

    # 📤 Renderizar resultados
    return render(request, 'consulta.html', {
        'resultados': lista_resultados,
        'cedula_alumno': filtro_cedula_alumno,
        'nombre_alumno': filtro_nombre_alumno,
        'cedula_representante': filtro_cedula_representante
    })

@login_required
def editar_alumno_completo(request, alumno_id):
    alumno_obj = get_object_or_404(tbl_Persona, id=alumno_id)
    inscripcion_obj = tbl_Inscripcion.objects.filter(id_alumno=alumno_obj).first()
    representante_obj = inscripcion_obj.id_representante if inscripcion_obj else None

    if request.method == 'POST':
        form_data = {k: v for k, v in request.POST.items()}
        archivos = request.FILES
        lista_errores = []

        # =========================
        # 🔹 VALIDACIÓN CAMPOS OBLIGATORIOS
        # =========================
        campos_obligatorios = {
            'alu_primer_nombre': "El primer nombre del alumno es obligatorio.",
            'alu_primer_apellido': "El primer apellido del alumno es obligatorio.",
            'alu_direccion': "La dirección del alumno es obligatoria.",
            'alu_genero': "Debes seleccionar el género del alumno.",
            'alu_fecha_nacimiento': "La fecha de nacimiento del alumno es obligatoria.",
            'rep_cedula': "La cédula del representante es obligatoria.",
            'rep_primer_nombre': "El primer nombre del representante es obligatorio.",
            'rep_primer_apellido': "El primer apellido del representante es obligatorio.",
            'rep_direccion': "La dirección del representante es obligatoria.",
            'fecha_inscripcion': "La fecha de inscripción es obligatoria.",
            'seccion': "La sección es obligatoria.",
            'anno': "El año académico es obligatorio."
        }

        for campo, mensaje in campos_obligatorios.items():
            if not form_data.get(campo):
                lista_errores.append(mensaje)

        # =========================
        # 🔹 VALIDACIÓN FECHAS
        # =========================
        fecha_nacimiento_dt = parse_date(form_data.get('alu_fecha_nacimiento'))
        if fecha_nacimiento_dt and fecha_nacimiento_dt > timezone.now().date():
            lista_errores.append("La fecha de nacimiento no puede ser futura.")

        fecha_inscripcion_dt = parse_date(form_data.get('fecha_inscripcion'))
        if fecha_inscripcion_dt and fecha_inscripcion_dt > timezone.now().date():
            lista_errores.append("La fecha de inscripción no puede ser posterior a hoy.")

        # =========================
        # 🔹 SI HAY ERRORES, DEVOLVER FORMULARIO
        # =========================
        if lista_errores:
            form_data['alu_fecha_nacimiento'] = form_data.get('alu_fecha_nacimiento', '')
            form_data['fecha_inscripcion'] = form_data.get('fecha_inscripcion', '')
            return render(request, 'registro.html', {
                'modo_edicion': True,
                'alumno': alumno_obj,
                'datos': form_data,
                'afecciones_json': form_data.get('afecciones_json', '[]'),
                'familiares_json': form_data.get('familiares_json', '[]'),
                'errores': lista_errores
            })

        # =========================
        # 🔹 ACTUALIZAR ALUMNO
        # =========================
        alumno_obj.primer_nombre = form_data.get('alu_primer_nombre')
        alumno_obj.segundo_nombre = form_data.get('alu_segundo_nombre')
        alumno_obj.primer_apellido = form_data.get('alu_primer_apellido')
        alumno_obj.segundo_apellido = form_data.get('alu_segundo_apellido')
        alumno_obj.direccion = form_data.get('alu_direccion')
        alumno_obj.telefono = form_data.get('alu_telefono')
        alumno_obj.genero = form_data.get('alu_genero')
        alumno_obj.fecha_nacimiento = fecha_nacimiento_dt
        alumno_obj.talla_camisa = form_data.get('alu_talla_camisa')
        alumno_obj.talla_pantalon = form_data.get('alu_talla_pantalon')
        alumno_obj.talla_calzado = form_data.get('alu_talla_calzado')
        alumno_obj.email = form_data.get('alu_email')
        alumno_obj.estatura = form_data.get('alu_estatura')
        alumno_obj.peso = form_data.get('alu_peso')

        # 📌 Si se sube nueva foto, eliminar la anterior
        if archivos.get('alu_foto'):
            if alumno_obj.foto and alumno_obj.foto.name:
                ruta_anterior = os.path.join(settings.MEDIA_ROOT, alumno_obj.foto.name)
                if os.path.isfile(ruta_anterior):
                    os.remove(ruta_anterior)
            alumno_obj.foto = archivos.get('alu_foto')

        alumno_obj.save()

        # =========================
        # 🔹 ACTUALIZAR REPRESENTANTE
        # =========================
        if representante_obj:
            representante_obj.cedula = form_data.get('rep_cedula')
            representante_obj.primer_nombre = form_data.get('rep_primer_nombre')
            representante_obj.primer_apellido = form_data.get('rep_primer_apellido')
            representante_obj.direccion = form_data.get('rep_direccion')
            representante_obj.telefono = form_data.get('rep_telefono')
            representante_obj.email = form_data.get('rep_email')
            representante_obj.save()

        # =========================
        # 🔹 ACTUALIZAR INSCRIPCIÓN
        # =========================
        if inscripcion_obj:
            inscripcion_obj.fecha_inscripcion = fecha_inscripcion_dt
            inscripcion_obj.seccion = form_data.get('seccion')
            inscripcion_obj.anno = form_data.get('anno')
            inscripcion_obj.save()

        # =========================
        # 🔹 REEMPLAZAR AFECCIONES
        # =========================
        tbl_Salud.objects.filter(id_alumno=alumno_obj).delete()
        afecciones_json_str = form_data.get('afecciones_json')
        if afecciones_json_str:
            afecciones_lista = json.loads(afecciones_json_str)
            for afeccion in afecciones_lista:
                if afeccion.get('tipo') and afeccion.get('nombre_afeccion'):
                    tbl_Salud.objects.create(
                        id_alumno=alumno_obj,
                        tipo=afeccion['tipo'],
                        nombre_afeccion=afeccion['nombre_afeccion'],
                        tratamiento=afeccion.get('tratamiento', '')
                    )

        # =========================
        # 🔹 REEMPLAZAR FAMILIARES
        # =========================
        tbl_Parentesco.objects.filter(id_alumno=alumno_obj).delete()
        familiares_json_str = form_data.get('familiares_json')
        if familiares_json_str:
            familiares_lista = json.loads(familiares_json_str)
            for familiar in familiares_lista:
                if not familiar.get('cedula') or not familiar.get('nombre') or not familiar.get('apellido') or not familiar.get('parentesco'):
                    continue
                familiar_obj, _ = tbl_Persona.objects.get_or_create(
                    cedula=familiar['cedula'],
                    defaults={
                        'primer_nombre': familiar['nombre'],
                        'primer_apellido': familiar['apellido'],
                        'telefono': familiar.get('telefono', ''),
                        'direccion': '',
                        'genero': '',
                        'fecha_nacimiento': None,
                        'talla_camisa': '',
                        'talla_pantalon': '',
                        'talla_calzado': '',
                        'email': '',
                        'estatura': '',
                        'peso': '',
                        'foto': None
                    }
                )
                tbl_Parentesco.objects.create(
                    id_familiar=familiar_obj,
                    id_alumno=alumno_obj,
                    parentesco=familiar['parentesco']
                )

        return redirect('consultar')

    # =========================
    # 🔹 PRECARGAR DATOS PARA GET
    # =========================
    datos_formulario = {
        'alu_cedula': alumno_obj.cedula,
        'alu_primer_nombre': alumno_obj.primer_nombre,
        'alu_segundo_nombre': alumno_obj.segundo_nombre,
        'alu_primer_apellido': alumno_obj.primer_apellido,
        'alu_segundo_apellido': alumno_obj.segundo_apellido,
        'alu_genero': alumno_obj.genero,
        'alu_fecha_nacimiento': alumno_obj.fecha_nacimiento.strftime('%Y-%m-%d') if alumno_obj.fecha_nacimiento else '',
        'alu_direccion': alumno_obj.direccion,
        'alu_telefono': alumno_obj.telefono,
        'alu_email': alumno_obj.email,
        'alu_estatura': alumno_obj.estatura,
        'alu_peso': alumno_obj.peso,
        'alu_talla_camisa': alumno_obj.talla_camisa,
        'alu_talla_pantalon': alumno_obj.talla_pantalon,
        'alu_talla_calzado': alumno_obj.talla_calzado,
        'alu_foto': alumno_obj.foto if alumno_obj.foto else '',
        'rep_cedula': representante_obj.cedula if representante_obj else '',
        'rep_primer_nombre': representante_obj.primer_nombre if representante_obj else '',
        'rep_primer_apellido': representante_obj.primer_apellido if representante_obj else '',
        'rep_direccion': representante_obj.direccion if representante_obj else '',
        'rep_telefono': representante_obj.telefono if representante_obj else '',
        'rep_email': representante_obj.email if representante_obj else '',
        'fecha_inscripcion': inscripcion_obj.fecha_inscripcion.strftime('%Y-%m-%d') if inscripcion_obj and inscripcion_obj.fecha_inscripcion else '',
        'seccion': inscripcion_obj.seccion if inscripcion_obj else '',
        'anno': inscripcion_obj.anno if inscripcion_obj else '',
    }

    # Serializar afecciones y familiares para el formulario
    afecciones_json = json.dumps([
        {
            'tipo': a.tipo,
            'nombre_afeccion': a.nombre_afeccion,
            'tratamiento': a.tratamiento
        }
        for a in tbl_Salud.objects.filter(id_alumno=alumno_obj)
    ])

    familiares_json = json.dumps([
        {
            'cedula': f.id_familiar.cedula,
            'nombre': f.id_familiar.primer_nombre,
            'apellido': f.id_familiar.primer_apellido,
            'telefono': f.id_familiar.telefono,
            'parentesco': f.parentesco
        }
        for f in tbl_Parentesco.objects.filter(id_alumno=alumno_obj)
    ])

    return render(request, 'registro.html', {
        'modo_edicion': True,
        'alumno': alumno_obj,
        'datos': datos_formulario,
        'afecciones_json': afecciones_json,
        'familiares_json': familiares_json
    })

@login_required
def eliminar_alumno(request, alumno_id):
    alumno = get_object_or_404(tbl_Persona, id=alumno_id)

    # Elimina al alumno y, por cascada, sus inscripciones, afecciones y parentescos
    alumno.delete()

    return redirect('consultar')

@login_required
def reporte(request):
    """
    Genera un reporte de inscripciones filtrando por múltiples criterios:
    año, sección, género, edad, fecha de inscripción, medidas y tallas.
    """

    # 📥 Obtener parámetros de búsqueda desde la URL
    filtro_anno = request.GET.get('anno', '').strip()
    filtro_seccion = request.GET.get('seccion', '').strip()
    filtro_genero = request.GET.get('genero', '').strip()
    filtro_edad = request.GET.get('edad', '').strip()
    filtro_fecha_inscripcion = request.GET.get('fecha_inscripcion', '').strip()
    filtro_estatura = request.GET.get('estatura', '').strip()
    filtro_peso = request.GET.get('peso', '').strip()
    filtro_talla_camisa = request.GET.get('talla_camisa', '').strip()
    filtro_talla_pantalon = request.GET.get('talla_pantalon', '').strip()
    filtro_talla_calzado = request.GET.get('talla_calzado', '').strip()

    # Inicializar condiciones de búsqueda
    condiciones_busqueda = Q()

    # 🔍 Aplicar filtros según los parámetros recibidos
    if filtro_anno:
        condiciones_busqueda &= Q(anno__icontains=filtro_anno)

    if filtro_seccion:
        condiciones_busqueda &= Q(seccion__icontains=filtro_seccion)

    if filtro_fecha_inscripcion:
        condiciones_busqueda &= Q(fecha_inscripcion=filtro_fecha_inscripcion)

    if filtro_genero:
        condiciones_busqueda &= Q(id_alumno__genero__iexact=filtro_genero)

    if filtro_edad:
        try:
            edad_int = int(filtro_edad)
            hoy = date.today()
            fecha_inicio = hoy.replace(year=hoy.year - edad_int - 1) + timedelta(days=1)
            fecha_fin = hoy.replace(year=hoy.year - edad_int)
            condiciones_busqueda &= Q(id_alumno__fecha_nacimiento__range=(fecha_inicio, fecha_fin))
        except ValueError:
            # Ignorar si la edad no es un número válido
            pass

    if filtro_estatura:
        condiciones_busqueda &= Q(id_alumno__estatura__icontains=filtro_estatura)

    if filtro_peso:
        condiciones_busqueda &= Q(id_alumno__peso__icontains=filtro_peso)

    if filtro_talla_camisa:
        condiciones_busqueda &= Q(id_alumno__talla_camisa__icontains=filtro_talla_camisa)

    if filtro_talla_pantalon:
        condiciones_busqueda &= Q(id_alumno__talla_pantalon__icontains=filtro_talla_pantalon)

    if filtro_talla_calzado:
        condiciones_busqueda &= Q(id_alumno__talla_calzado__icontains=filtro_talla_calzado)

    # ✅ Verificar si hay al menos un filtro activo
    hay_filtros = any([
        filtro_anno, filtro_seccion, filtro_genero, filtro_edad, filtro_fecha_inscripcion,
        filtro_estatura, filtro_peso, filtro_talla_camisa, filtro_talla_pantalon, filtro_talla_calzado
    ])

    # 🔎 Ejecutar consulta solo si hay filtros
    resultados = (
        tbl_Inscripcion.objects.filter(condiciones_busqueda).select_related('id_alumno')
        if hay_filtros else []
    )

    # 📤 Renderizar resultados
    return render(request, 'reporte.html', {
        'resultados': resultados,
        'filtros': request.GET
    })
