"""Security Health - a live snapshot of the application's security posture.

Computed from the threat-model controls and the current audit log. Public page
(no login), so anyone can see how the app is protected.
"""
import plotly.graph_objects as go
import streamlit as st

from app.utils.auth import read_audit_log
from app.utils.security_health import (
    CHECKS,
    STATUS_COLOR,
    STATUS_LABEL,
    compute_score,
    grade,
)

st.title("Security Health")
st.markdown(
    "A live snapshot of how the application is protected, computed from the "
    "threat-model controls and the current audit log."
)

score = compute_score()
g = grade(score)

# ------------------------------------------------------------------- gauge
fig = go.Figure(
    go.Indicator(
        mode="gauge+number",
        value=score,
        number={"suffix": " / 100"},
        title={"text": f"Security score \u2014 {g}"},
        gauge={
            "axis": {"range": [0, 100]},
            "bar": {"color": "#2e7d32"},
            "steps": [
                {"range": [0, 50], "color": "#f5c6c6"},
                {"range": [50, 75], "color": "#f7e6b5"},
                {"range": [75, 100], "color": "#d6f0d6"},
            ],
        },
    )
)
fig.update_layout(height=260, margin=dict(t=50, b=10, l=20, r=20))
st.plotly_chart(fig, width="stretch")

# ------------------------------------------------------------------- KPIs
implemented = sum(1 for c in CHECKS if c["status"] == "implemented")
partial = sum(1 for c in CHECKS if c["status"] == "partial")
planned = sum(1 for c in CHECKS if c["status"] == "planned")

k1, k2, k3, k4 = st.columns(4)
k1.metric("Controls implemented", f"{implemented} of {len(CHECKS)}")
k2.metric("Partially in place", f"{partial}")
k3.metric("Planned", f"{planned}")
k4.metric("Score", f"{score} / 100")

# -------------------------------------------------------- live audit stats
entries = read_audit_log()
failed = sum(1 for e in entries if e.get("event") == "login_failure")
success = sum(1 for e in entries if e.get("event") == "login_success")
incidents = sum(1 for e in entries if e.get("event") == "incident_added")
batches = sum(1 for e in entries if e.get("event") == "incident_batch_added")

st.markdown("### Live activity (from the append-only audit log)")
a1, a2, a3, a4 = st.columns(4)
a1.metric("Total events", f"{len(entries):,}")
a2.metric("Successful logins", f"{success:,}")
a3.metric("Failed logins", f"{failed:,}")
a4.metric("Incidents added", f"{incidents + batches:,}")

if failed == 0:
    st.success("No failed login attempts recorded \u2014 no brute-force signals.")
elif failed / max(success + failed, 1) < 0.25:
    st.warning(f"{failed} failed login(s) recorded \u2014 worth keeping an eye on.")
else:
    st.error("High failed-login rate \u2014 investigate possible brute-force activity.")

# ------------------------------------------------------------------ checks
st.markdown("### Security controls checklist")
for c in CHECKS:
    color = STATUS_COLOR[c["status"]]
    label = STATUS_LABEL[c["status"]]
    icon = "\u2713" if c["status"] == "implemented" else (
        "\u2248" if c["status"] == "partial" else "\u2013"
    )
    st.markdown(
        "<div style='border-left:4px solid " + color + "; padding:6px 12px; "
        "margin:6px 0; border-radius:4px; background:#fafafa;'>"
        "<span style='color:" + color + "; font-weight:600'>" + icon + " "
        + c["name"] + "</span>"
        " &nbsp;\u00b7&nbsp; <span style='color:#777'>" + label + "</span>"
        "<br><span style='color:#555; font-size:0.9rem'>" + c["detail"] + "</span>"
        "</div>",
        unsafe_allow_html=True,
    )

st.divider()
st.caption(
    "The score reflects the controls described in docs/security/threat_model.md. "
    "This page is a research-prototype snapshot, not a formal audit."
)
