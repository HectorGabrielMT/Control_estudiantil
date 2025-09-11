from django.urls import path
from . import views

urlpatterns = [
    path('', views.inicio, name='inicio'),
    path('registrar/', views.registrar, name='registrar'),
    path('consultar/', views.consultar, name='consultar'),
    path('reporte/', views.reporte, name='reporte'),
    path('editar/<int:alumno_id>/', views.editar_alumno_completo, name='editar_alumno_completo'),
    path('eliminar/<int:alumno_id>/', views.eliminar_alumno, name='eliminar_alumno'),

    path('login/', views.autenticacion, name='login'),
    path('logout/', views.cerrar_sesion, name='logout'),
]

