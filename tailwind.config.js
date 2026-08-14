/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    './templates/**/*.html',
    './agenda/templates/**/*.html',
  ],
  theme: {
    extend: {
      fontFamily: {
        sans: ['Inter', 'ui-sans-serif', 'system-ui', '-apple-system', 'BlinkMacSystemFont', 'Segoe UI', 'Roboto', 'sans-serif'],
      },
      colors: {
        // Aksen Soft Green untuk tombol & indikator
        brand: {
          50: '#ecfdf5',
          100: '#d1fae5',
          500: '#10b981', // Warna utama FAB (+ Tambah Surat)
          600: '#059669', // Hover state
          700: '#047857', // Teks indikator H-1
        }
      }
    },
  },
  plugins: [],
}