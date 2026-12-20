# Dashboard Toko

Dashboard web untuk memantau penjualan, stok, dan keuangan toko, dengan fitur tanya jawab berbasis AI. Dibuat dengan Python dan Streamlit, membaca data langsung dari Google Sheets.

## Fitur

- **Penjualan**: total penjualan, barang terlaris, omset per barang dan per hari, daftar transaksi.
- **Stok**: jumlah barang, nilai stok, dan peringatan barang yang perlu direstok.
- **Keuangan**: pendapatan, biaya usaha, hasil usaha, dan saldo bank. Transaksi dipisah menjadi pendapatan, biaya usaha, dan non-usaha (pinjaman, modal, aset, prive).
- **Tanya AI**: tanya dalam bahasa sehari-hari, misalnya "barang apa yang paling laku?", dan dijawab dari data penjualan dan stok.

## Teknologi

- Python, Streamlit, Pandas, Altair
- Google Sheets (diterbitkan sebagai CSV) sebagai sumber data
- Google Gemini API untuk fitur Tanya AI
- Streamlit Community Cloud untuk hosting

## Cara kerja

1. Data dicatat di Google Sheets.
2. Aplikasi mengambil data lewat tautan CSV dan membersihkannya (mencari baris judul, memilih kolom, mengubah teks "Rp1.000.000" menjadi angka).
3. Hasilnya ditampilkan sebagai kartu ringkasan, grafik, dan tabel.
4. Data diperbarui otomatis sekitar setiap 5 menit.

## Keamanan

- Aplikasi dibatasi hanya untuk akun yang diizinkan lewat pengaturan Streamlit.
- Tautan data dan API key disimpan di Streamlit Secrets, bukan di kode.
- Repository ini tidak berisi data asli.

## Pengaturan (Secrets)

Aplikasi membutuhkan variabel berikut di Streamlit Secrets (isinya tidak disertakan di repository):

```
URL_PENJUALAN
URL_STOK
URL_KEUANGAN
GEMINI_API_KEY
```

## Yang saya pelajari

Proyek ini dibuat sebagai bagian dari belajar menjadi AI engineer: membersihkan data nyata yang berantakan, membuat dashboard, menjaga keamanan data, dan memanfaatkan model AI lewat API.
