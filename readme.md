# DOCMAN — Document Management System

DOCMAN adalah aplikasi web internal untuk membantu pengelolaan surat undangan dan agenda dinas. Aplikasi ini dibuat untuk mempermudah proses pencatatan agenda yang sebelumnya dilakukan secara manual.

Pengguna dapat mengunggah surat undangan dalam format PDF. Sistem akan membaca isi dokumen dan mengambil informasi yang diperlukan untuk membuat agenda, seperti perihal, tanggal, waktu, dan lokasi kegiatan. Data hasil pembacaan dapat diperiksa dan diperbaiki sebelum disimpan ke dalam sistem.

## Fitur

- Upload surat undangan dalam format PDF
- Ekstraksi informasi dari surat secara otomatis (Menggunakan Regex murni, tanpa limit API)
- Pembacaan teks dari dokumen PDF
- Pencarian dan pemfilteran data
- Validasi dan pengeditan hasil ekstraksi
- Penyimpanan surat dan agenda
- Kalender agenda interaktif
- **Melihat jadwal agenda mendatang (7 hari ke depan)**
- Statistik agenda dan grafik pertemuan tahunan
- **Export rekap data agenda per bulan ke dokumen PDF**
- Riwayat aktivitas sistem
- Tampilan agenda berdasarkan tahun
- Preview file PDF
- Penanda agenda yang berlangsung di luar Samarinda
- Pengelolaan agenda melalui antarmuka web

## Teknologi

- **Backend:** Python, Django
- **Database:** SQLite3
- **Frontend:** HTML5, Tailwind CSS, JavaScript
- **Interaktivitas:** Alpine.js
- **Ekstraksi Data:** Regex tingkat lanjut dan pemrosesan teks PDF
- **PDF Processing:** Poppler, ReportLab (untuk Export PDF)
- **OCR:** Tesseract OCR
- **Package Manager:** npm

## Struktur Proyek

```text
DOCMAN/
│
├── agenda/
│   ├── __pycache__/
│   ├── migrations/
│   ├── __init__.py
│   ├── admin.py
│   ├── api.py
│   ├── apps.py
│   ├── models.py
│   ├── tests.py
│   ├── urls.py
│   ├── utils.py
│   └── views.py
│
├── doc/
│
├── Document_Management/
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
│
├── media/
│   └── ...
│
├── node_modules/
│
├── poppler-26.02.0/
│   └── ...
│
├── static/
│   ├── css/
│   ├── img/
│   └── js/
│
├── templates/
│   ├── agenda/
│   │   ├── calendar.html
│   │   ├── statistik.html
│   │   └── components/
│   │       ├── modal_agenda_hari_ini.html
│   │       ├── modal_agenda_mendatang.html
│   │       ├── modal_delete_confirm.html
│   │       ├── modal_edit_agenda.html
│   │       ├── modal_export_pdf.html
│   │       ├── modal_pdf_viewer.html
│   │       ├── modal_riwayat.html
│   │       ├── modal_upload.html
│   │       ├── modal_year_view.html
│   │       └── toast.html
│   │
│   ├── includes/
│   │   └── sidebar.html
│   │
│   ├── base.html
│   └── dashboard.html
│
├── Tesseract-OCR/
│   └── ...
│
├── .env
├── .gitignore
├── db.sqlite3
├── favicon.ico
├── Jalankan_DOCMAN.bat
├── manage.py
├── package.json
├── package-lock.json
├── readme.md
└── tailwind.config.js
```

### Struktur Utama

#### `agenda/`

Berisi aplikasi utama DOCMAN. Proses pengelolaan agenda, pemrosesan dokumen, API, dan akses database berada di dalam folder ini.

- `models.py` — mendefinisikan model database.
- `views.py` — menangani proses dan tampilan aplikasi serta logika ekspor data.
- `api.py` — menangani endpoint API yang digunakan aplikasi.
- `utils.py` — berisi fungsi mandiri untuk membantu proses pengolahan dokumen dan ekstraksi data Regex.
- `urls.py` — mengatur URL untuk aplikasi agenda.
- `admin.py` — konfigurasi Django Admin.
- `tests.py` — tempat pengujian aplikasi.

#### `templates/`

Berisi seluruh tampilan antarmuka DOCMAN.

`base.html` digunakan sebagai template dasar, sedangkan `dashboard.html`, `calendar.html`, dan `statistik.html` digunakan untuk halaman utama aplikasi.

Folder `components/` berisi komponen modal yang digunakan pada berbagai proses interaktif (seperti popup jadwal mendatang, upload surat, riwayat sistem, export laporan, dll).

Folder `includes/` digunakan untuk bagian template yang digunakan kembali pada beberapa halaman.

#### `static/`

Berisi file yang digunakan untuk tampilan dan interaksi halaman.

CSS digunakan untuk styling halaman (Tailwind), img untuk gambar dan aset visual, sedangkan js berisi script JavaScript (seperti Chart.js dan kalender).

#### `media/`

Digunakan untuk menyimpan file yang diunggah melalui aplikasi, terutama dokumen surat dalam format PDF.

#### `poppler-26.02.0/` & `Tesseract-OCR/`

Berisi kebutuhan Poppler dan Tesseract yang digunakan dalam proses pengolahan dokumen PDF serta pembacaan teks dari gambar (OCR).

## Database

DOCMAN menggunakan SQLite3 sebagai database utama. Model utama yang digunakan adalah Agenda. Model ini menyimpan informasi kegiatan yang diperoleh dari surat undangan. Data agenda meliputi:

- Perihal
- Tanggal acara
- Waktu acara
- Tipe lokasi (Online / Offline / Hybrid)
- Status kegiatan di luar Samarinda
- Detail lokasi
- Meeting ID & Passcode
- File surat (PDF)
- Riwayat Pembaruan Sistem

## Alur Sistem

```text
             Upload Surat PDF
                    │
                    ▼
              Baca Dokumen
                    │
                    ▼
          Ekstraksi Teks / OCR
                    │
                    ▼
       Pemrosesan Mandiri dengan Regex
                    │
                    ▼
             Hasil Ekstraksi
                    │
                    ▼
             Verifikasi Data
                    │
              ┌─────┴─────┐
              │           │
           Edit         Sesuai
              │           │
              └─────┬─────┘
                    ▼
                 Simpan
                    │
                    ▼
             Database Agenda
                    │
                    ▼
    Kalender, Dashboard & Statistik PDF
```

## Ekstraksi Data

Sistem ekstraksi data DOCMAN telah dioptimasi secara menyeluruh. DOCMAN murni menggunakan pemrosesan teks tingkat lanjut dan pola Regex untuk mengekstrak informasi dari surat undangan. Sistem ini sebelumnya menggunakan layanan AI eksternal (API Groq), namun kini telah bermigrasi sepenuhnya menjadi mesin ekstraksi mandiri berbasis Regex. Hal ini membuat proses pembacaan menjadi instan, gratis, dan terbebas dari limitasi request API.

Informasi yang dicari dan diekstrak secara otomatis meliputi:

- Perihal atau hal surat
- Tanggal kegiatan (beserta konversi format)
- Waktu kegiatan
- Detail lokasi fisik
- Kredensial rapat virtual (Link pertemuan, Zoom ID, Passcode)
- Penentuan otomatis tipe rapat (Offline, Online, Hybrid)

Untuk dokumen yang merupakan hasil scan atau gambar, sistem menyediakan dukungan OCR tingkat lanjut menggunakan Tesseract resolusi tinggi.

## Verifikasi Data

Hasil ekstraksi tidak langsung disimpan sebagai data final. Sistem akan menampilkan hasil pembacaan pada form pop-up terlebih dahulu sehingga pengguna dapat melakukan pemeriksaan secara visual. Jika terdapat informasi yang kurang tepat akibat format surat yang tidak lazim, pengguna dapat langsung mengoreksi data tersebut sebelum menyimpannya ke database.

## Kalender, Dashboard, dan Statistik

Data yang telah diverifikasi dan disimpan dapat dipantau melalui beberapa instrumen:

- **Dashboard Interaktif:** Menyajikan ringkasan metrik, daftar agenda hari ini, hingga menu dropdown khusus untuk memantau detail agenda hingga 7 hari ke depan secara cepat.
- **Kalender:** Menyajikan tata letak jadwal bulanan dan tahunan secara visual.
- **Statistik & Rekapitulasi:** Menyediakan grafik garis untuk tren rapat tahunan.
- **Export PDF:** Pengguna dapat memfilter rincian agenda berdasarkan bulan tertentu, lalu mengekstraknya menjadi sebuah dokumen laporan PDF yang tertata rapi (berupa tabel berwarna landscape) untuk kebutuhan pelaporan kepada atasan.

## Instalasi

### 1. Clone Repository

```bash
git clone <repository-url>
cd DOCMAN
```

### 2. Buat Virtual Environment

```bash
python -m venv venv
```

Aktifkan virtual environment pada Windows:

```bash
venv\Scripts\activate
```

### 3. Install Dependency Python

Pastikan Django dan package Python yang digunakan (termasuk pdf2image, pytesseract, reportlab) sudah terpasang.

```bash
pip install -r requirements.txt
# (Atau instal manual: pip install django pdf2image pytesseract pdfplumber reportlab dll)
```

### 4. Install Dependency Frontend

```bash
npm install
```

### 5. Migrasi Database

```bash
python manage.py makemigrations
python manage.py migrate
```

### 6. Jalankan Tailwind CSS (Build)

```bash
npm run build
```

### 7. Jalankan Server

```bash
python manage.py runserver
```

Buka aplikasi DOCMAN melalui browser pada alamat: `http://127.0.0.1:8000/`

## Menjalankan DOCMAN di Windows

Project ini menyediakan shortcut file `Jalankan_DOCMAN.bat`. File tersebut dapat digunakan oleh pengguna awam untuk menjalankan aplikasi (menghidupkan server dan membuka browser) secara instan cukup dengan sekali klik dua kali (double-click).

## Konfigurasi Environment

Konfigurasi yang bersifat lokal atau path spesifik (seperti Poppler dan Tesseract) dapat disesuaikan pada konfigurasi sistem atau `.env`. File lingkungan lokal ini sebaiknya tidak dimasukkan ke dalam repository.

## Pengembangan

DOCMAN dikembangkan menggunakan pola desain MVT (Model-View-Template) dari Django. Pemisahan struktur yang ketat antara model data, proses ekstraksi utilitas, dan antarmuka komponen modal (Alpine.js) dibuat agar pemeliharaan, penambahan grafik statistik, maupun perombakan format laporan PDF dapat dilakukan secara modular tanpa merusak fungsi inti aplikasi.
