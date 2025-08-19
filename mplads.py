import streamlit as st
import pandas as pd
import os
from datetime import datetime

CSV_PATH = "mplads_projects.csv"
UPLOAD_DIR = os.path.join("uploads", "mplads")
os.makedirs(UPLOAD_DIR, exist_ok=True)

DISTRICTS = ["Srinagar", "Budgam", "Ganderbal", "Shopian", "Pulwama", "Out of Constituency"]

def _load_projects():
    if os.path.exists(CSV_PATH):
        return pd.read_csv(CSV_PATH)
    return pd.DataFrame(columns=["District", "Other District", "Amount", "Description", "Letter File", "Saved Path", "Created At"])

def _save_projects(df: pd.DataFrame):
    df.to_csv(CSV_PATH, index=False)

def mplads_section():
    st.title("🏗️ MPLADS")

    df = _load_projects()
    with st.form("mplads_form"):
        district = st.selectbox("District *", DISTRICTS)
        other_district = ""
        if district == "Out of Constituency":
            other_district = st.text_input("Please mention District *")

        amount = st.number_input("Amount (₹) *", min_value=0, step=1000)
        description = st.text_area("Description of Work *")
        letter = st.file_uploader("Letter of Authorization (PDF/Image) *", type=["pdf", "jpg", "jpeg", "png"])

        submit = st.form_submit_button("Save Project")

    if submit:
        ok = True
        if district == "Out of Constituency" and not other_district.strip():
            st.error("Please mention the district.")
            ok = False
        if amount <= 0:
            st.error("Amount must be greater than 0.")
            ok = False
        if not description.strip():
            st.error("Description is required.")
            ok = False
        if letter is None:
            st.error("Letter of Authorization is required.")
            ok = False

        if ok:
            ts = int(datetime.utcnow().timestamp())
            safe_name = f"mplads_{ts}_{letter.name}"
            save_path = os.path.join(UPLOAD_DIR, safe_name)
            with open(save_path, "wb") as f:
                f.write(letter.getvalue())

            row = {
                "District": district,
                "Other District": other_district if district == "Out of Constituency" else "",
                "Amount": amount,
                "Description": description.strip(),
                "Letter File": letter.name,
                "Saved Path": save_path,
                "Created At": datetime.utcnow().isoformat(timespec="seconds"),
            }
            df = pd.concat([df, pd.DataFrame([row])], ignore_index=True)
            _save_projects(df)
            st.success("✅ MPLADS project saved!")

    if not df.empty:
        st.subheader("📋 All MPLADS Projects")
        st.dataframe(df[["District", "Other District", "Amount", "Description", "Letter File", "Created At"]],
                     use_container_width=True)

        # Quick download of the CSV
        st.download_button("⬇️ Download MPLADS CSV", data=df.to_csv(index=False), file_name="mplads_projects.csv", mime="text/csv")
