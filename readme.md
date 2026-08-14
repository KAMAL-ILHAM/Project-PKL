# 📄 DOCMAN — Document Management System

**Versi:** 1.0  
**Tema Desain:** Clean Minimalist & Soft Nature [cite: 1]  

DOCMAN adalah aplikasi web internal untuk mengelola surat undangan rapat/agenda dinas. Aplikasi ini mengotomatisasi proses pencatatan manual dengan memanfaatkan AI (menggunakan **Groq API**) untuk membaca dan mengekstrak data penting dari file PDF surat undangan secara cepat dan akurat [cite: 3, 9]. Pengguna hanya perlu mengunggah file PDF dan melakukan verifikasi singkat sebelum data tersimpan secara otomatis ke dalam sistem kalender [cite: 3].

---

## 🎨 Tema Desain & UI/UX (Best Practice)

UI/UX DOCMAN mengadopsi standar antarmuka SaaS modern [cite: 1]:
*   **White Space & Layout:** Mengandalkan ruang kosong yang lega untuk kenyamanan mata [cite: 1].
*   **Warna Dominan:** `bg-white` untuk kartu dan form, `bg-gray-50` untuk latar belakang luar area utama agar konten menonjol [cite: 1].
*   **Aksen Warna (Soft Green):** Penggunaan warna hijau secara eksklusif (seperti `bg-emerald-500` dan `bg-emerald-50`) sebagai penunjuk arah mata untuk tombol utama dan status [cite: 1].
*   **Tipografi:** Menggunakan font San-Serif modern dipadukan dengan teks `text-gray-900` untuk judul dan `text-gray-500` untuk teks sekunder [cite: 1].
*   **Visual Elements:** Penggunaan border radius (`rounded-xl` hingga `rounded-full`) dan bayangan lembut (`shadow-sm` hingga `shadow-xl` untuk modal) [cite: 1].

---

## 🚀 Tech Stack

*   **Backend:** Python (Django) [cite: 1]
*   **Database:** SQLite3 (bawaan Django) [cite: 1]
*   **AI Engine:** **Groq API** (Pemrosesan ekstraksi NLP berkecepatan tinggi, menggantikan Gemini sesuai pembaruan sistem) [cite: 9]
*   **Frontend:** HTML5, Tailwind CSS (styling), dan Alpine.js (interaktivitas) [cite: 1]

---

## 📂 Struktur Direktori Proyek (Aktual Berdasarkan Repositori)

Berdasarkan arsitektur terbaru yang diunggah ke repositori, berikut adalah susunan file proyek DOCMAN beserta best practice fungsinya [cite: 9]:

```text
DOCMAN/
├── Document_Management/      # Direktori Konfigurasi Utama Django (settings.py, urls.py, wsgi.py, asgi.py).
├── agenda/                   # Django App Utama. 
│   ├── migrations/           # Riwayat migrasi database.
│   ├── templates/            # (Di-render melalui root templates/)
│   ├── __init__.py
│   ├── admin.py              # Konfigurasi panel admin Django.
│   ├── apps.py               # Registrasi aplikasi agenda.
│   ├── models.py             # Skema database (tabel Agenda dll).
│   ├── tests.py              # Pengujian unit (Unit testing).
│   ├── urls.py               # Routing URL spesifik untuk modul agenda.
│   ├── utils.py              # Fungsi utilitas bantuan (pemrosesan data/file).
│   └── views.py              # Logika kontroler (Upload, render kalender, dll).
├── doc/                      # Dokumentasi internal proyek.
│   ├── AUTHORS               # Daftar kontributor.
│   ├── LICENSE               # Lisensi proyek.
│   └── README.md             # File dokumentasi utama.
├── static/                   # Direktori aset statis.
│   ├── css/
│   │   ├── input.css         # File sumber konfigurasi Tailwind CSS.
│   │   └── output.css        # File CSS hasil kompilasi.
│   └── img/                  # Ikon web dan gambar (favicon.ico).
├── templates/                # Direktori template antarmuka pengguna (HTML global).
│   ├── agenda/               
│   │   ├── components/       
│   │   │   └── modal_upload.html # Komponen pop-up unggah surat.
│   │   └── calendar.html     # Halaman antarmuka grid kalender.
│   ├── base.html             # Template induk/kerangka utama (Sidebar, integrasi aset).
│   └── dashboard.html        # Halaman antarmuka beranda/ringkasan.
├── .gitignore                # Pengecualian file dari version control (menjaga keamanan .env).
├── favicon.ico               # Ikon situs web.
├── manage.py                 # File entry point CLI utama Django.
├── package-lock.json         # Mengunci versi spesifik dependensi Node.
├── package.json              # Konfigurasi project script untuk Tailwind CSS.
├── readme.md                 # Dokumentasi root (opsional/cadangan).
└── tailwind.config.js        # Konfigurasi Tailwind (Palet warna, font family).
```

### Best Practice Terapan pada Struktur:
1.  **Modularitas Kode:** Pemisahan antara konfigurasi global (`Document_Management`), logika aplikasi (`agenda`), dan utilitas bantuan (`utils.py`) menjaga kode tetap bersih (Clean Architecture) [cite: 9].
2.  **Modularitas Template:** Penggunaan `templates/base.html` sebagai *parent* (induk) dan `templates/agenda/components/` untuk *partial template* memastikan kode HTML efisien (DRY) [cite: 9].

---

## 🗄️ Database & Model Data

Aplikasi dikelola secara terpusat melalui file `agenda/models.py` yang menggunakan SQLite3 [cite: 9]:

**Model Utama (`Agenda`)** [cite: 1]
Menyimpan keseluruhan entitas acara hasil ekstraksi Groq API [cite: 1, 9]:
*   `perihal`, `tanggal_acara`, `waktu`
*   `tipe_lokasi` (Online/Offline)
*   `is_luar_samarinda` (Boolean) untuk menentukan otomatis indikator peringatan lokasi acara (H-3/H-1) [cite: 1, 3].
*   `detail_lokasi`, `meeting_id`, `passcode`
*   Refrensi file PDF yang terunggah.

---

## ⚙️ Alur Kerja Sistem (Business Flow)

1.  **Unggah Dokumen:** Pengguna menekan tombol unggah dan melakukan *drag & drop* file PDF melalui `modal_upload.html` [cite: 3, 9].
2.  **Pemrosesan Groq API:** Fungsi backend di `agenda/views.py` (dibantu `utils.py`) menerima PDF, mengekstrak teksnya, dan mengirimkannya ke **Groq API**. AI dikonfigurasi menggunakan instruksi (prompt) ketat untuk merespons murni dalam format JSON [cite: 1, 9].
3.  **Formulir Validasi:** Tampilan web menangkap respons JSON dari backend dan merendernya. Pengguna dapat mengecek hasil bacaan Groq AI dan merevisinya jika diperlukan [cite: 1, 3, 9].
4.  **Penyimpanan Permanen:** Ketika menekan "Simpan", sistem memperbarui tabel SQLite dan status visual di antarmuka kalender (`calendar.html`) [cite: 1, 3, 9].

---

## 💻 Instalasi dan Penggunaan Lokal

1.  Pastikan virtual environment telah aktif: `python -m venv venv` lalu `venv\Scripts\activate` (Windows).
2.  Install requirements aplikasi melalui pip (pastikan package untuk integrasi Groq sudah terinstal).
3.  Konfigurasi API: Pastikan file `.env` sudah terisi dengan kredensial Groq API (misal: `GROQ_API_KEY=YOUR_KEY`).
4.  Jalankan migrasi database: `python manage.py migrate`
5.  Compile Tailwind (jika ada perubahan UI): `npm run build` atau sesuai script di `package.json`.
6.  Jalankan server: `python manage.py runserver` dan akses pada `http://127.0.0.1:8000/`.
