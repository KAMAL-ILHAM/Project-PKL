import io
import re
import pdfplumber

import pytesseract
from pdf2image import convert_from_bytes
from PIL import Image

def ekstrak_data_dari_pdf(file_pdf):
    teks_dokumen = ""
    pdf_bytes = file_pdf.read()
    
    try:
        images = convert_from_bytes(
            pdf_bytes,
            dpi=300,
            first_page=1,
            last_page=2,
            poppler_path=r'C:\Users\Kamal\kuliah umkt\PKL\DOCMAN\poppler-26.02.0\Library\bin'
        )
    except Exception as e:
        return {"error": f"Gagal memuat Poppler: {str(e)}"}

    try:
        with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
            for i, page in enumerate(pdf.pages[:2]): 
                extracted = page.extract_text()
                
                if extracted and len(extracted.strip()) > 20:
                    teks_dokumen += extracted + "\n"
                else:
                    if i < len(images):
                        teks_dokumen += pytesseract.image_to_string(images[i], lang='ind') + "\n"
    except Exception as e:
        return {"error": f"Gagal membaca teks PDF: {str(e)}"}

    file_pdf.seek(0)
    
    if not teks_dokumen.strip():
        return {"error": "Dokumen benar-benar kosong atau gambar tidak terbaca sama sekali."}

    teks_dokumen = teks_dokumen.replace(';', ':').replace('|', ':').replace('! ', ': ')

    data_hasil = {
        "perihal": "",
        "tanggal_acara": "",
        "waktu": "",
        "tipe_lokasi": "Offline", 
        "detail_lokasi": "",
        "link_pertemuan": "",
        "meeting_id": "",
        "passcode": ""
    }

    perihal_match = re.search(r'(?im)^[^\w]*(?:Hal|Perihal)\s*[:\.]?\s*(.*?)(?=\n[^\w]*[A-Z][a-z]*\s*:|\n[^\w]*Yth|\n[^\w]*Kepada|\n\s*\n|\Z)', teks_dokumen, re.DOTALL)
    if perihal_match:
        perihal_bersih = perihal_match.group(1).replace('\n', ' ')
        data_hasil["perihal"] = re.sub(r'\s+', ' ', perihal_bersih).strip()

    waktu_match = re.search(r'(?im)^[^\w]*(?:Waktu|Pukul|Jam)\s*[:\.]?\s*([^\n]+)', teks_dokumen)
    if waktu_match:
        data_hasil["waktu"] = waktu_match.group(1).strip()

    tanggal_match = re.search(r'(?im)^[^\w]*(?:Hari[\s/,&]*Tanggal|Tanggal)\s*[:\.]?\s*([^\n]+)', teks_dokumen)
    if tanggal_match:
        tanggal_mentah = tanggal_match.group(1).strip()
        bulan_map = {
            'januari': '01', 'jan': '01', 'februari': '02', 'feb': '02',
            'maret': '03', 'mar': '03', 'april': '04', 'apr': '04',
            'mei': '05', 'juni': '06', 'jun': '06', 'juli': '07', 'jul': '07',
            'agustus': '08', 'agu': '08', 'aguslus': '08', 'september': '09', 'sep': '09',
            'oktober': '10', 'okt': '10', 'november': '11', 'nov': '11',
            'desember': '12', 'des': '12'
        }
        match_tgl = re.search(r'(\d{1,2})[\s\-]+([a-zA-Z]+)[\s\-]+(\d{4})', tanggal_mentah)
        if match_tgl:
            tgl = match_tgl.group(1).zfill(2)
            bln_teks = match_tgl.group(2).lower()
            thn = match_tgl.group(3)
            bln = bulan_map.get(bln_teks, '01')
            data_hasil["tanggal_acara"] = f"{thn}-{bln}-{tgl}"

    tempat_match = re.search(r'(?im)^[^\w]*(?:Tempat|Lokasi)\s*[:\.]?\s*(.*?)(?=\n[^\w]*[A-Z][a-z]*\s*:|\n[^\w]*Meeting|\n[^\w]*Acara|\n[^\w]*Catatan|\n[^\w]*Demikian|\n\s*\n|\Z)', teks_dokumen, re.DOTALL)
    if tempat_match:
        tempat_bersih = tempat_match.group(1).replace('\n', ' ')
        data_hasil["detail_lokasi"] = re.sub(r'\s+', ' ', tempat_bersih).strip()

    meeting_id_match = re.search(r'(?im)(?:Meeting\s*ID|ID\s*Rapat|Zoom\s*ID)\s*[:\.]?\s*([0-9\s\-]+)', teks_dokumen)
    if meeting_id_match:
        data_hasil["meeting_id"] = meeting_id_match.group(1).strip()

    passcode_match = re.search(r'(?im)(?:Passcode|Password|Sandi)\s*[:\.]?\s*([a-zA-Z0-9\!\@\#\$\%\^\&\*]+)', teks_dokumen)
    if passcode_match:
        data_hasil["passcode"] = passcode_match.group(1).strip()

    link_match = re.search(r'(?im)(?:Link|Tautan)\s*(?:Zoom|Meeting|Virtual)?\s*[:\.]?\s*([^\n\s]+)', teks_dokumen)
    url_match = re.search(r'(https?://[^\s]+)', teks_dokumen)
    if link_match:
        data_hasil["link_pertemuan"] = link_match.group(1).strip()
    elif url_match:
        data_hasil["link_pertemuan"] = url_match.group(1).strip()

    punya_kredensial_virtual = bool(data_hasil["meeting_id"] or data_hasil["passcode"] or data_hasil["link_pertemuan"])
    teks_keseluruhan = teks_dokumen.lower()
    indikasi_virtual = punya_kredensial_virtual or ("zoom meeting" in teks_keseluruhan) or ("daring" in teks_keseluruhan)

    tempat_text = data_hasil["detail_lokasi"].lower()
    
    kata_kunci_fisik = ["ruang", "gedung", "hotel", "lantai", "lt", "kampus", "aula", "kantor", "jalan", "jl" "Pendopo", "balai", "sekretariat",]
    
    kata_kunci_online = [
        "id rapat", "id", "password", "zoom meeting id", "meeting id", 
        "passcode", "zoom", "daring", "online", "virtual", 
        "tempat masing-masing", "kediaman masing-masing", "hybrid", 
        "link pertemuan", "tautan", "link zoom", "link meeting"
    ]
    
    punya_lokasi_fisik = False
    
    if tempat_text:
        mengandung_fisik = any(k in tempat_text for k in kata_kunci_fisik)
        mengandung_online = any(k in tempat_text for k in kata_kunci_online)
        
        if mengandung_fisik:
            punya_lokasi_fisik = True
        elif not mengandung_online and len(tempat_text) > 5:
            punya_lokasi_fisik = True

    if indikasi_virtual and punya_lokasi_fisik:
        data_hasil["tipe_lokasi"] = "Hybrid"
        
    elif indikasi_virtual and not punya_lokasi_fisik:
        data_hasil["tipe_lokasi"] = "Online"
        
        if any(k in tempat_text for k in kata_kunci_online):
            data_hasil["detail_lokasi"] = ""
            
    elif punya_lokasi_fisik and not indikasi_virtual:
        data_hasil["tipe_lokasi"] = "Offline"
    else:
        data_hasil["tipe_lokasi"] = "Offline"

    return data_hasil