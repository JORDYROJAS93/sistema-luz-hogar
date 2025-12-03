from django import forms
from .models import Medicion
from .models import Medicion, ReciboGeneral

class MedicionForm(forms.ModelForm):

    class Meta:
        model = Medicion
        fields = ['piso', 'lectura_actual']
        widgets = {
            'piso': forms.Select(attrs={'class': 'form-select', 'id': 'select-piso'}), # Agregamos ID para JS
            'lectura_actual': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Ej: 1540.50'}),
        }
        labels = {
            'piso': 'Selecciona tu Piso / Familia',
            'lectura_actual': 'Ingresa la lectura de hoy (kWh)',
        }

    # Esta función valida los datos ANTES de tocar la base de datos
    def clean(self):
        cleaned_data = super().clean()
        piso = cleaned_data.get('piso')
        lectura_actual = cleaned_data.get('lectura_actual')

        if piso and lectura_actual:
            # Buscamos la última lectura de ese piso
            ultima_medicion = Medicion.objects.filter(piso=piso).order_by('-fecha_registro').first()
            
            if ultima_medicion:
                anterior = ultima_medicion.lectura_actual
                if lectura_actual < anterior:
                    # Aquí generamos el mensaje amigable
                    raise forms.ValidationError(
                        f"¡Error! La lectura no puede ser menor a la anterior. "
                        f"La última registrada fue: {anterior} kWh."
                    )
        
        return cleaned_data
    
class ReciboGeneralForm(forms.ModelForm):
    class Meta:
        model = ReciboGeneral
        fields = ['anio', 'mes', 'monto_total', 'consumo_total_kwh', 'cargos_fijos', 'imagen_recibo']
        widgets = {
            'anio': forms.NumberInput(attrs={'class': 'form-control'}),
            'mes': forms.NumberInput(attrs={'class': 'form-control'}),
            'monto_total': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'S/. Total del recibo'}),
            'consumo_total_kwh': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Total kWh'}),
            'cargos_fijos': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Suma de fijos (Alumbrado+Mant+Cargo)'}),
            'imagen_recibo': forms.FileInput(attrs={'class': 'form-control'}),
        }
        labels = {
            'monto_total': 'Monto Total a Pagar (S/.)',
            'consumo_total_kwh': 'Consumo Total (kWh)',
            'cargos_fijos': 'Cargos Fijos Totales (S/.)',
        }
