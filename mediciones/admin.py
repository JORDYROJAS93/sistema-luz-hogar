from django.contrib import admin
from .models import Medicion, ReciboGeneral

# --- 1. Configuración del Recibo General ---
@admin.register(ReciboGeneral)
class ReciboGeneralAdmin(admin.ModelAdmin):
    list_display = ('mes', 'anio', 'monto_total', 'cargos_fijos', 'ver_precio_kwh', 'ver_cuota_fija')
    
    def ver_precio_kwh(self, obj):
        return f"S/. {round(obj.precio_kwh_real(), 4)}"
    
    def ver_cuota_fija(self, obj):
        return f"S/. {round(obj.cuota_fija_individual(), 2)}"
    
    ver_precio_kwh.short_description = "Precio Real kWh"
    ver_cuota_fija.short_description = "Cuota x Piso"

# --- 2. Configuración de Mediciones ---
# Usamos el decorador @admin.register, por lo que NO necesitamos la línea final de register
@admin.register(Medicion)
class MedicionAdmin(admin.ModelAdmin):
    # Columnas que se ven en la lista
    list_display = ('piso', 'fecha_registro', 'consumo_kwh', 'total_a_pagar', 'pagado')
    
    # ¡ESTA LÍNEA ES CLAVE! Hace que el check se pueda marcar directo en la lista
    list_editable = ('pagado',) 
    
    # Filtros laterales
    list_filter = ('piso', 'pagado', 'fecha_registro')