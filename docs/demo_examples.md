# Contoh Kasus untuk Demo Video

Daftar klaim/hoax nyata yang dapat digunakan saat demo, beserta referensi
bantahan dari sumber cek fakta resmi Indonesia.

## 1. Hoax Vaksin dan 5G (verdict: FALSE)
**Klaim:** "Vaksin COVID-19 mengandung chip 5G untuk melacak lokasi penerima."
**Referensi bantahan:** WHO, CDC, dan Mafindo (turnbackhoax.id) telah
membantah klaim ini. Cocok untuk memperlihatkan verdict FALSE dengan skor
sangat rendah.

## 2. Hoax Pengobatan Herbal (verdict: FALSE)
**Klaim:** "Air rebusan daun pepaya dapat menyembuhkan semua jenis kanker
dalam tiga hari."
**Referensi bantahan:** Tidak ada bukti ilmiah yang mendukung. Sering
dibantah oleh institusi kesehatan resmi seperti Kemenkes RI.

## 3. Klaim Hoax Bencana (verdict: FALSE)
**Klaim:** "Gempa Cianjur 2022 disebabkan uji coba senjata nuklir bawah tanah."
**Referensi bantahan:** BMKG dan berbagai lembaga ilmiah telah mengonfirmasi
gempa tersebut adalah gempa tektonik biasa.

## 4. Klaim Menyesatkan (verdict: MISLEADING)
**Klaim:** "Banjir Jakarta disebabkan tanggul Ciliwung sengaja dibuka."
**Catatan:** Cocok untuk memperlihatkan verdict MISLEADING — ada sebagian
fakta benar, tapi konteksnya menyesatkan.

## 5. Klaim Tidak Terverifikasi (verdict: UNVERIFIED)
**Klaim:** "Harga BBM akan naik dua kali lipat bulan depan."
**Catatan:** Tanpa sumber resmi, sistem seharusnya mengembalikan UNVERIFIED.
Bagus untuk menunjukkan conditional edge loop di LangGraph ketika bukti awal
tidak cukup (skor 50-79) dan sistem melakukan retry.

## 6. Fakta yang Benar — sebagai pembanding (verdict: TRUE)
**Klaim:** "Pemerintah Indonesia menetapkan 1 Januari sebagai hari libur nasional."
**Referensi:** Kalender resmi pemerintah Indonesia, dikonfirmasi setiap tahun.

---

**Tips demo:** Gunakan kasus nomor 5 (UNVERIFIED) untuk memperlihatkan loop
retry di LangGraph secara visual. Ketika bukti pertama tidak cukup, sistem
akan otomatis mencari ulang dengan query yang lebih spesifik sebelum
memberikan verdict.