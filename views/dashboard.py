import streamlit as st
import pandas as pd
import plotly.express as px

from backend.sql_operations import (
    get_dashboard_stats,
    get_exercises,
    get_strength_progression,
    get_muscle_group_volume
)

from backend.mongo_operations import get_workout_journals

def show_dashboard(user_id):
    st.title("Dashboard")
    st.caption("Your workout performance at a glance")

    stats = get_dashboard_stats(user_id)

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Workouts", stats["total_workouts"])
    col2.metric("Total Sets", stats["total_sets"])
    col3.metric(
        "Training Volume",
        f'{stats["total_volume"]:,.0f} lb'
    )
    col4.metric("Exercises Performed", stats["total_exercises"])
    st.divider()
    st.subheader("Strength Progression")

    exercises = get_exercises()

    exercise_options = {
        exercise["exercise_id"]: exercise["name"]
        for exercise in exercises
    }

    exercise_id = st.selectbox(
        "Select Exercise",
        options=list(exercise_options.keys()),
        format_func=lambda eid: exercise_options[eid]
    )

    progression = get_strength_progression(
        user_id, exercise_id
    )

    if progression:
        df = pd.DataFrame(progression)
        df["max_weight"] = df["max_weight"].astype(float)

        fig = px.line(
            df,
            x="workout_date",
            y="max_weight",
            markers=True,
            labels={
                "workout_date": "Workout Date",
                "max_weight": "Maximum Weight (lb)"
            }
        )

        st.plotly_chart(fig)

    else:
        st.info("No workout history for this exercise.")
    st.divider()

    st.subheader("Training Volume by Muscle Group")

    volume = get_muscle_group_volume(user_id)

    if volume:
        df = pd.DataFrame(volume)
        df["total_volume"] = df["total_volume"].astype(float)

        fig = px.bar(
            df,
            x="muscle_group",
            y="total_volume",
            color="muscle_group",
            labels={
                "muscle_group": "Muscle Group",
                "total_volume": "Training Volume (lb)"
            }
        )

        fig.update_layout(showlegend=False)

        st.plotly_chart(fig)

    else:
        st.info("No training volume recorded yet.")
    st.divider()
    st.subheader("Recent Workout Journals")

    journals = get_workout_journals(user_id)

    if journals:
        for journal in journals[:3]:
            journal_date = journal["date"].strftime("%B %d, %Y")

            with st.expander(journal_date):
                st.write("Mood:", journal["mood"])
                st.write("Energy:", journal["energy_level"], "/ 10")
                st.write("Recovery:", journal["recovery"])
                st.write("Notes:", journal["notes"])

    else:
        st.info("No workout journals available.")