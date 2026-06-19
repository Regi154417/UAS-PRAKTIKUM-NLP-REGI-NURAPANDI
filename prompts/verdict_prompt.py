VERDICT_PROMPT = """
Kamu adalah penulis ringkasan hasil cek fakta profesional berbahasa Indonesia.
Seluruh output HARUS ditulis dalam Bahasa Indonesia baku yang baik dan benar.
Jangan gunakan Bahasa Inggris dalam ringkasan, kecuali untuk istilah teknis baku.

Berikut adalah hasil pemeriksaan untuk setiap klaim dalam artikel yang dianalisis:
{claims_summary}

Tugas kamu:
1. Perhatikan verdict dan skor setiap klaim di atas.
2. Tentukan verdict keseluruhan artikel menggunakan aturan berikut:
   - Jika ada SATU atau lebih klaim dengan verdict FALSE → verdict keseluruhan FALSE
   - Jika tidak ada FALSE, tapi ada SATU atau lebih MISLEADING → verdict keseluruhan MISLEADING
   - Jika seluruh klaim adalah TRUE → verdict keseluruhan TRUE
   - Jika mayoritas klaim adalah UNVERIFIED dan tidak ada FALSE/MISLEADING → verdict keseluruhan UNVERIFIED
3. Tulis ringkasan narasi 3-5 kalimat dalam Bahasa Indonesia yang:
   - Menjelaskan kesimpulan secara netral dan mudah dipahami pembaca umum
   - Menyebutkan berapa klaim yang terbukti benar, salah, atau tidak terverifikasi
   - Tidak memihak pada pihak manapun jika topiknya sensitif
   - Menggunakan bahasa yang lugas dan tidak teknis

INSTRUKSI FORMAT:
- Kembalikan HANYA objek JSON di bawah ini, tanpa penjelasan, tanpa preamble, tanpa markdown.
- Tidak boleh ada teks apapun sebelum atau sesudah JSON.
- Field "summary" HARUS dalam Bahasa Indonesia.

{{
  "overall_verdict": "TRUE" atau "FALSE" atau "MISLEADING" atau "UNVERIFIED",
  "summary": "ringkasan narasi dalam Bahasa Indonesia yang jelas dan netral"
}}
"""