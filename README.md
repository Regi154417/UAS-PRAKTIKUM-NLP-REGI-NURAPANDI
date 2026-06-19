# 📰 Fake News Detector + Fact Checker (Fokus Indonesia)

Sistem berbasis NLP/LLM untuk mendeteksi dan memverifikasi klaim dalam artikel
atau pesan berantai berbahasa Indonesia, menggunakan **LangChain**, **LangGraph**,
dan **LangSmith**.

---

## 🎯 Fitur Utama

- **Ekstraksi Klaim Otomatis** — memecah teks artikel menjadi klaim-klaim faktual
  yang dapat diverifikasi secara mandiri (LangChain)
- **Pencarian Bukti Dua Tahap** — prioritas pada sumber cek fakta Indonesia
  (Mafindo, Tempo Cek Fakta, Kompas, Liputan6, Tirto, AFP), dengan fallback ke
  pencarian umum jika tidak ada hasil (LangChain Tools + Tavily)
- **Cross-check Berbasis Bukti** — setiap klaim dibandingkan dengan bukti yang
  ditemukan, menghasilkan skor keyakinan 0–100 dan penjelasan dalam Bahasa
  Indonesia (LangChain Chain)
- **Orkestrasi Graf dengan Loop Retry** — jika bukti awal tidak cukup (skor 50–79),
  sistem otomatis mencari ulang dengan query yang lebih spesifik sebelum
  memberikan verdict akhir (LangGraph)
- **Monitoring dan Evaluasi** — seluruh run dicatat secara otomatis, termasuk
  evaluasi konsistensi verdict antar run menggunakan dataset klaim berbahasa
  Indonesia (LangSmith)
- **Antarmuka Web Sederhana** — input teks, tampilkan verdict per klaim beserta
  sumber bukti, progress bar skor keyakinan (Streamlit)

---

## 🧩 Peran Setiap Library

| Library     | Peran dalam Proyek |
|-------------|--------------------|
| **LangChain** | Claim extraction (PromptTemplate + JsonOutputParser), evidence search (TavilySearchResults), cross-check chain, verdict generator, OutputFixingParser sebagai fallback |
| **LangGraph** | Orkestrasi node end-to-end: `extract_claims → search_evidence → cross_check → (conditional) → prepare_retry → search_evidence → aggregate → generate_verdict`, termasuk conditional edge untuk loop retry |
| **LangSmith** | Tracing otomatis setiap run, evaluasi dataset klaim Indonesia (TRUE/FALSE/MISLEADING/UNVERIFIED), perbandingan konsistensi antar eksperimen |

---

## 🗂️ Struktur Proyek

```
fake-news-detector/
├── app.py                          # Entry point Streamlit
├── config.py                       # Konfigurasi LLM, API key, domain terpercaya
├── requirements.txt
├── .env.example
├── .gitignore
│
├── graph/
│   ├── __init__.py
│   ├── state.py                    # Definisi FactCheckState (TypedDict)
│   ├── nodes.py                    # Semua node LangGraph
│   ├── edges.py                    # Conditional edge (route_after_cross_check)
│   └── build_graph.py              # Kompilasi StateGraph
│
├── chains/
│   ├── __init__.py
│   ├── claim_extraction.py         # Chain ekstraksi klaim
│   ├── evidence_search.py          # Wrapper pencarian bukti
│   ├── cross_check.py              # Chain penilaian klaim vs bukti
│   └── verdict_generator.py        # Chain verdict akhir
│
├── tools/
│   ├── __init__.py
│   └── search_tool.py              # Strategi pencarian dua tahap (Tavily)
│
├── prompts/
│   ├── claim_extraction_prompt.py
│   ├── cross_check_prompt.py
│   └── verdict_prompt.py
│
├── evaluation/
│   ├── dataset_id.json             # Dataset evaluasi klaim Indonesia
│   └── run_eval.py                 # Script evaluasi LangSmith
│
├── assets/
│   └── screenshots/
│       ├── input.png
│       └── result.png
│
└── docs/
    └── demo_examples.md            # Contoh kasus untuk demo video
```

---

## ⚙️ Instalasi

### Prasyarat

- Python 3.10 atau lebih baru
- API key dari layanan berikut (semua tersedia gratis):
  - [Groq](https://console.groq.com) — LLM backbone (llama-3.3-70b-versatile)
  - [Tavily](https://tavily.com) — web search tool
  - [LangSmith](https://smith.langchain.com) — monitoring dan evaluasi

### Langkah Instalasi

```bash
# 1. Clone repository
git clone https://github.com/username/fake-news-detector.git
cd fake-news-detector

# 2. Buat virtual environment
python -m venv venv
source venv/bin/activate      # Mac/Linux
venv\Scripts\activate         # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Salin file environment dan isi API key
cp .env.example .env
```

Buka file `.env` dan isi nilai berikut:

```env
LLM_PROVIDER=groq
LLM_MODEL=llama-3.3-70b-versatile
GROQ_API_KEY=isi_dengan_groq_api_key_kamu
TAVILY_API_KEY=isi_dengan_tavily_api_key_kamu
LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=isi_dengan_langsmith_api_key_kamu
LANGCHAIN_PROJECT=fake-news-detector-id
```

```bash
# 5. Jalankan aplikasi
streamlit run app.py
```

---

## ▶️ Cara Menjalankan

1. Pastikan semua API key sudah diisi di file `.env`
2. Jalankan `streamlit run app.py`
3. Buka browser dan akses `http://localhost:8501`
4. Masukkan teks artikel atau klaim pada kolom input
5. Klik tombol **🔍 Cek Fakta** dan tunggu hasil verdict beserta sumber buktinya

---

## 🔄 Alur Kerja Sistem

```
Input Teks Artikel / Klaim
        │
        ▼
┌─────────────────┐
│  extract_claims │  ← LangChain: memecah teks menjadi klaim faktual
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ search_evidence │  ← LangChain Tools + Tavily: cari bukti per klaim
│                 │    (prioritas sumber cek fakta Indonesia)
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  cross_check    │  ← LangChain Chain: bandingkan klaim vs bukti
│                 │    hasilkan skor 0-100 + verdict per klaim
└────────┬────────┘
         │
    ┌────┴────┐
    │ skor    │
    │ 50-79?  │ ← LangGraph Conditional Edge
    └────┬────┘
   Ya    │    Tidak
    ▼    │      ▼
prepare_ │   aggregate
 retry   │      │
    │    │      ▼
    └────┘  generate_verdict  ← LangChain Chain: gabungkan semua klaim
                │               hasilkan verdict keseluruhan artikel
                ▼
           Output Akhir
     (TRUE / FALSE / MISLEADING / UNVERIFIED)
```

---

## 📊 Evaluasi dengan LangSmith

Jalankan evaluasi otomatis menggunakan dataset klaim berbahasa Indonesia:

```bash
python evaluation/run_eval.py
```

Script ini akan:
1. Membuat dataset di LangSmith (jika belum ada) dengan 6 contoh klaim
2. Menjalankan sistem untuk setiap contoh secara otomatis
3. Membandingkan verdict yang dihasilkan dengan label yang sudah ditentukan
4. Menampilkan skor akurasi di terminal dan dashboard LangSmith

Dataset mencakup kasus:

| Klaim | Verdict yang Diharapkan |
|-------|------------------------|
| Vaksin COVID-19 mengandung chip 5G | FALSE |
| 1 Januari adalah hari libur nasional | TRUE |
| Air rebusan daun pepaya menyembuhkan kanker | FALSE |
| Harga BBM naik dua kali lipat bulan depan | UNVERIFIED |
| Gempa Cianjur akibat uji coba senjata nuklir | FALSE |
| Banjir Jakarta karena tanggul sengaja dibuka | MISLEADING |

---

## 🖼️ Screenshot

| Tampilan Input | Hasil Verdict |
|----------------|---------------|
| ![input](assets/screenshots/input.png) | ![result](assets/screenshots/result.png) |

---

## 🌐 Sumber Cek Fakta yang Diprioritaskan

Sistem secara otomatis memprioritaskan pencarian bukti dari sumber-sumber
kredibel di ekosistem cek fakta Indonesia:

| Sumber | Domain |
|--------|--------|
| Mafindo / TurnBackHoax | turnbackhoax.id |
| Mafindo Cek Fakta | cekfakta.com |
| Tempo Cek Fakta | cekfakta.tempo.co |
| Kompas Cek Fakta | www.kompas.com |
| Liputan6 Cek Fakta | www.liputan6.com |
| Tirto | tirto.id |
| AFP Fact Check Indonesia | factcheck.afp.com |
| Antara News | www.antaranews.com |

---

## 📌 Catatan Teknis

- **Model LLM:** `llama-3.3-70b-versatile` via Groq dipilih karena ukurannya
  yang besar membuat instruksi Bahasa Indonesia lebih dipatuhi dibanding model
  8B. Jika kuota habis, gunakan `llama-3.1-70b-versatile` sebagai alternatif.
- **Fallback JSON:** Seluruh chain menggunakan `OutputFixingParser` dari
  LangChain sebagai lapisan kedua jika model menghasilkan output JSON yang
  tidak valid.
- **Retry Logic:** Jika skor keyakinan suatu klaim berada di rentang 50–79
  (bukti tidak cukup), sistem otomatis mencari ulang maksimal 1 kali dengan
  query yang lebih spesifik sebelum memberikan verdict UNVERIFIED.
- **Topik Sensitif:** Seluruh prompt menyertakan instruksi eksplisit agar sistem
  tetap netral dan berbasis bukti saat menangani klaim yang berkaitan dengan
  isu SARA atau politik.

---

## 📋 Lisensi

Proyek ini dibuat untuk memenuhi UAS Natural Language Processing.
Penggunaan untuk keperluan akademis diperbolehkan dengan menyertakan atribusi.

---

<p align="center">
  Dibuat untuk UAS Natural Language Processing &nbsp;·&nbsp;
  LangChain &nbsp;·&nbsp; LangGraph &nbsp;·&nbsp; LangSmith
</p>