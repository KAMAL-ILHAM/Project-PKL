# agenda/api.py
import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.shortcuts import get_object_or_404
from .models import Agenda, LogAktivitas
from .utils import ekstrak_data_dari_pdf

@csrf_exempt 
def api_ekstrak_pdf(request):
    if request.method == 'POST' and request.FILES.get('file_pdf'):
        file_pdf = request.FILES['file_pdf']
        hasil_ai = ekstrak_data_dari_pdf(file_pdf)
        
        if "error" in hasil_ai:
            return JsonResponse({"status": "error", "message": hasil_ai["error"]}, status=400)
        return JsonResponse({"status": "success", "data": hasil_ai})
    
    # TAMBAHKAN BARIS INI: Untuk menangani jika nama file bukan 'file_pdf'
    return JsonResponse({"status": "error", "message": "File PDF tidak ditemukan atau format salah"}, status=400)

@csrf_exempt
def api_simpan_agenda(request):
    if request.method == 'POST':
        try:
            agenda_baru = Agenda.objects.create(
                perihal=request.POST.get('perihal'),
                tanggal_acara=request.POST.get('tanggal_acara'),
                waktu=request.POST.get('waktu'),
                tipe_lokasi=request.POST.get('tipe_lokasi'),
                detail_lokasi=request.POST.get('detail_lokasi'),
                link_pertemuan=request.POST.get('link_pertemuan', ''),
                meeting_id=request.POST.get('meeting_id', ''),
                passcode=request.POST.get('passcode', ''),
                file_pdf=request.FILES.get('file_pdf')
            )
            LogAktivitas.objects.create(pesan=f"Menambahkan surat/agenda baru: {agenda_baru.perihal}")

            return JsonResponse({
                "status": "success", 
                "message": "Agenda berhasil disimpan",
                "data": {
                    "id": agenda_baru.id,
                    "perihal": agenda_baru.perihal,
                    "tanggal_acara": str(agenda_baru.tanggal_acara),
                    "waktu": agenda_baru.waktu,
                    "tipe_lokasi": agenda_baru.tipe_lokasi,
                    "detail_lokasi": agenda_baru.detail_lokasi,
                    "link_pertemuan": agenda_baru.link_pertemuan,
                    "meeting_id": agenda_baru.meeting_id,
                    "passcode": agenda_baru.passcode,
                    "file_pdf": agenda_baru.file_pdf.url if agenda_baru.file_pdf else None
                }
            })
        except Exception as e:
            return JsonResponse({"status": "error", "message": str(e)}, status=400)
    return JsonResponse({"status": "error", "message": "Metode tidak diizinkan"}, status=405)

@csrf_exempt
def api_hapus_agenda(request, id):
    if request.method == 'POST':
        try:
            agenda = get_object_or_404(Agenda, id=id)
            perihal = agenda.perihal
            agenda.delete()
            LogAktivitas.objects.create(pesan=f"Menghapus agenda: {perihal}")
            return JsonResponse({"status": "success", "message": "Agenda dihapus"})
        except Exception as e:
            return JsonResponse({"status": "error", "message": str(e)}, status=400)
    return JsonResponse({"status": "error", "message": "Metode tidak diizinkan"}, status=405)

@csrf_exempt
def api_edit_agenda(request, id):
    if request.method == 'POST':
        try:
            agenda = get_object_or_404(Agenda, id=id)
            
            # Memperbarui semua field yang ada
            agenda.perihal = request.POST.get('perihal', agenda.perihal)
            agenda.tanggal_acara = request.POST.get('tanggal_acara', agenda.tanggal_acara)
            agenda.waktu = request.POST.get('waktu', agenda.waktu)
            agenda.tipe_lokasi = request.POST.get('tipe_lokasi', agenda.tipe_lokasi)
            agenda.detail_lokasi = request.POST.get('detail_lokasi', agenda.detail_lokasi)
            
            # Menangkap link_pertemuan saat proses edit
            agenda.link_pertemuan = request.POST.get('link_pertemuan', agenda.link_pertemuan) 
            
            agenda.meeting_id = request.POST.get('meeting_id', agenda.meeting_id)
            agenda.passcode = request.POST.get('passcode', agenda.passcode)
            
            if request.FILES.get('file_pdf'):
                agenda.file_pdf = request.FILES.get('file_pdf')
                
            agenda.save()
            LogAktivitas.objects.create(pesan=f"Memperbarui agenda: {agenda.perihal}")
            return JsonResponse({"status": "success", "message": "Agenda diperbarui"})
        except Exception as e:
            return JsonResponse({"status": "error", "message": str(e)}, status=400)
    return JsonResponse({"status": "error", "message": "Metode tidak diizinkan"}, status=405)