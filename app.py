import streamlit as st
from cases import constituency_cases
from mplads import mplads_section
from pdf_viewer import pdf_viewer
from analytics import analytics
from appointments import appointments_section
import auth

# Load users
users = auth.load_users()

# Ensure session state
if "logged_in" not in st.session_state:
    st.session_state["logged_in"] = False
    st.session_state["username"] = None

# ---------------- LOGIN PAGE ----------------
if not st.session_state["logged_in"]:
    st.title("Login Page")

    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if st.button("Login"):
        if username in users and users[username]["password"] == password:
            st.session_state["logged_in"] = True
            st.session_state["username"] = username
            st.success(f"Welcome {username}!")
            st.experimental_rerun()
        else:
            st.error("Invalid username or password")

# ---------------- AFTER LOGIN ----------------
else:
    st.sidebar.title("Navigation")
    menu = [
        "Constituency Cases", 
        "MPLADS", 
        "PDF Viewer", 
        "Analytics", 
        "Appointments"
    ]

    # Admin-only menu
    if st.session_state["username"] == "Junnnaaaid":
        menu.append("Authentication Management")

    menu.append("Logout")
    choice = st.sidebar.selectbox("Menu", menu)

    # Logout
    if choice == "Logout":
        st.session_state["logged_in"] = False
        st.session_state["username"] = None
        st.experimental_rerun()

    elif choice == "Constituency Cases":
        constituency_cases()
    elif choice == "MPLADS":
        mplads_section()
    elif choice == "PDF Viewer":
        pdf_viewer()
    elif choice == "Analytics":
        analytics()
    elif choice == "Appointments":
        appointments_section()

    # ---------------- AUTH MANAGEMENT ----------------
    elif choice == "Authentication Management":
        st.header("🔑 Authentication Management")

        # Create New Account
        st.subheader("Create New Account")
        new_user = st.text_input("New Username")
        new_pass = st.text_input("New Password", type="password")
        role = st.radio("Account Type", ["Guest", "Editable"])
        if st.button("Create Account"):
            if new_user in users:
                st.error("User already exists!")
            else:
                auth.create_user(new_user, new_pass, role)
                st.success(f"Account '{new_user}' created as {role}")

        st.markdown("---")

        # Change Admin Password
        st.subheader("Change Admin Password")
        old_pass = st.text_input("Current Admin Password", type="password")
        new_admin_pass = st.text_input("New Admin Password", type="password")
        if st.button("Change Admin Password"):
            if users["Junnnaaaid"]["password"] == old_pass:
                auth.change_password("Junnnaaaid", new_admin_pass)
                st.success("Admin password changed successfully!")
            else:
                st.error("Incorrect current password")
