import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import os

def analytics():
    st.title("📊 Analytics")

    # Cases by Status
    if os.path.exists("cases.csv"):
        cases = pd.read_csv("cases.csv")
        if not cases.empty and "Status" in cases.columns:
            st.subheader("Cases — Status Distribution")
            counts = cases["Status"].value_counts().sort_index()
            fig, ax = plt.subplots()
            counts.plot(kind="bar", ax=ax)
            ax.set_xlabel("Status"); ax.set_ylabel("Count")
            st.pyplot(fig)
        else:
            st.info("No cases or no Status column yet.")
    else:
        st.info("No cases.csv yet.")

    st.divider()

    # MPLADS — Amount by District
    if os.path.exists("mplads_projects.csv"):
        mp = pd.read_csv("mplads_projects.csv")
        if not mp.empty:
            st.subheader("MPLADS — Total Amount by District")
            # use Other District when Out of Constituency
            mp["District Label"] = mp.apply(
                lambda r: r["Other District"] if r["District"] == "Out of Constituency" and isinstance(r["Other District"], str) and r["Other District"].strip() else r["District"],
                axis=1
            )
            sums = mp.groupby("District Label")["Amount"].sum().sort_values(ascending=False)
            fig2, ax2 = plt.subplots()
            sums.plot(kind="bar", ax=ax2)
            ax2.set_xlabel("District"); ax2.set_ylabel("Total Amount (₹)")
            st.pyplot(fig2)
        else:
            st.info("No MPLADS rows yet.")
    else:
        st.info("No mplads_projects.csv yet.")
