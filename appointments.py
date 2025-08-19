# appointments.py
import streamlit as st
import pandas as pd
import os
from datetime import datetime, date, time
import io

CSV_PATH = "appointments.csv"

# ---------- Helpers ----------
def _load_appts() -> pd.DataFrame:
    if os.path.exists(CSV_PATH):
        df = pd.read_csv(CSV_PATH)
        # ensure columns
        need = ["ID", "Date", "Start", "End", "Title", "Location", "Details"]
        for c in need:
            if c not in df.columns:
                df[c] = ""
        # types
        df["ID"] = pd.to_numeric(df["ID"], errors="coerce").fillna(0).astype(int)
        return df[need]
    return pd.DataFrame(columns=["ID", "Date", "Start", "End", "Title", "Location", "Details"])

def _save_appts(df: pd.DataFrame):
    df.to_csv(CSV_PATH, index=False)

def _next_id(df: pd.DataFrame) -> int:
    return (df["ID"].max() + 1) if not df.empty else 1

def _to_dt(d: str, t: str) -> datetime:
    # d = "YYYY-MM-DD", t = "HH:MM"
    return datetime.strptime(f"{d} {t}", "%Y-%m-%d %H:%M")

def _build_ics(df: pd.DataFrame) -> bytes:
    # Generates a single .ics file containing all appointments
    lines = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//MP Office//Appointments//EN",
    ]
    now = datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")

    for _, r in df.iterrows():
        try:
            dtstart = _to_dt(str(r["Date"]), str(r["Start"])).strftime("%Y%m%dT%H%M%S")
            dtend   = _to_dt(str(r["Date"]), str(r["End"])).strftime("%Y%m%dT%H%M%S")
        except Exception:
            # skip malformed rows
            continue

        title = str(r.get("Title", "")).replace("\n", " ")
        loc   = str(r.get("Location", "")).replace("\n", " ")
        desc  = str(r.get("Details", "")).replace("\n", " ")

        lines += [
            "BEGIN:VEVENT",
            f"UID:{r['ID']}@mp-office",
            f"DTSTAMP:{now}",
            f"DTSTART:{dtstart}",
            f"DTEND:{dtend}",
            f"SUMMARY:{title}",
            f"LOCATION:{loc}",
            f"DESCRIPTION:{desc}",
            "END:VEVENT",
        ]

    lines += ["END:VCALENDAR"]
    return ("\r\n".join(lines)).encode("utf-8")

def _df_to_calendar_events(df: pd.DataFrame):
    # Convert to events for streamlit-calendar (optional)
    events = []
    for _, r in df.iterrows():
        try:
            start_iso = _to_dt(str(r["Date"]), str(r["Start"])).isoformat()
            end_iso   = _to_dt(str(r["Date"]), str(r["End"])).isoformat()
        except Exception:
            continue
        events.append({
            "title": str(r["Title"]) if pd.notna(r["Title"]) else "",
            "start": start_iso,
            "end": end_iso,
        })
    return events

# ---------- UI ----------
def appointments_section():
    st.title("📅 Appointments")

    df = _load_appts()

    with st.form("add_appt"):
        c1, c2 = st.columns(2)
        with c1:
            appt_date = st.date_input("Date *", value=date.today())
            start_time = st.time_input("Start time *", value=time(10, 0))
            end_time = st.time_input("End time *", value=time(11, 0))
        with c2:
            title = st.text_input("Title *")
            location = st.text_input("Location")
        details = st.text_area("Details")

        submitted = st.form_submit_button("Add Appointment")

    if submitted:
        if not title.strip():
            st.error("Title is required.")
        elif end_time <= start_time:
            st.error("End time must be after start time.")
        else:
            new = {
                "ID": _next_id(df),
                "Date": appt_date.isoformat(),
                "Start": start_time.strftime("%H:%M"),
                "End": end_time.strftime("%H:%M"),
                "Title": title.strip(),
                "Location": location.strip(),
                "Details": details.strip(),
            }
            df = pd.concat([df, pd.DataFrame([new])], ignore_index=True)
            _save_appts(df)
            st.success("✅ Appointment added.")
            st.rerun()

    st.subheader("Upcoming Appointments")
    if df.empty:
        st.info("No appointments yet.")
    else:
        tmp = df.copy()
        # compute start datetime for sorting/filtering
        tmp["__start_dt"] = pd.to_datetime(tmp["Date"] + " " + tmp["Start"], errors="coerce")
        show_past = st.checkbox("Show past appointments", value=False)
        if not show_past:
            tmp = tmp[tmp["__start_dt"] >= pd.Timestamp.now()]

        tmp = tmp.sort_values("__start_dt")
        st.dataframe(tmp[["ID", "Date", "Start", "End", "Title", "Location", "Details"]], use_container_width=True)

        # Delete by ID (simple admin)
        cdel1, cdel2 = st.columns([1, 3])
        with cdel1:
            del_id = st.number_input("Delete by ID", min_value=1, step=1)
        with cdel2:
            if st.button("Delete"):
                if (df["ID"] == del_id).any():
                    df = df[df["ID"] != del_id]
                    _save_appts(df)
                    st.success(f"Deleted appointment #{del_id}.")
                    st.rerun()
                else:
                    st.error("ID not found.")

        # ICS export (all)
        ics_bytes = _build_ics(df)
        st.download_button(
            "📆 Download all appointments (.ics)",
            data=ics_bytes,
            file_name="appointments.ics",
            mime="text/calendar",
        )

    # Optional: visual calendar (month view)
    try:
        from streamlit_calendar import calendar
        st.subheader("Calendar View")
        events = _df_to_calendar_events(_load_appts())
        calendar(events=events, options={"initialView": "dayGridMonth"})
    except Exception:
        st.caption("Tip: For a visual calendar, install:  pip install streamlit-calendar")
