from django.shortcuts import render, redirect
from .models import Medicion
from .forms import MedicionForm
import json
from django.http import HttpResponse
from django.template.loader import get_template
from xhtml2pdf import pisa
from django.shortcuts import get_object_or_404
from .forms import MedicionForm, ReciboGeneralForm
from django.utils import timezone # Para poner la fecha automática

# 1. Pantalla Principal (Dashboard)
def panel_hogar(request):
    mediciones = Medicion.objects.all().order_by('-fecha_registro')
    return render(request, 'mediciones/dashboard.html', {
        'lista_mediciones': mediciones
    })

# 2. Nueva función: Registrar Lectura
def registrar_lectura(request):
    if request.method == 'POST':
        form = MedicionForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('home')
    else:
        form = MedicionForm()

    # --- Lógica nueva para mostrar la ayuda visual ---
    # Creamos un diccionario: { '1': 1000.00, '2': 500.50, ... }
    historico = {}
    for piso_id, nombre in Medicion.PISOS: # Usamos la constante que definimos en models
        ultima = Medicion.objects.filter(piso=piso_id).order_by('-fecha_registro').first()
        historico[piso_id] = float(ultima.lectura_actual) if ultima else 0

    return render(request, 'mediciones/form_registro.html', {
        'form': form,
        'historico_json': json.dumps(historico) # Lo convertimos a texto para JS
    })

def generar_recibo_pdf(request, medicion_id):
    # 1. Buscamos la medición específica
    medicion = get_object_or_404(Medicion, pk=medicion_id)
    
    # 2. Definimos qué plantilla usar y qué datos pasarle
    template_path = 'mediciones/recibo_pdf.html'
    context = {'medicion': medicion}
    
    # 3. Renderizamos el HTML
    response = HttpResponse(content_type='application/pdf')
    # Esto hace que se descargue con nombre bonito. Si quitas 'attachment;', se abre en el navegador.
    response['Content-Disposition'] = f'attachment; filename="recibo_piso_{medicion.piso}.pdf"'
    
    template = get_template(template_path)
    html = template.render(context)

    # 4. Magia: Convertir HTML a PDF
    pisa_status = pisa.CreatePDF(html, dest=response)

    if pisa_status.err:
        return HttpResponse('Tuvimos un error generando el PDF <pre>' + html + '</pre>')
    
    return response

# 3. Nueva función: Ver Historial de un Piso
def historial_piso(request, piso_id):
    # Filtramos solo las mediciones del piso que nos pidan
    mediciones = Medicion.objects.filter(piso=piso_id).order_by('-fecha_registro')
    
    return render(request, 'mediciones/dashboard.html', {
        'lista_mediciones': mediciones,
        'filtro_activo': piso_id # Para saber que estamos filtrando
    })

def registrar_recibo(request):
    if request.method == 'POST':
        # Nota el 'request.FILES': Es obligatorio para subir fotos
        form = ReciboGeneralForm(request.POST, request.FILES) 
        if form.is_valid():
            try:
                form.save()
                return redirect('home')
            except:
                # Si intenta registrar un mes que ya existe, dará error
                form.add_error(None, "Ya existe un recibo registrado para este Mes y Año.")
    else:
        # Pre-llenamos con el mes y año actual para ahorrar tiempo
        now = timezone.now()
        form = ReciboGeneralForm(initial={'anio': now.year, 'mes': now.month})

    return render(request, 'mediciones/form_recibo.html', {'form': form})