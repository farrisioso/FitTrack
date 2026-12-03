import streamlit as st
import pandas as pd

from backend.sql_operations import (
    get_workout_history,
    get_workout_details,
    update_exercise_set
)

def show_history(user_id):
    st.title("Workout History")
    st.caption("View and edit previous training sessions")
    if "history_message" in st.session_state:
        st.success(st.session_state.pop("history_message"))
    history = get_workout_history(user_id)

    if not history:
        st.info("No workouts recorded yet.")
        return

    df = pd.DataFrame(history)
    df["total_volume"] = df["total_volume"].astype(float)

    display_df = df.rename(columns={
        "workout_date": "Date",
        "title": "Workout",
        "exercises": "Exercises",
        "total_sets": "Total Sets",
        "total_volume": "Training Volume (lb)"
    })

    st.dataframe(
        display_df.drop(columns=["workout_id"]),
        hide_index=True
    )

    st.divider()
    st.subheader("Workout Details")

    workout_options = {
        workout["workout_id"]:
        f'{workout["workout_date"]} - {workout["title"]}'
        for workout in history
    }

    workout_id = st.selectbox(
        "Select Workout",
        options=list(workout_options.keys()),
        format_func=lambda wid: workout_options[wid]
    )

    details = get_workout_details(user_id, workout_id)

    if not details:
        st.info("No exercise sets found.")
        return

    details_df = pd.DataFrame(details)
    details_df["weight"] = details_df["weight"].astype(float)

    st.dataframe(
        details_df.drop(columns=["set_id"]).rename(columns={
            "exercise_name": "Exercise",
            "set_number": "Set",
            "weight": "Weight (lb)",
            "reps": "Reps"
        }),
        hide_index=True
    )
    st.divider()
    st.subheader("Edit Exercise Set")

    set_options = {
        exercise_set["set_id"]: exercise_set
        for exercise_set in details
    }

    set_id = st.selectbox(
        "Select Exercise Set",
        options=list(set_options.keys()),
        format_func=lambda sid: (
            f'{set_options[sid]["exercise_name"]} - '
            f'Set {set_options[sid]["set_number"]}'
        )
    )

    selected_set = set_options[set_id]
    with st.form(key=f"edit_set_{user_id}_{set_id}"):
        col1, col2 = st.columns(2)

        weight = col1.number_input(
            "Weight (lb)",
            min_value=0.0,
            max_value=9999.99,
            value=float(selected_set["weight"]),
            step=2.5
        )

        reps = col2.number_input(
            "Repetitions",
            min_value=1,
            value=int(selected_set["reps"]),
            step=1
        )

        submitted = st.form_submit_button(
            "Update Set",
            type="primary"
        )

    if submitted:
        try:
            updated_rows = update_exercise_set(
                user_id,
                set_id,
                weight,
                reps
            )

            if updated_rows > 0:
                st.session_state["history_message"] = (
                    "Exercise set updated successfully!"
                )
                st.rerun()

            else:
                st.info("No changes were made.")

        except Exception as e:
            st.error(f"Unable to update set: {e}")