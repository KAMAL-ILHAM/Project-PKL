# agenda/views.py
import json
from django.shortcuts import render
from django.core.serializers.json import DjangoJSONEncoder
from datetime import date
from .models import Agenda, LogAktivitas

def dashboard_view(request):
    logs = LogAktivitas.objects.all()[:4]
    hari_ini = date.today()
    agendas = Agenda.objects.filter(tanggal_acara=hari_ini)
    total_surat_tersimpan = Agenda.objects.count()
    
    context = {
        'logs': logs,
        'agendas': agendas,
        'total_agenda_hari_ini': agendas.count(),
        'total_surat_tersimpan': total_surat_tersimpan,
    }
    return render(request, 'dashboard.html', context)

def kalender_view(request):
    agendas_qs = Agenda.objects.values(
        'id', 'perihal', 'tanggal_acara', 'waktu', 
        'tipe_lokasi', 'detail_lokasi', 'meeting_id', 'passcode', 'file_pdf'
    )
    agendas_json = json.dumps(list(agendas_qs), cls=DjangoJSONEncoder)
    
    return render(request, 'agenda/calendar.html', {'agendas_json': agendas_json})