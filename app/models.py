from django.db import models

class tbl_Persona(models.Model):
    cedula = models.CharField(max_length=255, null=True, blank=True, unique=True)
    primer_nombre = models.CharField(max_length=255)
    segundo_nombre = models.CharField(max_length=255, blank=True)
    primer_apellido = models.CharField(max_length=255)
    segundo_apellido = models.CharField(max_length=255, blank=True) 
    direccion = models.CharField(max_length=255, null=True, blank=True,)
    telefono = models.CharField(max_length=255,null=True, blank=True,)
    genero = models.CharField(max_length=255)
    fecha_nacimiento = models.DateField(null=True, blank=True)
    talla_camisa = models.CharField(max_length=255, null=True, blank=True)
    talla_pantalon = models.CharField(max_length=255, null=True, blank=True)
    talla_calzado = models.CharField(max_length=255, null=True, blank=True)
    email = models.EmailField(max_length=255, null=True, blank=True)
    estatura = models.CharField(max_length=255, null=True, blank=True) 
    peso = models.CharField(max_length=255, null=True, blank=True) 
    foto = models.ImageField(upload_to='fotos/', null=True, blank=True) # Campo para la foto

class tbl_Salud(models.Model):
    id_parentesco = models.ForeignKey(tbl_Persona, on_delete=models.SET_NULL, null=True, blank=True, related_name='salud_parentesco')
    id_alumno = models.ForeignKey(tbl_Persona, on_delete=models.CASCADE, related_name='salud_alumno')
    tipo = models.CharField(max_length=255)
    nombre_afeccion = models.CharField(max_length=255, null=True, blank=True)
    tratamiento = models.CharField(max_length=255)

class tbl_Inscripcion(models.Model):
    id_representante = models.ForeignKey(tbl_Persona, on_delete=models.CASCADE, related_name='inscripcion_representante')
    id_alumno = models.ForeignKey(tbl_Persona, on_delete=models.CASCADE, related_name='inscripcion_alumno')
    fecha_inscripcion = models.DateField()
    seccion = models.CharField(max_length=255)
    anno = models.CharField(max_length=255)

class tbl_Parentesco(models.Model):
    id_familiar = models.ForeignKey(tbl_Persona, on_delete=models.CASCADE, related_name='parentesco_familiar')
    id_alumno = models.ForeignKey(tbl_Persona, on_delete=models.CASCADE, related_name='parentesco_alumno')
    parentesco = models.CharField(max_length=255)