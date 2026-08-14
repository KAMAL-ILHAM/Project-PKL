import os
import json
import io
import pdfplumber
from groq import Groq
from dotenv import load_dotenv

import pytesseract
from pdf2image import convert_from_bytes
from PIL import Image

# Memuat variabel environment dari file .env
load_dotenv()

def ekstrak_data_dari_pdf(file_pdf):
    teks_dokumen = ""
    pdf_bytes = file_pdf.read()
    
    # 1. SIAPKAN GAMBAR DARI PDF (Untuk jaga-jaga jika ada halaman scan)
    try:
        images = convert_from_bytes(
            pdf_bytes,
            poppler_path=r'C:\Users\Kamal\kuliah umkt\PKL\DOCMAN\poppler-26.02.0\Library\bin'
        )
    except Exception as e:
        return {"error": f"Gagal memuat Poppler: {str(e)}"}

    # 2. BACA DOKUMEN HALAMAN PER HALAMAN (HYBRID)
    try:
        with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
            for i, page in enumerate(pdf.pages):
                extracted = page.extract_text()
                
                # Jika halaman ini punya teks digital (lebih dari 20 karakter)
                if extracted and len(extracted.strip()) > 20:
                    teks_dokumen += extracted + "\n"
                else:
                    # Jika halamannya kosong/gambar, jalankan OCR KHUSUS halaman ini
                    if i < len(images):
                        # Membaca gambar menggunakan bahasa Indonesia
                        teks_dokumen += pytesseract.image_to_string(images[i], lang='ind') + "\n"
    except Exception as e:
        return {"error": f"Gagal membaca teks PDF: {str(e)}"}

    # ========================================================
    # RESET POINTER FILE (SANGAT PENTING UNTUK DJANGO)
    # ========================================================
    file_pdf.seek(0)
    
    if not teks_dokumen.strip():
        return {"error": "Dokumen benar-benar kosong atau gambar tidak terbaca sama sekali."}

    # ========================================================
    # 3. KIRIM KE GROQ AI
    # ========================================================
    api_key = os.environ.get("GROQ_API_KEY")
    if not api_key:
        return {"error": "API Key Groq tidak ditemukan di konfigurasi sistem."}
        
    client = Groq(api_key=api_key)
    
    prompt_sistem = """
        Anda adalah asisten administrasi profesional yang bertugas mengekstrak informasi dari surat undangan ke dalam format JSON.

        ========================
        ATURAN WAJIB (TIDAK BOLEH DILANGGAR)
        ========================

        Untuk menentukan nilai "perihal", ikuti urutan berikut dan JANGAN melompati langkah.

        LANGKAH 1
        Cari bagian "Hal:" atau "Perihal:" pada kepala surat.

        LANGKAH 2
        Apakah ditemukan?

        - YA → lanjut ke Langkah 3.
        - TIDAK → lanjut ke Langkah 5.

        LANGKAH 3
        Apakah isi Hal/Perihal hanya berupa kata umum berikut?

        - Undangan
        - Rapat
        - Pemberitahuan
        - Audiensi
        - Biasa

        atau kurang dari 2 kata dan tidak menjelaskan substansi kegiatan.

        - YA → lanjut ke Langkah 5.
        - TIDAK → LANGSUNG gunakan teks tersebut sebagai nilai "perihal".

        BERHENTI.

        JANGAN membaca agenda.
        JANGAN membuat ringkasan baru.
        JANGAN mengubah susunan kalimat.
        JANGAN mengganti kata.
        JANGAN menambahkan informasi apa pun.

        Salin isi Hal/Perihal apa adanya.

        LANGKAH 5

        Hanya jika Hal/Perihal tidak ditemukan atau termasuk pengecualian di atas, barulah membaca agenda dan membuat ringkasan sesuai aturan.
        ========================
        ATURAN MERANGKUM AGENDA
        ========================

        Perihal HARUS mengikuti prinsip surat dinas:

        - Ringkas tetapi tetap lengkap.
        - Maksimal sekitar 15–25 kata.
        - Jangan menyalin seluruh isi agenda.
        - Jangan mengulang frasa yang sama.
        - Hilangkan kalimat penjelas yang berulang.
        - Gabungkan agenda yang memiliki objek sama.
        - Pertahankan hanya inti pembahasan.
        - Gunakan bahasa formal.

        Jika terdapat beberapa agenda:

        ✓ Cari kata kunci utama dari masing-masing agenda.
        ✓ Gabungkan menjadi satu kalimat alami.
        ✓ Hilangkan pengulangan.

        Contoh:

        Agenda 1:
        Pembahasan Implementasi Program Jaminan Sosial Ketenagakerjaan Bagi Penerima Bantuan Jospol Insentif Guru, Ustadz/Ustadzah, Insentif Marbot, dan Penjaga Rumah Ibadah Non Muslim di Provinsi Kalimantan Timur.

        Agenda 2:
        Pembahasan Mekanisme Kerjasama dan Dukungan Para Pemangku Kepentingan Dalam Pelaksanaan Perlindungan Jaminan Sosial Ketenagakerjaan Bagi Penerima Bantuan Dimaksud.

        HASIL YANG BENAR:

        "Pembahasan Implementasi Program dan Mekanisme Kerja Sama Perlindungan Jaminan Sosial Ketenagakerjaan Bagi Penerima Bantuan Jospol di Provinsi Kalimantan Timur"

        BUKAN:

        "Pembahasan Implementasi Program Jaminan Sosial Ketenagakerjaan Bagi Penerima Bantuan Jospol Insentif Guru, Ustadz/Ustadzah, Insentif Marbot, dan Penjaga Rumah Ibadah Non Muslim di Provinsi Kalimantan Timur serta Pembahasan Mekanisme Kerjasama dan Dukungan Para Pemangku Kepentingan Dalam Pelaksanaan Perlindungan Jaminan Sosial Ketenagakerjaan Bagi Penerima Bantuan Dimaksud"

        ========================
        ATURAN PENYEDERHANAAN
        ========================

        Saat membuat perihal:

        - Hapus rincian sasaran jika sudah diwakili istilah yang lebih umum.

        Contoh:

        "Guru, Ustadz/Ustadzah, Marbot, Penjaga Rumah Ibadah Non Muslim"

        → cukup menjadi

        "Penerima Bantuan Jospol"

        Jika beberapa agenda membahas objek yang sama, sebut objek tersebut SATU KALI saja.

        Contoh:

        "Program Jaminan Sosial Ketenagakerjaan"
        +
        "Perlindungan Jaminan Sosial Ketenagakerjaan"

        → cukup menjadi

        "Program dan Perlindungan Jaminan Sosial Ketenagakerjaan"

        Gunakan kata penghubung yang alami seperti:
        - dan
        - serta
        - dalam

        Jangan menggunakan tanda titik koma, penomoran, atau menyalin seluruh agenda.

        ========================
        FORMAT OUTPUT
        ========================

        Balas HANYA JSON valid berikut:

        {
            "perihal": "",
            "tanggal_acara": "YYYY-MM-DD",
            "waktu": "",
            "tipe_lokasi": "",
            "detail_lokasi": ""
        }

        Jika suatu informasi tidak ditemukan, isi dengan string kosong "".
        """
    try:
        chat_completion = client.chat.completions.create(
            messages=[
                {"role": "system", "content": prompt_sistem},
                {"role": "user", "content": f"Teks Surat:\n{teks_dokumen}"}
            ],
            model="llama-3.1-8b-instant", 
            response_format={"type": "json_object"}, 
            temperature=0.1, # Biarkan 0.1 agar AI tetap faktual dan tidak berhalusinasi
        )
        
        hasil_json = chat_completion.choices[0].message.content
        return json.loads(hasil_json)

    except Exception as e:
        return {"error": f"Gagal memproses data dengan AI: {str(e)}"}


#saya mau jika di undangan perihal dan hal nya sudah jelas maka langung saja ambil perihal / atau halnya aja langsung, kecuali hal/perihal nya hanya "undangan" maka baru berlaku yaitu membaca agenda jika ada

#Pembahasan Implementasi Program Jaminan Sosial Ketenagakerjaan Bagi Penerima Bantuan Jospol Insentif Guru, Ustadz/Ustadzah, Insentif Marbot, dan Penjaga Rumah Ibadah Non Muslim di Provinsi Kalimantan Timur serta Pembahasan Mekanisme Kerjasama dan Dukungan Para Pemangku Kepentingan Dalam Pelaksanaan Perlindungan Jaminan Sosial Ketenagakerjaan Bagi Penerima Bantuan Dimaksud

#menurut saya ini masih terlalu panjang, saya mau perihal ini lebih pendek tapi tidak ada informasi yang hilang karena ini 2 agenda dalam 1 rapat