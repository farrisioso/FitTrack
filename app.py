import streamlit as st
from backend.sql_operations import get_users
from views.dashboard import show_dashboard
from views.log_workout import show_log_workout
from views.history import show_history
from views.analytics import show_analytics
from views.journal import show_journal

st.set_page_config(
    page_title="FitTrack",
    page_icon="💪",
    layout="wide"
)

st.sidebar.title("💪 FitTrack")
st.sidebar.caption("Gym & Workout Analytics")

users = get_users()

if not users:
    st.error("No users found in the database.")
    st.stop()

user_options = {
    user["user_id"]: user["name"]
    for user in users
}

user_id = st.sidebar.selectbox(
    "Select User",
    options=list(user_options.keys()),
    format_func=lambda uid: user_options[uid]
)

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Log Workout",
        "Workout History",
        "Exercise Analytics",
        "Workout Journal"
    ]
)
st.sidebar.divider()

st.sidebar.subheader("Active Profile")
st.sidebar.write(user_options[user_id])

st.sidebar.divider()

st.sidebar.caption("Database Architecture")
st.sidebar.markdown("""
- MySQL — Workout Records
- MongoDB — Training Feedback
""")

st.sidebar.divider()
st.sidebar.caption("FitTrack v1.0")
st.sidebar.caption("CS4400 Database Systems")

if page == "Dashboard":
    show_dashboard(user_id)

elif page == "Log Workout":
    show_log_workout(user_id)

elif page == "Workout History":
    show_history(user_id)

elif page == "Exercise Analytics":
    show_analytics(user_id)

elif page == "Workout Journal":
    show_journal(user_id)