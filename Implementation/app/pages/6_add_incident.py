"""Add Incident - end-to-end secure incident entry (prototype).

Login (RBAC + attempt limiting + audit) -> single-entry validated form OR CSV
batch import (allow-lists, date checks, sanitization) -> parameterized
SQLite insert -> user-entered records displayed separately from public VPD
data. The audit trail itself is shown on the administrator-only Security
Activity page.
"""
import html
from datetime import date

import streamlit as st

from app.utils import db
from app.utils.auth import (
    authenticate,
    create_session,
    has_permission,
    is_locked_out,
    is_session_valid,
    log_audit,
    record_failed_attempt,
    refresh_session,
    reset_attempts,
)
from app.utils.batch_import import (
    MAX_FILE_CHARS,
    TEMPLATE_CSV,
    import_batch,
    parse_batch_csv,
)
from app.utils.validation import (
    ALLOWED_CRIME_TYPES,
    ALLOWED_NEIGHBOURHOODS,
    validate_date,
    validate_incident_record,
    validate_location,
    validate_notes,
)

CRIME_COLORS = {
    "Break and Enter Commercial": "#ef6c00",
    "Break and Enter Residential/Other": "#e65100",
    "Homicide": "#b71c1c",
    "Mischief": "#6a1b9a",
    "Offence Against a Person": "#c62828",
    "Other Theft": "#1565c0",
    "Theft from Vehicle": "#0d47a1",
    "Theft of Bicycle": "#0277bd",
    "Theft of Vehicle": "#00695c",
    "Vehicle Collision or Pedestrian Struck (with Fatality)": "#7b1fa2",
    "Vehicle Collision or Pedestrian Struck (with Injury)": "#8e24aa",
}


def _esc(value) -> str:
    return html.escape(str(value))


def _ok(text: str) -> None:
    st.markdown(
        f"<span style='color:#2e7d32;font-size:0.85rem'>\u2713 {_esc(text)}</span>",
        unsafe_allow_html=True,
    )


def _err(text: str) -> None:
    st.markdown(
        f"<span style='color:#c62828;font-size:0.85rem'>\u2717 {_esc(text)}</span>",
        unsafe_allow_html=True,
    )


def _hint(text: str) -> None:
    st.markdown(
        f"<span style='color:#9e9e9e;font-size:0.85rem'>{_esc(text)}</span>",
        unsafe_allow_html=True,
    )


def _record_card(rec: dict) -> str:
    color = CRIME_COLORS.get(rec["crime_type"], "#37474f")
    hour_str = f"{rec['hour']:02d}:00" if rec["hour"] is not None else "time not recorded"
    card = (
        "<div style='border-left:4px solid " + color + "; padding:8px 14px; "
        "margin:8px 0; border-radius:6px; background:#fafafa;'>"
        "<div style='font-weight:600;color:" + color + "'>" + _esc(rec["crime_type"]) + "</div>"
        "<div style='color:#333'>" + _esc(rec["neighbourhood"]) + " &middot; "
        + _esc(rec["incident_date"]) + " &middot; " + hour_str + "</div>"
        "<div style='color:#555'>" + _esc(rec.get("location") or "") + "</div>"
    )
    if rec.get("notes"):
        card += (
            "<div style='color:#777;font-style:italic'>&ldquo;" + _esc(rec["notes"]) + "&rdquo;</div>"
        )
    card += (
        "<div style='color:#999;font-size:0.82rem'>added by " + _esc(rec["created_by"])
        + " &middot; " + _esc(rec["created_at"]) + "</div></div>"
    )
    return card


st.title("Add Incident")
st.markdown(
    "Report a new incident - one at a time or as a CSV batch. Entries are "
    "validated, sanitized, and stored securely in a separate table (never "
    "mixed into the public VPD data silently)."
)

if "user" not in st.session_state:
    st.session_state.user = None


def do_logout() -> None:
    if st.session_state.user is not None:
        log_audit(st.session_state.user["username"], "logout", "web logout")
    st.session_state.user = None
    st.rerun()


# ------------------------------------------------------------------- login
if st.session_state.user is None:
    st.markdown("### Login")
    st.caption("Demo users: `admin` / `analyst` / `entry` (see Security page for demo passwords)")
    with st.form("login_form"):
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Log in")
    if submitted:
        username = username.strip().lower()
        if is_locked_out(username):
            st.error("Too many failed attempts. Account locked for 60 seconds.")
        else:
            user = authenticate(username, password)
            if user is None:
                log_audit(username or "unknown", "login_failure", "invalid credentials")
                locked = record_failed_attempt(username)
                message = "Invalid username or password."
                if locked:
                    message += " Account locked for 60 seconds."
                st.error(message)
            else:
                reset_attempts(username)
                log_audit(username, "login_success", "web login")
                st.session_state.user = create_session(user)
                st.rerun()
    st.stop()

# -------------------------------------------------------------- logged in
user = st.session_state.user
if not is_session_valid(user):
    st.session_state.user = None
    st.warning("Your session has expired. Please log in again.")
    st.stop()

refresh_session(user)

if st.button("Log out"):
    do_logout()

if has_permission(user, "view_audit"):
    st.info(
        "You are signed in as **Administrator** — you can add incidents, see "
        "every record, and view the Security Activity dashboard."
    )
elif has_permission(user, "view_all"):
    st.info(
        "You are signed in as **Analyst** — you can add incidents and see all "
        "entered records, but not the Security Activity dashboard."
    )
else:
    st.info(
        "You are signed in as **Data Entry** — you can add incidents but will "
        "only see the records you entered yourself."
    )

tab_new, tab_batch, tab_entries = st.tabs(
    ["New Incident", "Batch Import", "Prototype Entries"]
)

# ------------------------------------------------------------- new incident
with tab_new:
    st.markdown("### Report an incident")
    col_a, col_b = st.columns(2)

    with col_a:
        crime_type = st.selectbox(
            "Crime type",
            sorted(ALLOWED_CRIME_TYPES),
            index=None,
            placeholder="Select a crime type...",
        )
        if crime_type:
            _ok("Recognized crime type")
        else:
            _hint("Required")

        neighbourhood = st.selectbox(
            "Neighbourhood",
            sorted(ALLOWED_NEIGHBOURHOODS),
            index=None,
            placeholder="Select a neighbourhood...",
        )
        if neighbourhood:
            _ok("Recognized neighbourhood")
        else:
            _hint("Required")

        incident_date = st.date_input(
            "Incident date",
            min_value=date(2003, 1, 1),
            max_value=date.today(),
        )
        date_error = validate_date(incident_date)
        if date_error:
            _err(date_error)
        else:
            _ok("Valid date")

    with col_b:
        hour = st.selectbox(
            "Hour of day",
            ["Not recorded"] + list(range(24)),
            index=0,
            format_func=lambda h: "Not recorded" if h == "Not recorded" else f"{h:02d}:00",
        )
        if hour == "Not recorded":
            _hint("Optional — leave as 'Not recorded' if unknown")

        location = st.text_input(
            "Location (hundred block or general area)",
            max_chars=100,
        )
        loc_error, _ = validate_location(location or "")
        if location and not loc_error:
            _ok("Looks good")
        elif location:
            _err(loc_error)
        else:
            _hint("Required — e.g. '1200 block Granville St'")

        notes = st.text_area("Notes (optional)", max_chars=200)
        st.caption(f"{len(notes)}/200 characters")

    st.markdown("### Live preview")
    color = CRIME_COLORS.get(crime_type or "", "#bdbdbd")
    preview = (
        "<div style='border-left:4px solid " + color + "; padding:10px 16px; "
        "margin:6px 0; border-radius:6px; background:#fafafa;'>"
        "<div style='font-weight:600;color:" + color + "'>"
        + (crime_type or "<span style='color:#9e9e9e'>Crime type not selected</span>")
        + "</div>"
        "<div style='color:#333'>"
        + (neighbourhood or "<span style='color:#9e9e9e'>Neighbourhood not selected</span>")
        + " &middot; " + incident_date.isoformat()
        + " &middot; " + ("Not recorded" if hour == "Not recorded" else f"{hour:02d}:00")
        + "</div>"
        "<div style='color:#555'>"
        + (location or "<span style='color:#9e9e9e'>No location yet</span>")
        + "</div>"
        + "</div>"
    )
    st.markdown(preview, unsafe_allow_html=True)

    if st.button("Submit incident", type="primary"):
        record = {
            "crime_type": crime_type or "",
            "incident_date": incident_date,
            "neighbourhood": neighbourhood or "",
            "hour": None if hour == "Not recorded" else int(hour),
            "location": location or "",
            "notes": notes or "",
        }
        is_valid, errors = validate_incident_record(record)
        if not is_valid:
            for field, message in errors.items():
                st.error(f"{field}: {message}")
        else:
            record["notes"] = validate_notes(record["notes"])
            new_id = db.insert_incident(record, user["username"], user["role"])
            log_audit(
                user["username"],
                "incident_added",
                f"id={new_id} type={record['crime_type']}",
            )
            st.toast("Incident saved")
            st.success(
                f"Incident saved (id {new_id}). It appears in the Prototype "
                "Entries tab, tagged `source='user'` and kept separate from "
                "VPD data."
            )

# ------------------------------------------------------------ batch import
with tab_batch:
    st.markdown("### Import incidents from a CSV")
    st.markdown(
        "Add many incidents at once. Upload a CSV with the columns "
        "`crime_type, incident_date, hour, neighbourhood, location, notes` - "
        "every row goes through the same checks as the single form, invalid "
        "rows are reported with reasons, and valid rows are saved together "
        "(at most 500 rows per file)."
    )
    st.download_button(
        "Download CSV template",
        data=TEMPLATE_CSV,
        file_name="incident_batch_template.csv",
        mime="text/csv",
    )

    uploaded = st.file_uploader("Incidents CSV", type=["csv"])
    if uploaded is not None:
        if uploaded.size > MAX_FILE_CHARS:
            st.error("That file is too large for a batch import.")
        else:
            content = uploaded.getvalue().decode("utf-8", errors="replace")
            rows, parse_errors = parse_batch_csv(content)
            st.caption(
                f"Preview: {len(rows)} valid-looking row(s), "
                f"{len(parse_errors)} problem(s) found."
            )
            if parse_errors:
                with st.expander("Problems found while reading the file"):
                    st.dataframe(parse_errors, hide_index=True, width="stretch")

            if rows and st.button("Import batch", key="import_batch_btn"):
                result = import_batch(rows, user["username"], user["role"])
                if result["added"]:
                    log_audit(
                        user["username"],
                        "incident_batch_added",
                        f"count={result['added']} "
                        f"ids={','.join(map(str, result['ids'][:20]))}",
                    )
                    st.success(
                        f"Added {result['added']} incident(s) "
                        f"(ids {result['ids'][0]} to {result['ids'][-1]}). "
                        "They appear in the Prototype Entries tab."
                    )
                for problem in result["rejected"]:
                    st.warning(
                        f"Row {problem['row']} skipped: {problem['error']}"
                    )
                if result["added"] == 0:
                    st.error(
                        "No rows could be imported. Fix the problems and try again."
                    )

# ------------------------------------------------------ prototype entries
with tab_entries:
    total = db.count_incidents()
    if has_permission(user, "view_all"):
        records = db.fetch_incidents(limit=100)
        st.caption(f"Your role ({user['role']}) can see records from every user.")
    else:
        records = db.fetch_incidents(limit=100, created_by=user["username"])
        st.caption(f"Your role ({user['role']}) can only see the records you entered.")

    mine = [r for r in records if r["created_by"] == user["username"]]
    latest = records[0] if records else None

    m1, m2, m3 = st.columns(3)
    m1.metric("Total entries", f"{total:,}")
    m2.metric("Your entries", f"{len(mine):,}")
    m3.metric(
        "Latest entry",
        latest["incident_date"] if latest else "\u2014",
    )

    if not records:
        st.info(
            "No prototype entries yet. Use the **New Incident** tab to add one, "
            "or **Batch Import** to add many at once."
        )
    else:
        st.markdown("### Recent entries")
        for rec in records[:30]:
            st.markdown(_record_card(rec), unsafe_allow_html=True)
        st.caption(
            "These records are fictional/demo data. They are stored in a "
            "separate table and only appear in the analytics pages when the "
            "live-data simulation toggle is on, clearly labelled."
        )
