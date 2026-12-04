"""Live simulation companion to the NCISRT 2026 ePoster.
'An AI-Driven Framework for Cross-Modality Motion Correction and Scan
Acceleration in Hybrid PET-MRI Systems' - Simi Paxleal J.
Install dependencies:  pip install -r requirements.txt
Run locally:          streamlit run app.py
Keep batch1.txt, batch2.txt, and other batch*.txt files beside this file.
Select the batches at the bottom of the app and download them together as
one Word document named combined_batches.docx.
"""
from io import BytesIO
from pathlib import Path
import re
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
WORD_MIME_TYPE = (
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
)
def natural_sort_key(filename: str) -> tuple:
    """Sort numbered filenames naturally: batch1, batch2, then batch10."""
    return tuple(
        int(part) if part.isdecimal() else part.casefold()
        for part in re.split(r"(\d+)", filename)
    )
def find_batch_files(directory: Path) -> list[Path]:
    """Find batch*.txt files in one folder, ignoring filename case."""
    return sorted(
        (
            path
            for path in directory.iterdir()
            if path.name.casefold().startswith("batch")
            and path.suffix.casefold() == ".txt"
            and path.is_file()
        ),
        key=lambda path: (natural_sort_key(path.name), path.name),
    )
@st.cache_data(show_spinner=False)
def batch_files_to_word_bytes(batches: tuple[tuple[str, str], ...]) -> bytes:
    """Merge (filename, text) pairs into one in-memory Word document.
    Each source file gets a filename heading and starts on a new page.
    Cache by both filenames and contents, so editing a file refreshes the
    download on the next app rerun.
    """
    if not batches:
        raise ValueError("Select at least one batch file to create a document.")
    document = Document()
    document.core_properties.title = "Combined batch files"
    normal_style = document.styles["Normal"]
    normal_style.font.name = "Calibri"
    normal_style.font.size = Pt(11)
    normal_style.paragraph_format.space_after = Pt(6)
    for section in document.sections:
        section.top_margin = Inches(0.75)
        section.bottom_margin = Inches(0.75)
        section.left_margin = Inches(0.75)
        section.right_margin = Inches(0.75)
    for index, (filename, text) in enumerate(batches):
        heading = document.add_heading(filename, level=1)
        heading.paragraph_format.page_break_before = index > 0
        # Preserve each source file's text, Unicode, and blank lines.
        for line in text.splitlines():
            document.add_paragraph(line)
    buffer = BytesIO()
    document.save(buffer)
    return buffer.getvalue()
def show_word_download() -> None:
    """Let the user choose batches and download them as one Word file."""
    st.divider()
    st.subheader("📄 Download combined references")
    st.caption(
        "Select the batch*.txt files to combine into one Word document. "
        "Files are ordered by batch number (batch2 before batch10), "
        "and each batch starts on a new page."
    )
    try:
        batch_paths = find_batch_files(APP_DIR)
    except OSError as exc:
        st.error(f"Unable to list batch files beside app.py: {exc}")
        return
    if not batch_paths:
        st.warning(
            "No batch*.txt files were found. Put batch1.txt, batch2.txt, "
            "and any other batches in the same folder as app.py, then "
            "rerun the app."
        )
        return
    batch_names = [path.name for path in batch_paths]
    selected_names = st.multiselect(
        "Batch files to include",
        options=batch_names,
        default=batch_names,
        key="word_batch_selection",
        help=(
            "All available batches are selected initially. Remove any files "
            "you do not want. Download order follows batch numbers, not "
            "the order in which you select files."
        ),
    )
    if not selected_names:
        st.info("Select at least one batch file to enable the Word download.")
        return
    selected_set = set(selected_names)
    batches = []
    # Iterate over the naturally sorted paths, not multiselect click order.
    for path in batch_paths:
        if path.name not in selected_set:
            continue
        try:
            # utf-8-sig also accepts UTF-8 files with a byte-order mark.
            text = path.read_text(encoding="utf-8-sig")
        except (OSError, UnicodeError) as exc:
            st.error(
                f"Unable to read {path.name} as UTF-8 text: {exc}. "
                "Fix this file or deselect it before downloading. "
                "No partial document has been generated."
            )
            return
        batches.append((path.name, text))
    try:
        word_bytes = batch_files_to_word_bytes(tuple(batches))
    except ValueError as exc:
        st.error(f"Unable to create the Word document: {exc}")
        return
    file_label = "file" if len(batches) == 1 else "files"
    st.caption(
        f"{len(batches)} {file_label} selected for combined_batches.docx."
    )
    st.download_button(
        label="📥 Download combined Word document",
        data=word_bytes,
        file_name="combined_batches.docx",
        mime=WORD_MIME_TYPE,
        key="download_combined_batches_word",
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
    # Final UI section: select batch files and download them as one DOCX.
    show_word_download()
if __name__ == "__main__":
    main()
