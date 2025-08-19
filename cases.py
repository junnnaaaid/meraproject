import streamlit as st
import pandas as pd
import os

CSV_PATH = "cases.csv"

def _load_cases():
    if os.path.exists(CSV_PATH):
        return pd.read_csv(CSV_PATH)
    return pd.DataFrame(columns=["Case ID", "Name", "Description", "Status"])

def _save_cases(df: pd.DataFrame):
    df.to_csv(CSV_PATH, index=False)

def constituency_cases():
    st.title("📂 Digital Archive of Constituency Cases")
    df = _load_cases()

    with st.form("add_case"):
        st.subheader("➕ Add New Case")
        case_id = st.text_input("Case ID")
        name = st.text_input("Name")
        description = st.text_area("Description")
        status = st.selectbox("Status", ["Pending", "In Progress", "Resolved"])
        submit = st.form_submit_button("Add Case")

    if submit:
        if case_id and name and description:
            new_case = {"Case ID": case_id, "Name": name, "Description": description, "Status": status}
            df = pd.concat([df, pd.DataFrame([new_case])], ignore_index=True)
            _save_cases(df)
            st.success("✅ Case added!")
        else:
            st.error("⚠️ All fields are required!")

    if not df.empty:
        st.subheader("📋 All Cases")
        st.dataframe(df, use_container_width=True)

    # Optional: allow uploading a CSV to replace current list
    up = st.file_uploader("Upload Cases CSV (optional)", type=["csv"])
    if up is not None:
        try:
            new_df = pd.read_csv(up)
            _save_cases(new_df)
            st.success("✅ Cases CSV replaced from upload.")
        except Exception as e:
            st.error(f"Upload failed: {e}")
