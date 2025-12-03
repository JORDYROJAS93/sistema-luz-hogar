from django.contrib import admin
from django.urls import path
from mediciones.views import panel_hogar, registrar_lectura, historial_piso
from mediciones.views import panel_hogar, registrar_lectura, historial_piso, generar_recibo_pdf # <--- Importar
from mediciones.views import panel_hogar, registrar_lectura, historial_piso, generar_recibo_pdf, registrar_recibo # <--- Importar

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', panel_hogar, name='home'),
    path('registrar/', registrar_lectura, name='registrar'),
    path('historial/<int:piso_id>/', historial_piso, name='historial'),
    path('recibo/<int:medicion_id>/', generar_recibo_pdf, name='recibo_pdf'),
    path('nuevo-recibo/', registrar_recibo, name='registrar_recibo'),
]