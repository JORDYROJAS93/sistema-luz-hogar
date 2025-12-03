from django.db import models
from django.utils import timezone
from django.core.exceptions import ValidationError

# --- MODELO 1: El Recibo Físico de Enel/Luz del Sur ---
class ReciboGeneral(models.Model):
    anio = models.IntegerField(default=timezone.now().year, verbose_name="Año")
    mes = models.IntegerField(default=timezone.now().month, verbose_name="Mes")
    
    # Datos que copias del papel
    monto_total = models.DecimalField(max_digits=10, decimal_places=2, help_text="Monto Total a Pagar del Recibo")
    consumo_total_kwh = models.DecimalField(max_digits=10, decimal_places=2, help_text="Consumo Total kWh del Recibo")
    cargos_fijos = models.DecimalField(max_digits=10, decimal_places=2, default=0, help_text="Suma de: Cargo Fijo + Alumbrado + Mantenimiento")
    
    imagen_recibo = models.ImageField(upload_to='recibos/', null=True, blank=True)

    class Meta:
        unique_together = ('anio', 'mes') # Evita duplicados del mismo mes
        verbose_name = "Recibo General"
        verbose_name_plural = "Recibos Generales"

    def precio_kwh_real(self):
        """Calcula cuánto cuesta realmente 1 kWh de pura energía"""
        # Restamos los fijos para aislar el costo de la energía
        monto_variable = self.monto_total - self.cargos_fijos
        if self.consumo_total_kwh > 0:
            return monto_variable / self.consumo_total_kwh
        return 0

    def cuota_fija_individual(self):
        """Lo que paga cada piso por alumbrado/mantenimiento (se divide entre 4)"""
        return self.cargos_fijos / 4

    def __str__(self):
        return f"Recibo {self.mes}/{self.anio} - S/. {self.monto_total}"


# --- MODELO 2: Las Lecturas de cada Piso ---
class Medicion(models.Model):
    PISOS = [
        (1, 'Piso 1 / Delsy'),
        (2, 'Piso 2 / Cesar'),
        (3, 'Piso 3 / Jordy'),
        (4, 'Piso 4 / Familia Invitada'),
    ]

    piso = models.IntegerField(choices=PISOS)
    lectura_anterior = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    lectura_actual = models.DecimalField(max_digits=10, decimal_places=2)
    fecha_registro = models.DateTimeField(default=timezone.now)

    def clean(self):
        if self.lectura_anterior and self.lectura_actual < self.lectura_anterior:
            raise ValidationError("La lectura actual no puede ser menor a la anterior.")

    def save(self, *args, **kwargs):
        # Automáticamente busca la lectura anterior si es un registro nuevo
        if not self.id:
            ultima = Medicion.objects.filter(piso=self.piso).order_by('-fecha_registro').first()
            self.lectura_anterior = ultima.lectura_actual if ultima else 0
        self.full_clean()
        super().save(*args, **kwargs)

    def consumo_kwh(self):
        if self.lectura_anterior is None: return 0
        return self.lectura_actual - self.lectura_anterior

    # --- AQUÍ ESTÁ LA NUEVA LÓGICA DE COBRO ---
    def desglose_pago(self):
        """Devuelve un diccionario con el detalle para usar en el PDF"""
        recibo = ReciboGeneral.objects.filter(
            anio=self.fecha_registro.year, 
            mes=self.fecha_registro.month
        ).first()
        
        if not recibo:
            return None # No se puede calcular sin recibo maestro

        consumo = self.consumo_kwh()
        precio_kwh = recibo.precio_kwh_real()
        cuota_fija = recibo.cuota_fija_individual()
        
        costo_energia = float(consumo) * float(precio_kwh)
        
        return {
            'precio_kwh': round(precio_kwh, 4),
            'costo_energia': round(costo_energia, 2),
            'cuota_fija': round(cuota_fija, 2),
            'total': round(costo_energia + float(cuota_fija), 2)
        }

    def total_a_pagar(self):
        desglose = self.desglose_pago()
        return desglose['total'] if desglose else 0
    
    pagado = models.BooleanField(default=False, verbose_name="¿Pagado?")

    def __str__(self):
        return f"Piso {self.piso} - {self.fecha_registro.date()}"