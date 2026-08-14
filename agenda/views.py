# agenda/views.py
import json
import re
from django.shortcuts import render
from django.core.serializers.json import DjangoJSONEncoder
from datetime import date
from .models import Agenda, LogAktivitas

def dashboard_view(request):
    logs = LogAktivitas.objects.all()[:4]
    hari_ini = date.today()
    
    agendas_qs = Agenda.objects.filter(tanggal_acara=hari_ini)
    total_agenda_hari_ini = agendas_qs.count()
    total_surat_tersimpan = Agenda.objects.count()
    
    agendas_list = list(agendas_qs)
    
    def ekstrak_jam(agenda):
        match = re.search(r'\d{1,2}[:.]\d{2}', agenda.waktu)
        if match:
            return int(re.sub(r'[:.]', '', match.group()))
        return 9999
        
    agendas_list.sort(key=ekstrak_jam)
    
    context = {
        'logs': logs,
        'agendas': agendas_list,
        'total_agenda_hari_ini': total_agenda_hari_ini,
        'total_surat_tersimpan': total_surat_tersimpan,
    }
    return render(request, 'dashboard.html', context)

def kalender_view(request):
    agendas_qs = Agenda.objects.values(
        'id', 'perihal', 'tanggal_acara', 'waktu', 
        'tipe_lokasi', 'detail_lokasi', 'link_pertemuan', 'meeting_id', 'passcode', 'file_pdf'
    )
    agendas_json = json.dumps(list(agendas_qs), cls=DjangoJSONEncoder)
    
    return render(request, 'agenda/calendar.html', {'agendas_json': agendas_json})