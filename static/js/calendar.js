document.addEventListener('alpine:init', () => {
    Alpine.data('calendarApp', (agendasJsonString) => ({
        uploadModalOpen: false,
        viewMode: 'month', 
        currentDate: new Date(), 
        selectedDate: new Date(),
        modalDate: new Date(),
        showModal: false,
        copiedId: null,
        pdfModalOpen: false,
        currentPdfUrl: '',
        editModalOpen: false,
        editData: {},
        deleteModalOpen: false,
        agendaIdToDelete: null,
        
        monthNames: ['Januari', 'Februari', 'Maret', 'April', 'Mei', 'Juni', 'Juli', 'Agustus', 'September', 'Oktober', 'November', 'Desember'],
        
        events: [],

        init() {
            const today = new Date();
            this.currentDate = new Date(today.getFullYear(), today.getMonth(), 1); 
            this.selectedDate = new Date(today.getFullYear(), today.getMonth(), today.getDate());
            
            try {
                // Menerima parameter dari x-data="calendarApp('{{ agendas_json }}')"
                const rawData = JSON.parse(agendasJsonString || '[]');
                
                this.events = rawData.map(e => {
                    if (e.tanggal_acara) {
                        const parts = e.tanggal_acara.split('-');
                        e.tanggal_obj = new Date(parts[0], parts[1] - 1, parts[2]); 
                    }
                    return e;
                });
            } catch (error) {
                console.error("Gagal memproses data agenda:", error);
                this.events = [];
            }

            this.$nextTick(() => {
                if (window.lucide) window.lucide.createIcons();
            });

            this.$watch('viewMode', () => { this.$nextTick(() => window.lucide.createIcons()) });
            this.$watch('showModal', () => { this.$nextTick(() => window.lucide.createIcons()) });
            this.$watch('copiedId', () => { this.$nextTick(() => window.lucide.createIcons()) });
            this.$watch('currentDate', () => { this.$nextTick(() => window.lucide.createIcons()) });
            this.$watch('selectedDate', () => { this.$nextTick(() => window.lucide.createIcons()) });
            this.$watch('editData.tipe_lokasi', () => { this.$nextTick(() => window.lucide.createIcons()) });
        },

        get currentDisplay() {
            if (this.viewMode === 'month') {
                return `${this.monthNames[this.currentDate.getMonth()]} ${this.currentDate.getFullYear()}`;
            }
            return `${this.currentDate.getFullYear()}`;
        },

        prev() {
            if (this.viewMode === 'month') {
                this.currentDate = new Date(this.currentDate.getFullYear(), this.currentDate.getMonth() - 1, 1);
            } else {
                this.currentDate = new Date(this.currentDate.getFullYear() - 1, 0, 1);
            }
        },

        next() {
            if (this.viewMode === 'month') {
                this.currentDate = new Date(this.currentDate.getFullYear(), this.currentDate.getMonth() + 1, 1);
            } else {
                this.currentDate = new Date(this.currentDate.getFullYear() + 1, 0, 1);
            }
        },

        get blankDays() {
            let year = this.currentDate.getFullYear();
            let month = this.currentDate.getMonth();
            let firstDay = new Date(year, month, 1).getDay();
            firstDay = firstDay === 0 ? 6 : firstDay - 1;
            return Array.from({ length: firstDay });
        },

        get monthDays() {
            let year = this.currentDate.getFullYear();
            let month = this.currentDate.getMonth();
            let daysInMonth = new Date(year, month + 1, 0).getDate();
            return Array.from({ length: daysInMonth }, (_, i) => i + 1);
        },

        selectDate(date) {
            this.selectedDate = new Date(this.currentDate.getFullYear(), this.currentDate.getMonth(), date);
        },

        isSelected(date) {
            return this.selectedDate.getDate() === date &&
                   this.selectedDate.getMonth() === this.currentDate.getMonth() &&
                   this.selectedDate.getFullYear() === this.currentDate.getFullYear();
        },

        isToday(date) {
            const today = new Date();
            return today.getDate() === date && 
                   today.getMonth() === this.currentDate.getMonth() && 
                   today.getFullYear() === this.currentDate.getFullYear();
        },

        hasEvent(date) {
            const targetDate = new Date(this.currentDate.getFullYear(), this.currentDate.getMonth(), date);
            return this.getEventsForDateObj(targetDate).length > 0;
        },

        getEventsForDate(dateObj) {
            return this.getEventsForDateObj(dateObj);
        },
        
        getEventsForDateObj(dateObj) {
            if(!dateObj) return [];
            
            // 1. Filter agenda berdasarkan tanggal
            let filteredEvents = this.events.filter(e => {
                if (!e.tanggal_obj) return false;
                return dateObj.getFullYear() === e.tanggal_obj.getFullYear() &&
                       dateObj.getMonth() === e.tanggal_obj.getMonth() &&
                       dateObj.getDate() === e.tanggal_obj.getDate();
            });

            // 2. Urutkan secara kronologis (dari pagi ke sore)
            return filteredEvents.sort((a, b) => {
                let matchA = a.waktu.match(/\d{1,2}[:.]\d{2}/);
                let matchB = b.waktu.match(/\d{1,2}[:.]\d{2}/);
                
                let nilaiA = matchA ? parseInt(matchA[0].replace(/[:.]/g, '')) : 9999;
                let nilaiB = matchB ? parseInt(matchB[0].replace(/[:.]/g, '')) : 9999;
                
                return nilaiA - nilaiB;
            });
        },

        formatDate(date) {
            if(!date) return '';
            return `${date.getDate()} ${this.monthNames[date.getMonth()]} ${date.getFullYear()}`;
        },

        formatDateRange(event) {
            if (!event.tanggal_obj) return '';
            const days = ['Minggu', 'Senin', 'Selasa', 'Rabu', 'Kamis', 'Jumat', 'Sabtu'];
            const startDay = days[event.tanggal_obj.getDay()];
            const startFormatted = `${event.tanggal_obj.getDate()} ${this.monthNames[event.tanggal_obj.getMonth()]} ${event.tanggal_obj.getFullYear()}`;
            
            return `${startDay}, ${startFormatted}`;
        },

        copyAgenda(event) {
            let text = `${this.formatDateRange(event)}\n`;
            text += `* Perihal: ${event.perihal}\n`;
            text += `* Waktu: ${event.waktu}\n`;
            
            // Penyesuaian informasi Salin (Copy) untuk mode Hybrid, Online, Offline
            if (event.tipe_lokasi === 'Online') {
                text += `* Metode: Online / Daring\n`;
                text += `* Tautan: ${event.link_pertemuan || event.detail_lokasi}`;
                if (event.meeting_id) text += `\n* ID Rapat: ${event.meeting_id}`;
                if (event.passcode) text += `\n* Passcode: ${event.passcode}`;
            } else if (event.tipe_lokasi === 'Hybrid') {
                text += `* Metode: Hybrid (Offline & Online)\n`;
                text += `* Tempat: ${event.detail_lokasi}\n`;
                text += `* Tautan: ${event.link_pertemuan || '-'}`;
                if (event.meeting_id) text += `\n* ID Rapat: ${event.meeting_id}`;
                if (event.passcode) text += `\n* Passcode: ${event.passcode}`;
            } else {
                text += `* Tempat: ${event.detail_lokasi}`;
            }
            
            navigator.clipboard.writeText(text).then(() => {
                this.copiedId = event.id;
                setTimeout(() => { this.copiedId = null; }, 2000);
            }).catch(err => {
                console.error('Gagal menyalin text: ', err);
                alert("Gagal menyalin informasi. Sistem atau peramban Anda memblokir fitur ini.");
            });
        },

        get yearMonths() {
            let year = this.currentDate.getFullYear();
            let monthsData = [];
            for (let m = 0; m < 12; m++) {
                let firstDay = new Date(year, m, 1).getDay();
                firstDay = firstDay === 0 ? 6 : firstDay - 1;
                let daysInMonth = new Date(year, m + 1, 0).getDate();
                
                monthsData.push({
                    blanks: Array.from({ length: firstDay }),
                    days: Array.from({ length: daysInMonth }, (_, i) => i + 1)
                });
            }
            return monthsData;
        },

        hasEventYear(date, monthIndex) {
            const targetDate = new Date(this.currentDate.getFullYear(), monthIndex, date);
            return this.getEventsForDateObj(targetDate).length > 0;
        },

        openModal(date, monthIndex) {
            this.modalDate = new Date(this.currentDate.getFullYear(), monthIndex, date);
            this.showModal = true;
        },

        openPdfViewer(pdfPath) {
            if (pdfPath) {
                const cleanPath = pdfPath.startsWith('/') ? pdfPath.substring(1) : pdfPath;
                this.currentPdfUrl = '/media/' + cleanPath;
                
                this.pdfModalOpen = true;
            } else {
                alert('Dokumen pendukung belum tersedia untuk agenda ini.');
            }
        },

        closePdfViewer() {
            this.pdfModalOpen = false;
            setTimeout(() => {
                this.currentPdfUrl = '';
            }, 300);
        },

        tambahKeMemori(agendaBaru) {
            if (agendaBaru.tanggal_acara) {
                const parts = agendaBaru.tanggal_acara.split('-');
                agendaBaru.tanggal_obj = new Date(parts[0], parts[1] - 1, parts[2]); 
            }
            this.events.push(agendaBaru);
            this.currentDate = new Date(agendaBaru.tanggal_obj.getFullYear(), agendaBaru.tanggal_obj.getMonth(), 1);
        },

        hapusAgenda(id) {
            this.agendaIdToDelete = id;
            this.deleteModalOpen = true;
        },

        konfirmasiHapus() {
            if (!this.agendaIdToDelete) return;

            fetch(`/api/hapus-agenda/${this.agendaIdToDelete}/`, {
                method: 'POST',
            })
            .then(response => response.json())
            .then(data => {
                if (data.status === 'success') {
                    this.deleteModalOpen = false;
                    window.dispatchEvent(new CustomEvent('tampilkan-pesan', { detail: 'Agenda berhasil dihapus dari sistem.' }));
                    this.events = this.events.filter(e => e.id !== this.agendaIdToDelete);
                    this.agendaIdToDelete = null; 
                } else {
                    alert('Data tidak dapat dihapus: ' + data.message);
                }
            })
            .catch(err => console.error('Error:', err));
        },
        
        bukaEditModal(event) {
            this.editData = { 
                id: event.id,
                perihal: event.perihal,
                tanggal_acara: event.tanggal_acara, 
                waktu: event.waktu,
                tipe_lokasi: event.tipe_lokasi,
                detail_lokasi: event.detail_lokasi,
                link_pertemuan: event.link_pertemuan || '', // Data tautan masuk ke state edit
                meeting_id: event.meeting_id || '',
                passcode: event.passcode || ''
            };
            this.editModalOpen = true;
        },

        simpanEdit() {
            const formData = new FormData();
            formData.append('perihal', this.editData.perihal);
            formData.append('tanggal_acara', this.editData.tanggal_acara);
            formData.append('waktu', this.editData.waktu);
            formData.append('tipe_lokasi', this.editData.tipe_lokasi);
            formData.append('detail_lokasi', this.editData.detail_lokasi);
            formData.append('link_pertemuan', this.editData.link_pertemuan); // Dikirim ke API
            formData.append('meeting_id', this.editData.meeting_id);
            formData.append('passcode', this.editData.passcode);

            fetch(`/api/edit-agenda/${this.editData.id}/`, {
                method: 'POST',
                body: formData
            })
            .then(response => response.json())
            .then(data => {
                if (data.status === 'success') {
                    this.editModalOpen = false;
                    window.dispatchEvent(new CustomEvent('tampilkan-pesan', { detail: 'Perubahan data agenda berhasil disimpan.' }));
                    
                    const index = this.events.findIndex(e => e.id === this.editData.id);
                    if (index !== -1) {
                        this.events[index].perihal = this.editData.perihal;
                        this.events[index].tanggal_acara = this.editData.tanggal_acara;
                        this.events[index].waktu = this.editData.waktu;
                        this.events[index].tipe_lokasi = this.editData.tipe_lokasi;
                        this.events[index].detail_lokasi = this.editData.detail_lokasi;
                        this.events[index].link_pertemuan = this.editData.link_pertemuan; // Update memori lokal
                        this.events[index].meeting_id = this.editData.meeting_id;
                        this.events[index].passcode = this.editData.passcode;
                        
                        const parts = this.editData.tanggal_acara.split('-');
                        this.events[index].tanggal_obj = new Date(parts[0], parts[1] - 1, parts[2]);
                    }
                } else {
                    alert('Data tidak dapat diperbarui: ' + data.message);
                }
            })
            .catch(err => console.error('Error:', err));
        }
    }));
});