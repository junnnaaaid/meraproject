import streamlit as st
import pandas as pd
import os
import base64

MPLADS_CSV = "mplads_projects.csv"

def _embed_pdf_bytes(b: bytes, height=500):
    try:
        b64 = base64.b64encode(b).decode("utf-8")
        st.markdown(
            f'<iframe src="data:application/pdf;base64,{b64}" width="100%" height="{height}"></iframe>',
            unsafe_allow_html=True,
        )
    except Exception as e:
        st.warning(f"Preview unavailable: {e}")

def pdf_viewer():
    st.title("📂 PDF Viewer")

    # 1) Ad-hoc upload and preview
    pdf_file = st.file_uploader("Upload a PDF to preview", type=["pdf"])
    if pdf_file is not None:
        st.success(f"Uploaded: {pdf_file.name}")
        _embed_pdf_bytes(pdf_file.getvalue(), height=600)

    st.divider()

    # 2) View saved MPLADS letters from CSV
    st.subheader("Saved MPLADS Letters")
    if os.path.exists(MPLADS_CSV):
        df = pd.read_csv(MPLADS_CSV)
        if df.empty:
            st.info("No saved letters yet.")
        else:
            for _, r in df.iterrows():
                path = str(r.get("Saved Path", ""))
                if path and os.path.exists(path) and path.lower().endswith(".pdf"):
                    st.write(f"**{r.get('Letter File', 'letter.pdf')}** — {r.get('District', '')} {r.get('Other District', '')}")
                    with open(path, "rb") as f:
                        _embed_pdf_bytes(f.read(), height=500)
                    with open(path, "rb") as f:
                        st.download_button("Download", f, file_name=os.path.basename(path))
                    st.divider()
    else:
        st.info("MPLADS CSV not found yet. Save a project first.")
