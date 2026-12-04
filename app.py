"""Live simulation companion to the NCISRT 2026 ePoster.
'An AI-Driven Framework for Cross-Modality Motion Correction and Scan
Acceleration in Hybrid PET-MRI Systems' - Simi Paxleal J.
Install dependencies:  pip install -r requirements.txt
Run locally:          streamlit run app.py
Keep batch1.txt in the same folder as this file. The button at the bottom
of the app downloads its contents as a genuine Word document (batch1.docx).
"""
from io import BytesIO
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import streamlit as st
from docx import Document
from docx.shared import Inches, Pt
from matplotlib.patches import Circle, Ellipse
NAVY, PANEL, GRIDC = "#0B1830", "#13233F", "#23415F"
CYAN, AMBER, TEXTC, MUTED = "#35E1FF", "#FFB454", "#EAF2FB", "#A9BDD6"
# Resolve relative to app.py, not the directory from which Streamlit is run.
APP_DIR = Path(__file__).resolve().parent
BATCH_FILE = APP_DIR / "batch1.txt"
WORD_MIME_TYPE = (
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
)
@st.cache_data(show_spinner=False)
def text_to_word_bytes(text: str) -> bytes:
    """Convert UTF-8 text to a real .docx file, entirely in memory."""
    document = Document()
    document.core_properties.title = "batch1"
    normal_style = document.styles["Normal"]
    normal_style.font.name = "Calibri"
    normal_style.font.size = Pt(11)
    normal_style.paragraph_format.space_after = Pt(6)
    for section in document.sections:
        section.top_margin = Inches(0.75)
        section.bottom_margin = Inches(0.75)
        section.left_margin = Inches(0.75)
        section.right_margin = Inches(0.75)
    # Keep the source text, Unicode characters, line order, and blank lines.
    for line in text.splitlines():
        document.add_paragraph(line)
    buffer = BytesIO()
    document.save(buffer)
    return buffer.getvalue()
def show_word_download() -> None:
    """Display the final download section, or an actionable file error."""
    st.divider()
    st.subheader("📄 Download references")
    st.caption("Download the contents of batch1.txt as a Microsoft Word document.")
    try:
        # utf-8-sig also handles UTF-8 text files with a byte-order mark.
        batch_text = BATCH_FILE.read_text(encoding="utf-8-sig")
    except FileNotFoundError:
        st.warning(
            "batch1.txt was not found. Put batch1.txt in the same folder as "
            "app.py, then rerun the app to enable the Word download."
        )
        return
    except (OSError, UnicodeError) as exc:
        st.error(f"Unable to read batch1.txt as UTF-8 text: {exc}")
        return
    st.download_button(
        label="📥 Download batch1.docx",
        data=text_to_word_bytes(batch_text),
        file_name="batch1.docx",
        mime=WORD_MIME_TYPE,
        key="download_batch1_word",
    )
def main() -> None:
    st.set_page_config(
        page_title="AI PET-MRI Motion Correction",
        page_icon="🧠",
        layout="wide",
    )
    st.markdown(
        f"""
<style>
  .stApp, [data-testid="stAppViewContainer"] {{ background-color: {NAVY} !important; }}
  [data-testid="stSidebar"] {{ background-color: {PANEL} !important; border-right: 1px solid {GRIDC}; }}
  h1, h2, h3 {{ color: {TEXTC} !important; }}
  p, span, label, .stCaption {{ color: {MUTED} !important; }}
  [data-testid="stMetricValue"] {{ color: {CYAN} !important; }}
  [data-testid="stMetricLabel"] {{ color: {MUTED} !important; }}
</style>""",
        unsafe_allow_html=True,
    )
    st.markdown("## 🧠 Dual-Stream CNN · Live Motion-Correction Simulation")
    st.caption(
        "Companion demo · NCISRT 2026 ePoster — An AI-Driven Framework for "
        "Cross-Modality Motion Correction and Scan Acceleration in Hybrid "
        "PET-MRI Systems · Simi Paxleal J."
    )
    with st.sidebar:
        st.header("Patient & protocol")
        resp = st.slider("Respiratory rate (breaths/min)", 8, 24, 14)
        drift = st.slider("Baseline drift (mm/min)", 0.05, 0.30, 0.15, 0.01)
        micro = st.slider("Micro-movement noise σ (mm)", 0.00, 0.20, 0.05, 0.01)
        R = st.slider("Stream-1 · k-space acceleration (×)", 2, 8, 4)
        lock = st.toggle("Stream-2 · AI motion lock", value=True)
        st.divider()
        t_now = st.slider("Scan clock (min)", 0.0, 30.0, 20.0, 0.5)
    t = np.linspace(0, 30, 1200)
    rng = np.random.default_rng(11)
    breath = (0.10 + 0.012 * t) * np.sin(2 * np.pi * (resp / 60.0) * t)
    noise = np.convolve(
        rng.normal(0, micro, t.size), np.ones(15) / 15, mode="same"
    )
    unc = np.clip(drift * t + breath + noise, 0, None)
    resid = np.clip(
        np.abs(
            0.16
            + 0.10 * np.sin(2 * np.pi * (resp / 60.0) * t)
            + rng.normal(0, 0.04, t.size)
        ),
        0.03,
        0.5,
    )
    shown = resid if lock else unc
    mri_frac = 0.45
    saved = min(40.0, 100 * mri_frac * (1 - 1 / R) + (4.0 if lock else 0.0))
    cnr = (10 + 3 * np.log(R)) if lock else (3 + 1.5 * np.log(R))
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Scan time saved", f"{saved:.0f}%")
    c2.metric("Peak uncorrected drift", f"{float(unc.max()):.1f} mm")
    c3.metric("Residual (AI lock)", f"≤ {float(resid.max()):.2f} mm" if lock else "OFF")
    c4.metric("CNR gain", f"+{cnr:.0f}%")
    colA, colB = st.columns([3, 2])
    with colA:
        fig, ax = plt.subplots(figsize=(7.2, 3.6), dpi=140)
        fig.patch.set_facecolor(PANEL)
        ax.set_facecolor(PANEL)
        ax.axhspan(0, 0.5, color=CYAN, alpha=0.12)
        ax.plot(
            t, unc, color=AMBER, lw=2, ls=(0, (5, 3)), label="Uncorrected drift"
        )
        ax.plot(
            t, shown, color=CYAN, lw=2,
            label="AI motion-locked" if lock else "AI lock OFF",
        )
        ax.axvline(t_now, color=TEXTC, ls=":", lw=1.2)
        ax.set_xlim(0, 30)
        ax.set_ylim(-0.3, 5.4)
        ax.set_xlabel("scan time (min)", color=MUTED)
        ax.set_ylabel("residual drift (mm)", color=MUTED)
        ax.tick_params(colors=MUTED)
        for spine in ax.spines.values():
            spine.set_color(GRIDC)
        ax.legend(frameon=False, labelcolor=TEXTC, loc="upper left")
        st.pyplot(fig)
        plt.close(fig)
    with colB:
        off = float(np.interp(t_now, t, unc))
        d = np.clip(off * 0.5, -2.2, 2.2)
        fig2, ax2 = plt.subplots(figsize=(3.9, 3.6), dpi=140)
        fig2.patch.set_facecolor(PANEL)
        ax2.set_facecolor(PANEL)
        ax2.set_xlim(-8, 8)
        ax2.set_ylim(-3.1, 3.1)
        ax2.set_aspect("equal")
        ax2.axis("off")
        ax2.add_patch(Ellipse((-4.4, 0), 3.4, 4.6, fill=False, ec=CYAN, lw=2))
        ax2.add_patch(Circle((-4.4 + d, 0.9), 0.75, color=AMBER, alpha=0.9))
        ax2.annotate(
            "",
            xy=(-4.4 + d, 0.25),
            xytext=(-4.4, 0.25),
            arrowprops=dict(arrowstyle="<->", color=AMBER, lw=1.5),
        )
        ax2.text(
            -4.4, -2.7, "uncorrected · PET–MRI offset",
            color=MUTED, fontsize=8, ha="center",
        )
        ax2.add_patch(Ellipse((4.4, 0), 3.4, 4.6, fill=False, ec=CYAN, lw=2))
        ax2.add_patch(Circle((4.4, 0.55), 0.75, color=AMBER, alpha=0.9))
        ax2.text(
            4.4, -2.7, "AI-locked · ≤ 0.5 mm",
            color=CYAN, fontsize=8, ha="center",
        )
        st.pyplot(fig2)
        plt.close(fig2)
    with st.expander("🔬 How the dual-stream CNN works"):
        st.markdown(
            f"**Stream 1 — DLR k-space reconstruction.** Full-resolution MRI is "
            f"reconstructed from heavily under-sampled k-space (the ×{R} slider), "
            "shortening the MR portion of the hybrid acquisition.\n\n"
            "**Stream 2 — 6-DoF co-registration.** Ultra-fast MR navigator sequences "
            "track respiration and micro-movement; a rigid 6-DoF transform plus a "
            "non-rigid deformation field is inverted and applied to PET sinogram "
            "data in real time, holding voxel-to-voxel alignment for the whole scan.\n\n"
            "Both run **inside the acquisition pipeline** — no gating hardware, "
            "no breath-hold protocols, no manual post-processing."
        )
    with st.expander("📐 Reading the numbers (honesty box)"):
        st.markdown(
            "- **Scan-time saved** — illustrative model: ~45% of a hybrid slot is "
            "MR time; ×R under-sampling removes (1 − 1/R) of it, plus a small "
            "respiratory-efficiency term when the lock is on. Capped at the "
            "poster's 'up to 40%'.\n"
            "- **Residual drift** — simulation of the corrected error band "
            "(≤ 0.5 mm). The poster's fixed example peaks at ≈ 4.5 mm uncorrected.\n"
            "- **CNR gain** — from DLR denoising plus motion-lock (signal stops "
            "smearing across misaligned voxels).\n\n"
            "**This is a conceptual framework demonstrated on visual simulation "
            "models — not clinical data.** Validation roadmap: motion-simulated "
            "phantoms → retrospective paired PET-MRI → prospective studies."
        )
    st.caption(
        "Conceptual framework · visual simulation models, not clinical data · "
        "Companion to the NCISRT 2026 ePoster · Simi Paxleal J. · "
        "Dr. Jeyasekharan Medical Trust College of Allied Health Sciences, Nagercoil"
    )
    # Final UI element: a one-click Word download of batch1.txt.
    show_word_download()
if __name__ == "__main__":
    main()
