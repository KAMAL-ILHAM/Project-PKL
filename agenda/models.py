from django.db import models

class Agenda(models.Model):
    # Pilihan untuk Tipe Lokasi
    TIPE_LOKASI_CHOICES = [
        ('Online', 'Online / Daring'),
        ('Offline', 'Offline / Luring'),
        ('Hybrid', 'Hybrid (Offline & Online)'),
    ]

    perihal = models.CharField(max_length=255, verbose_name="Perihal / Judul Agenda")
    tanggal_acara = models.DateField(verbose_name="Tanggal Acara")
    waktu = models.CharField(max_length=100, verbose_name="Waktu Acara (cth: 12.00 WITA s.d selesai)")
    tipe_lokasi = models.CharField(max_length=10, choices=TIPE_LOKASI_CHOICES, default='Offline')
    
    # Penentu apakah H-3 atau H-1
    is_luar_samarinda = models.BooleanField(default=False, verbose_name="Di Luar Samarinda (Trigger H-3)")
    
    # Bisa berisi alamat lengkap gedung atau Link Zoom
    detail_lokasi = models.TextField(verbose_name="Detail Lokasi", blank=True, null=True)
    link_pertemuan = models.TextField(verbose_name="Tautan (Link) Pertemuan", blank=True, null=True)
    
    # Null=True dan Blank=True karena jika offline, data ini akan kosong
    meeting_id = models.CharField(max_length=100, blank=True, null=True, verbose_name="Meeting ID")
    passcode = models.CharField(max_length=100, blank=True, null=True, verbose_name="Passcode")
    
    # Otomatis membuat folder berdasarkan tahun/bulan/tanggal saat file disimpan
    file_pdf = models.FileField(upload_to='uploads/%Y/%m/%d/', verbose_name="File Surat (PDF)")
    
    # Kapan data ini dimasukkan ke database
    waktu_dibuat = models.DateTimeField(auto_now_add=True)

    class Meta:
        # Mengurutkan data secara default berdasarkan tanggal acara terdekat
        ordering = ['tanggal_acara']
        verbose_name = "Agenda"
        verbose_name_plural = "Data Agenda"

    def __str__(self):
        return f"{self.tanggal_acara.strftime('%d-%m-%Y')} | {self.perihal}"


class LogAktivitas(models.Model):
    pesan = models.CharField(max_length=255, verbose_name="Pesan Log")
    
    # Menyimpan jam dan tanggal aktivitas secara otomatis
    waktu_dibuat = models.DateTimeField(auto_now_add=True)

    class Meta:
        # Mengurutkan dari yang paling baru
        ordering = ['-waktu_dibuat']
        verbose_name = "Log Aktivitas"
        verbose_name_plural = "Log Aktivitas"

    def __str__(self):
        return f"[{self.waktu_dibuat.strftime('%Y-%m-%d %H:%M')}] {self.pesan}"