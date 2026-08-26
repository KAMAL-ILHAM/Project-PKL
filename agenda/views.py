# agenda/views.py
import json
import re
from django.shortcuts import render
from django.core.serializers.json import DjangoJSONEncoder
from datetime import date, timedelta
from .models import Agenda, LogAktivitas
from django.db.models import Count
from django.db.models.functions import ExtractMonth
from django.http import HttpResponse
from reportlab.lib.pagesizes import A4, landscape
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.lib import colors


def dashboard_view(request):
    logs = LogAktivitas.objects.all().order_by('-waktu_dibuat')[:15] 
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
    
    agenda_7_hari = []
    nama_hari = ['Senin', 'Selasa', 'Rabu', 'Kamis', 'Jumat', 'Sabtu', 'Minggu']
    nama_bulan = ['', 'Jan', 'Feb', 'Mar', 'Apr', 'Mei', 'Jun', 'Jul', 'Agu', 'Sep', 'Okt', 'Nov', 'Des']
    
    for i in range(1, 8):
        tgl_target = hari_ini + timedelta(days=i)
        
        # Membuat label yang ramah dibaca (Besok, Lusa, atau Nama Hari)
        if i == 1:
            label = f"Besok, {tgl_target.day} {nama_bulan[tgl_target.month]}"
        elif i == 2:
            label = f"Lusa, {tgl_target.day} {nama_bulan[tgl_target.month]}"
        else:
            label = f"{nama_hari[tgl_target.weekday()]}, {tgl_target.day} {nama_bulan[tgl_target.month]}"
            
        # Mengambil agenda untuk tanggal tersebut
        agendas_target = Agenda.objects.filter(tanggal_acara=tgl_target).order_by('waktu')
        
        agenda_7_hari.append({
            'id_tgl': str(tgl_target), # Contoh: '2026-08-27'
            'label': label,
            'agendas': agendas_target,
            'jumlah': agendas_target.count()
        })
    
    context = {
        'logs': logs,
        'agendas': agendas_list,
        'total_agenda_hari_ini': total_agenda_hari_ini,
        'total_surat_tersimpan': total_surat_tersimpan,
        'agenda_7_hari': agenda_7_hari, 
    }
    return render(request, 'dashboard.html', context)

def kalender_view(request):
    agendas_qs = Agenda.objects.values(
        'id', 'perihal', 'tanggal_acara', 'waktu', 
        'tipe_lokasi', 'detail_lokasi', 'link_pertemuan', 'meeting_id', 'passcode', 'file_pdf'
    )
    agendas_json = json.dumps(list(agendas_qs), cls=DjangoJSONEncoder)
    
    return render(request, 'agenda/calendar.html', {'agendas_json': agendas_json})

def statistik_view(request):
    tahun_sekarang = date.today().year
    
    bulan_dipilih = int(request.GET.get('bulan', date.today().month))
    
    agendas_per_bulan = Agenda.objects.filter(tanggal_acara__year=tahun_sekarang)\
        .annotate(bulan=ExtractMonth('tanggal_acara'))\
        .values('bulan')\
        .annotate(total=Count('id'))\
        .order_by('bulan')
        
    data_bulanan = [0] * 12 
    for item in agendas_per_bulan:
        data_bulanan[item['bulan'] - 1] = item['total'] 
        
    total_tahunan = sum(data_bulanan)
    
    agenda_list = Agenda.objects.filter(
        tanggal_acara__year=tahun_sekarang,
        tanggal_acara__month=bulan_dipilih
    ).order_by('-tanggal_acara') 
    
    total_bulan_ini = agenda_list.count()
    
    daftar_bulan = [
        (1, 'Januari'), (2, 'Februari'), (3, 'Maret'), (4, 'April'),
        (5, 'Mei'), (6, 'Juni'), (7, 'Juli'), (8, 'Agustus'),
        (9, 'September'), (10, 'Oktober'), (11, 'November'), (12, 'Desember')
    ]
    
    nama_bulan_dipilih = dict(daftar_bulan).get(bulan_dipilih, '')
    
    context = {
        'tahun': tahun_sekarang,
        'data_grafik': json.dumps(data_bulanan),
        'total_tahunan': total_tahunan,
        'agenda_list': agenda_list,
        'daftar_bulan': daftar_bulan,
        'bulan_dipilih': bulan_dipilih,
        'nama_bulan_dipilih': nama_bulan_dipilih,
        'total_bulan_ini': total_bulan_ini,
    }
    return render(request, 'agenda/statistik.html', context)

def export_pdf_view(request):
    tahun = date.today().year
    bulan = int(request.GET.get('bulan', date.today().month))
    
    daftar_bulan = {
        1: 'Januari', 2: 'Februari', 3: 'Maret', 4: 'April',
        5: 'Mei', 6: 'Juni', 7: 'Juli', 8: 'Agustus',
        9: 'September', 10: 'Oktober', 11: 'November', 12: 'Desember'
    }
    nama_bulan = daftar_bulan.get(bulan, '')

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="Rekap_Agenda_{nama_bulan}_{tahun}.pdf"'

    doc = SimpleDocTemplate(response, pagesize=landscape(A4), rightMargin=30, leftMargin=30, topMargin=30, bottomMargin=30)
    elements = []
    styles = getSampleStyleSheet()

    style_cell = ParagraphStyle(
        name='Cell',
        fontName='Helvetica',
        fontSize=9,
        leading=13,
        wordWrap='CJK'
    )
    
    style_cell_center = ParagraphStyle(
        name='CellCenter',
        parent=style_cell,
        alignment=TA_CENTER
    )

    judul = Paragraph(f"<b>LAPORAN REKAPITULASI AGENDA RAPAT - {nama_bulan.upper()} {tahun}</b>", styles['Title'])
    elements.append(judul)
    elements.append(Spacer(1, 20))

    agendas = Agenda.objects.filter(tanggal_acara__year=tahun, tanggal_acara__month=bulan).order_by('tanggal_acara')

    data_tabel = [[
        Paragraph('<b>Tanggal</b>', style_cell_center), 
        Paragraph('<b>Perihal</b>', style_cell_center), 
        Paragraph('<b>Tipe</b>', style_cell_center), 
        Paragraph('<b>Waktu</b>', style_cell_center), 
        Paragraph('<b>Detail Lokasi / Tautan</b>', style_cell_center)
    ]]

    for agenda in agendas:
        tgl = Paragraph(agenda.tanggal_acara.strftime("%d-%m-%Y"), style_cell_center)
        perihal = Paragraph(agenda.perihal, style_cell)
        
        color_tipe = "green" if agenda.tipe_lokasi == 'Offline' else ("blue" if agenda.tipe_lokasi == 'Online' else "red")
        tipe = Paragraph(f"<b><font color='{color_tipe}'>{agenda.tipe_lokasi}</font></b>", style_cell_center)
        
        waktu = Paragraph(agenda.waktu, style_cell)
        
        lokasi_lines = []
        if agenda.tipe_lokasi in ['Online', 'Hybrid']:
            if agenda.detail_lokasi and agenda.tipe_lokasi == 'Hybrid':
                lokasi_lines.append(f"<b>Tempat:</b> {agenda.detail_lokasi}")
            
            if agenda.meeting_id:
                lokasi_lines.append(f"<b>ID Rapat:</b> {agenda.meeting_id}")
            if agenda.passcode:
                lokasi_lines.append(f"<b>Passcode:</b> {agenda.passcode}")
            if agenda.link_pertemuan:
                lokasi_lines.append(f"<b>Link:</b> <font color='blue'><u>{agenda.link_pertemuan}</u></font>")
            
            if not lokasi_lines and agenda.detail_lokasi:
                lokasi_lines.append(agenda.detail_lokasi)
        else:
            if agenda.detail_lokasi:
                lokasi_lines.append(agenda.detail_lokasi)
        
        lokasi_teks = "<br/>".join(lokasi_lines) if lokasi_lines else "-"
        lokasi = Paragraph(lokasi_teks, style_cell)

        data_tabel.append([tgl, perihal, tipe, waktu, lokasi])

    if len(data_tabel) == 1:
        elements.append(Paragraph("<i>Tidak ada agenda rapat yang terdaftar pada bulan ini.</i>", styles['Normal']))
    else:
        table = Table(data_tabel, colWidths=[65, 250, 55, 95, 315], repeatRows=1)
        
        gaya_tabel = TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#10b981')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('LEFTPADDING', (0, 0), (-1, -1), 6),
            ('RIGHTPADDING', (0, 0), (-1, -1), 6),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#d1d5db')),
        ])
        
        for i in range(1, len(data_tabel)):
            if i % 2 == 0:
                gaya_tabel.add('BACKGROUND', (0, i), (-1, i), colors.HexColor('#f9fafb'))
            else:
                gaya_tabel.add('BACKGROUND', (0, i), (-1, i), colors.white)
                
        table.setStyle(gaya_tabel)
        elements.append(table)

    doc.build(elements)
    return response