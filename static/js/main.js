// static/js/main.js
document.addEventListener('alpine:init', () => {
    Alpine.data('globalApp', () => ({
        sidebarOpen: false, 
        uploadModalOpen: false,
        toastOpen: false,
        toastMessage: '',
        toastTimeout: null,
        pageReady: false,
        
        initApp() {
            // Memberikan sedikit delay agar transisi masuk halaman (fade-in & slide-up) terlihat mulus
            setTimeout(() => this.pageReady = true, 50);
            
            // Menangani tombol back/forward di browser agar memuat ulang halaman
            window.addEventListener('popstate', () => {
                window.location.reload();
            });
        },
        
        async pindahHalaman(e, url) {
            // Jika user menahan tombol modifier (Ctrl, Meta, Shift) atau klik kanan/tengah, 
            // biarkan browser menangani link secara default (misal: buka tab baru)
            if (e.ctrlKey || e.metaKey || e.shiftKey || e.button !== 0) return;
            
            e.preventDefault(); 
            
            // Cegah pemuatan ulang jika user mengklik link halaman yang sedang aktif
            if (window.location.pathname === new URL(url, window.location.origin).pathname) return;

            // Trigger animasi keluar (fade-out & slide-down)
            this.pageReady = false;

            try {
                const response = await fetch(url);
                const html = await response.text();
                const parser = new DOMParser();
                const doc = parser.parseFromString(html, 'text/html');

                // Beri waktu animasi keluar selesai (250ms), lalu timpa DOM
                setTimeout(() => {
                    // Update Navigasi (terutama untuk status "active" menu)
                    const oldNav = document.querySelector('nav');
                    const newNav = doc.querySelector('nav');
                    if(oldNav && newNav) oldNav.innerHTML = newNav.innerHTML;

                    // Update Konten Utama
                    const oldMain = document.querySelector('main');
                    const newMain = doc.querySelector('main');

                    // Pindahkan script yang ada di main baru agar tereksekusi
                    const scripts = newMain.querySelectorAll('script');
                    scripts.forEach(s => {
                        const newScript = document.createElement('script');
                        if (s.src) {
                            newScript.src = s.src;
                            document.head.appendChild(newScript);
                        } else {
                            newScript.text = s.innerHTML;
                            document.body.appendChild(newScript).parentNode.removeChild(newScript);
                        }
                        s.remove();
                    });

                    // Timpa HTML di dalam main
                    oldMain.innerHTML = newMain.innerHTML;
                    
                    // Update URL di address bar tanpa reload
                    window.history.pushState({}, '', url);
                    
                    // Update Title halaman
                    document.title = doc.title;

                    // Trigger animasi masuk (fade-in & slide-up)
                    this.pageReady = true;
                    
                    // Inisialisasi ulang icon Lucide di halaman yang baru dimuat
                    this.$nextTick(() => {
                        if (window.lucide) window.lucide.createIcons();
                    });
                }, 250);

            } catch (error) {
                // Jika fetch gagal (misal: koneksi putus atau server error), 
                // lakukan fallback ke navigasi normal browser
                window.location.href = url;
            }
        },
        
        showToast(message) {
            this.toastMessage = message;
            this.toastOpen = true;
            
            // Reset timer jika ada notifikasi baru masuk sebelum yang lama hilang
            clearTimeout(this.toastTimeout);
            
            // Hilangkan notifikasi secara otomatis setelah 15 detik
            this.toastTimeout = setTimeout(() => {
                this.toastOpen = false;
            }, 15000);
        }
    }));
});