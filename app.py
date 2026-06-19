import streamlit as st
from graph.build_graph import build_graph

st.set_page_config(
    page_title="Fake News Detector ID",
    page_icon="📰",
    layout="centered",
)

# ===== Custom CSS =====
st.markdown("""
<style>
    /* Font & background */
    html, body, [class*="css"] {
        font-family: 'Segoe UI', sans-serif;
    }

    /* Header utama */
    .main-header {
        text-align: center;
        padding: 2rem 0 1rem 0;
    }
    .main-header h1 {
        font-size: 2.4rem;
        font-weight: 800;
        color: #1a1a2e;
        margin-bottom: 0.2rem;
    }
    .main-header p {
        color: #666;
        font-size: 0.95rem;
    }

    /* Badge verdict */
    .verdict-box {
        border-radius: 12px;
        padding: 1.5rem 2rem;
        text-align: center;
        margin: 1.5rem 0;
    }
    .verdict-TRUE    { background: #d4edda; border: 2px solid #28a745; }
    .verdict-FALSE   { background: #f8d7da; border: 2px solid #dc3545; }
    .verdict-MISLEADING { background: #fff3cd; border: 2px solid #ffc107; }
    .verdict-UNVERIFIED { background: #e2e3e5; border: 2px solid #6c757d; }

    .verdict-label {
        font-size: 1rem;
        font-weight: 600;
        color: #444;
        margin-bottom: 0.3rem;
    }
    .verdict-value {
        font-size: 2rem;
        font-weight: 800;
        letter-spacing: 2px;
    }
    .verdict-TRUE    .verdict-value { color: #28a745; }
    .verdict-FALSE   .verdict-value { color: #dc3545; }
    .verdict-MISLEADING .verdict-value { color: #d39e00; }
    .verdict-UNVERIFIED .verdict-value { color: #6c757d; }

    /* Summary box */
    .summary-box {
        background: #f8f9fa;
        border-left: 4px solid #4a90d9;
        border-radius: 6px;
        padding: 1rem 1.2rem;
        color: #333;
        font-size: 0.97rem;
        line-height: 1.6;
        margin-bottom: 1.5rem;
    }

    /* Klaim card */
    .claim-header {
        font-size: 0.85rem;
        font-weight: 700;
        color: #888;
        letter-spacing: 1px;
        text-transform: uppercase;
        margin-bottom: 0.3rem;
    }

    /* Score bar label */
    .score-label {
        display: flex;
        justify-content: space-between;
        font-size: 0.82rem;
        color: #555;
        margin-top: 0.2rem;
    }

    /* Source tag */
    .source-tag-trusted {
        display: inline-block;
        background: #d4edda;
        color: #155724;
        border-radius: 4px;
        padding: 1px 7px;
        font-size: 0.75rem;
        font-weight: 600;
        margin-left: 6px;
    }
    .source-tag-general {
        display: inline-block;
        background: #e2e3e5;
        color: #383d41;
        border-radius: 4px;
        padding: 1px 7px;
        font-size: 0.75rem;
        font-weight: 600;
        margin-left: 6px;
    }

    /* Divider */
    .section-divider {
        border: none;
        border-top: 1px solid #e0e0e0;
        margin: 1.5rem 0;
    }

    /* Footer */
    .footer {
        text-align: center;
        color: #aaa;
        font-size: 0.82rem;
        padding: 1.5rem 0 0.5rem 0;
    }
</style>
""", unsafe_allow_html=True)


# ===== Header =====
st.markdown("""
<div class="main-header">
    <h1>📰 Fake News Detector</h1>
    <p>Verifikasi fakta artikel & klaim berbahasa Indonesia secara otomatis<br>
    menggunakan <strong>LangChain · LangGraph · LangSmith</strong></p>
</div>
""", unsafe_allow_html=True)

st.markdown("<hr class='section-divider'>", unsafe_allow_html=True)


# ===== Input =====
article_text = st.text_area(
    "📝 Masukkan teks artikel atau klaim:",
    height=180,
    placeholder=(
        "Contoh: Vaksin COVID-19 mengandung chip 5G yang dapat melacak "
        "lokasi penerima vaksin secara real-time..."
    ),
)

col1, col2, col3 = st.columns([1, 2, 1])
with col2:
    cek_button = st.button("🔍 Cek Fakta Sekarang", type="primary", use_container_width=True)


# ===== Proses =====
if cek_button:
    if not article_text.strip():
        st.warning("⚠️ Mohon masukkan teks artikel atau klaim terlebih dahulu.")
    else:
        with st.spinner("⏳ Sedang menganalisis... memecah klaim, mencari bukti, dan menilai kebenaran."):
            try:
                graph = build_graph()
                result = graph.invoke({"article_text": article_text})
            except Exception as e:
                st.error(f"❌ Terjadi kesalahan saat memproses: {e}")
                st.stop()

        final         = result.get("final_verdict", {})
        overall       = final.get("overall_verdict", "UNVERIFIED")
        summary       = final.get("summary", "Ringkasan tidak tersedia.")
        claim_scores  = final.get("claim_scores", result.get("claim_scores", {}))

        ICONS = {
            "TRUE":        "✅",
            "FALSE":       "❌",
            "MISLEADING":  "⚠️",
            "UNVERIFIED":  "❓",
        }
        LABELS = {
            "TRUE":        "Informasi ini BENAR",
            "FALSE":       "Informasi ini SALAH / HOAKS",
            "MISLEADING":  "Informasi ini MENYESATKAN",
            "UNVERIFIED":  "Informasi ini BELUM TERVERIFIKASI",
        }

        icon  = ICONS.get(overall, "❓")
        label = LABELS.get(overall, overall)

        # ===== Verdict Box =====
        st.markdown("<hr class='section-divider'>", unsafe_allow_html=True)
        st.markdown(f"""
        <div class="verdict-box verdict-{overall}">
            <div class="verdict-label">Hasil Pemeriksaan Keseluruhan</div>
            <div class="verdict-value">{icon} {overall}</div>
            <div style="color:#555; margin-top:0.4rem; font-size:0.95rem;">{label}</div>
        </div>
        """, unsafe_allow_html=True)

        # ===== Ringkasan =====
        st.markdown("#### 📋 Ringkasan")
        st.markdown(f'<div class="summary-box">{summary}</div>', unsafe_allow_html=True)

        # ===== Detail per Klaim =====
        st.markdown("<hr class='section-divider'>", unsafe_allow_html=True)
        st.markdown("#### 🔎 Detail Pemeriksaan per Klaim")

        if not claim_scores:
            st.info("Tidak ada detail klaim yang tersedia.")
        else:
            for i, (claim, score_data) in enumerate(claim_scores.items(), start=1):
                score       = score_data.get("score", 0)
                verdict     = score_data.get("verdict", "UNVERIFIED")
                explanation = score_data.get("explanation", "Penjelasan tidak tersedia.")
                v_icon      = ICONS.get(verdict, "❓")

                with st.expander(f"Klaim {i} — {v_icon} {verdict}  |  Skor: {score}/100"):

                    # Klaim
                    st.markdown('<div class="claim-header">📌 Klaim</div>', unsafe_allow_html=True)
                    st.markdown(f"> {claim}")

                    st.markdown("")

                    # Skor keyakinan
                    st.markdown('<div class="claim-header">📊 Skor Keyakinan</div>', unsafe_allow_html=True)
                    st.progress(score / 100)
                    st.markdown(
                        f'<div class="score-label"><span>0 — Tidak ada bukti</span>'
                        f'<span><strong>{score}/100</strong></span>'
                        f'<span>100 — Bukti sangat kuat</span></div>',
                        unsafe_allow_html=True,
                    )

                    st.markdown("")

                    # Penjelasan
                    st.markdown('<div class="claim-header">💬 Penjelasan</div>', unsafe_allow_html=True)
                    st.markdown(f'<div class="summary-box">{explanation}</div>', unsafe_allow_html=True)

                    # Sumber
                    evidences = result.get("evidence", {}).get(claim, [])
                    st.markdown('<div class="claim-header">🔗 Sumber Bukti</div>', unsafe_allow_html=True)
                    if evidences:
                        for ev in evidences:
                            tag   = ev.get("source", "general")
                            title = ev.get("title", "Tanpa judul")
                            url   = ev.get("url", "#")
                            badge = (
                                '<span class="source-tag-trusted">✅ Terpercaya</span>'
                                if tag == "trusted"
                                else '<span class="source-tag-general">🌐 Umum</span>'
                            )
                            st.markdown(
                                f'• <a href="{url}" target="_blank">{title}</a> {badge}',
                                unsafe_allow_html=True,
                            )
                    else:
                        st.markdown("*Tidak ditemukan sumber bukti untuk klaim ini.*")

        # ===== Statistik Ringkas =====
        st.markdown("<hr class='section-divider'>", unsafe_allow_html=True)
        st.markdown("#### 📈 Statistik Klaim")

        total       = len(claim_scores)
        count_true  = sum(1 for v in claim_scores.values() if v.get("verdict") == "TRUE")
        count_false = sum(1 for v in claim_scores.values() if v.get("verdict") == "FALSE")
        count_mis   = sum(1 for v in claim_scores.values() if v.get("verdict") == "MISLEADING")
        count_unv   = sum(1 for v in claim_scores.values() if v.get("verdict") == "UNVERIFIED")

        c1, c2, c3, c4 = st.columns(4)
        c1.metric("✅ Benar",            count_true)
        c2.metric("❌ Salah",            count_false)
        c3.metric("⚠️ Menyesatkan",     count_mis)
        c4.metric("❓ Belum Terverif.", count_unv)


# ===== Footer =====
st.markdown("<hr class='section-divider'>", unsafe_allow_html=True)
st.markdown("""
<div class="footer">
    Dibuat untuk UAS Natural Language Processing &nbsp;·&nbsp;
    LangChain &nbsp;·&nbsp; LangGraph &nbsp;·&nbsp; LangSmith
</div>
""", unsafe_allow_html=True)