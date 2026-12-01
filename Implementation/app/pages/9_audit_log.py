"""Security Activity Dashboard - Administrator-only page.

A polished, filterable view of the append-only audit log written by the
authentication module. Only users with the ``view_audit`` permission
(Administrator role) can access it.
"""
import pandas as pd
import plotly.express as px
import streamlit as st

from app.utils.auth import (
    authenticate,
    create_session,
    has_permission,
    is_session_valid,
    read_audit_log,
    refresh_session,
)

EVENT_META = {
    "login_success": {
        "label": "Login success",
        "color": "#2e7d32",
    },
    "login_failure": {
        "label": "Login failure",
        "color": "#c62828",
    },
    "logout": {
        "label": "Logout",
        "color": "#616161",
    },
    "incident_added": {
        "label": "Incident added",
        "color": "#1565c0",
    },
}

EVENT_ORDER = ["login_success", "login_failure", "logout", "incident_added"]


def _local(ts, fmt="%b %d, %Y \u00b7 %H:%M") -> str:
    """Format a timezone-aware timestamp in the machine's local time."""
    if pd.isna(ts):
        return "\u2014"
    return ts.to_pydatetime().astimezone().strftime(fmt)


def _feed_item(label: str, color: str, user: str, local_time: str, detail: str) -> str:
    html = (
        "<div style='border-left:4px solid " + color + "; padding:6px 12px; "
        "margin:6px 0; border-radius:4px; background:#fafafa;'>"
        "<span style='color:" + color + "; font-weight:600'>\u25cf " + label + "</span>"
        " &nbsp;\u00b7&nbsp; <code>" + user + "</code>"
        " &nbsp;\u00b7&nbsp; <span style='color:#777'>" + local_time + "</span>"
    )
    if detail:
        html += "<br><span style='color:#444'>" + detail + "</span>"
    html += "</div>"
    return html


st.title("Security Activity")
st.markdown(
    "Administrator-only view of security-relevant events — logins, logouts, "
    "and incident submissions — recorded in the append-only audit log."
)

# ------------------------------------------------------------------- auth
if "user" not in st.session_state:
    st.session_state.user = None

if st.session_state.user is None:
    st.markdown("### Login")
    with st.form("activity_login_form"):
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Log in")
    if submitted:
        user = authenticate(username, password)
        if user is None:
            st.error("Invalid username or password.")
        else:
            st.session_state.user = create_session(user)
            st.rerun()
    st.stop()

user = st.session_state.user
if not is_session_valid(user):
    st.session_state.user = None
    st.warning("Your session has expired. Please log in again.")
    st.stop()

refresh_session(user)

if not has_permission(user, "view_audit"):
    st.error("Only Administrators can view this page.")
    st.stop()

st.success(f"Logged in as **{user['username']}** (role: {user['role']})")

# ------------------------------------------------------------------- data
entries = read_audit_log()

if not entries:
    st.info(
        "No activity recorded yet. Log in or out on the **Add Incident** page "
        "(or submit an incident) and those events will appear here."
    )
    st.stop()

df = pd.DataFrame(entries)
df["timestamp"] = pd.to_datetime(df["timestamp_utc"], errors="coerce", utc=True)
df = df.sort_values("timestamp").reset_index(drop=True)
df["user_id"] = df["user_id"].fillna("unknown")
df["event_label"] = df["event"].map(lambda e: EVENT_META.get(e, {}).get("label", e))
df["local_time"] = df["timestamp"].apply(_local)

total = len(df)
successes = int((df["event"] == "login_success").sum())
failures = int((df["event"] == "login_failure").sum())
incidents = int((df["event"] == "incident_added").sum())
unique_users = df["user_id"].nunique()
logins = successes + failures
failed_rate = (failures / logins * 100) if logins else 0.0

# --------------------------------------------------------- security posture
if failures == 0:
    st.success("No failed logins recorded — no brute-force signals in this period.")
elif failed_rate < 25:
    st.warning(
        f"{failures} failed login(s) recorded ({failed_rate:.0f}% of logins) "
        "\u2014 monitor for brute-force attempts."
    )
else:
    st.error(
        f"High failed-login rate ({failed_rate:.0f}%) \u2014 investigate possible "
        "brute-force activity."
    )

# -------------------------------------------------------------------- KPIs
k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Total events", f"{total:,}")
k2.metric("Successful logins", f"{successes:,}")
k3.metric("Failed logins", f"{failures:,}")
k4.metric("Incidents added", f"{incidents:,}")
k5.metric("Unique users", f"{unique_users:,}")

st.caption(
    f"First activity {_local(df['timestamp'].min(), '%b %d, %Y')} \u00b7 "
    f"last activity {_local(df['timestamp'].max(), '%b %d, %Y %H:%M')}."
)

# ---------------------------------------------------------------- charts
st.markdown("### Overview")

t_df = df.dropna(subset=["timestamp"])
left, right = st.columns([3, 2])

with left:
    span = t_df["timestamp"].max() - t_df["timestamp"].min()
    rule = "D" if span >= pd.Timedelta(days=2) else "H"
    timeline = (
        t_df.set_index("timestamp").resample(rule).size().reset_index(name="events")
    )
    timeline_fig = px.area(
        timeline,
        x="timestamp",
        y="events",
        title="Activity over time",
        labels={"timestamp": "Time", "events": "Events"},
    )
    timeline_fig.update_traces(line_color="#1565c0", fillcolor="rgba(21,101,192,0.18)")
    st.plotly_chart(timeline_fig, width="stretch")

with right:
    event_counts = df["event"].value_counts().reindex(EVENT_ORDER).dropna().astype(int)
    labels = [EVENT_META[e]["label"] for e in event_counts.index]
    colors = [EVENT_META[e]["color"] for e in event_counts.index]
    donut_fig = px.pie(
        names=labels,
        values=event_counts.values,
        hole=0.5,
        title="Event mix",
    )
    donut_fig.update_traces(marker=dict(colors=colors), textinfo="percent+label")
    donut_fig.update_layout(margin=dict(t=60, b=20))
    st.plotly_chart(donut_fig, width="stretch")

left2, right2 = st.columns(2)

with left2:
    login_df = df[df["event"].isin(["login_success", "login_failure"])]
    if login_df.empty:
        st.caption("No login events yet.")
    else:
        outcome_counts = login_df["event"].value_counts()
        outcome = pd.DataFrame(
            {
                "outcome": [EVENT_META[e]["label"] for e in outcome_counts.index],
                "count": outcome_counts.values,
            }
        )
        outcome_fig = px.bar(
            outcome,
            x="count",
            y="outcome",
            orientation="h",
            title="Login outcomes",
            color="outcome",
            color_discrete_map={
                EVENT_META[e]["label"]: EVENT_META[e]["color"]
                for e in outcome_counts.index
            },
            labels={"count": "Events", "outcome": ""},
        )
        outcome_fig.update_layout(showlegend=False)
        st.plotly_chart(outcome_fig, width="stretch")

with right2:
    user_counts = df["user_id"].value_counts().reset_index()
    user_counts.columns = ["user", "events"]
    user_fig = px.bar(
        user_counts,
        x="user",
        y="events",
        title="Activity by user",
        color="events",
        color_continuous_scale="Blues",
        labels={"user": "User", "events": "Events"},
    )
    user_fig.update_layout(coloraxis_showscale=False)
    st.plotly_chart(user_fig, width="stretch")

# ------------------------------------------------------------ activity feed
st.markdown("### Activity feed")
f1, f2 = st.columns(2)
with f1:
    event_filter = st.multiselect(
        "Event type",
        options=df["event_label"].unique().tolist(),
        default=df["event_label"].unique().tolist(),
    )
with f2:
    user_filter = st.multiselect(
        "User",
        options=df["user_id"].unique().tolist(),
        default=df["user_id"].unique().tolist(),
    )

feed = df[df["event_label"].isin(event_filter) & df["user_id"].isin(user_filter)]
feed = feed.sort_values("timestamp", ascending=False).head(30)

if feed.empty:
    st.caption("No events match the selected filters.")
else:
    st.caption(f"Showing the {len(feed)} most recent events (newest first).")
    for _, row in feed.iterrows():
        meta = EVENT_META.get(row["event"], {"label": row["event"], "color": "#37474f"})
        st.markdown(
            _feed_item(
                meta["label"],
                meta["color"],
                str(row["user_id"]),
                str(row["local_time"]),
                str(row.get("detail") or ""),
            ),
            unsafe_allow_html=True,
        )

st.divider()
st.caption(
    "The underlying audit log is append-only and stored in "
    "`data/audit_log.jsonl`. This dashboard is restricted to the "
    "Administrator role."
)
