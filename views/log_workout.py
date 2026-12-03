import streamlit as st
from datetime import date

from backend.sql_operations import (
    get_exercises,
    create_workout
)
def show_log_workout(user_id):
    st.title("Log Workout")
    st.caption("Record a new training session")

    title = st.text_input(
        "Workout Title",
        placeholder="e.g. Push Day",
        max_chars=100
    )

    workout_date = st.date_input(
        "Workout Date",
        value=date.today(),
        max_value=date.today()
    )

    exercises = get_exercises()

    exercise_options = {
        exercise["exercise_id"]: exercise["name"]
        for exercise in exercises
    }

    selected_exercises = st.multiselect(
        "Select Exercises",
        options=list(exercise_options.keys()),
        format_func=lambda eid: exercise_options[eid]
    )

    workout_exercises = []

    for exercise_id in selected_exercises:
        st.divider()
        st.subheader(exercise_options[exercise_id])

        num_sets = st.number_input(
            "Number of Sets",
            min_value=1,
            max_value=20,
            value=3,
            step=1,
            key=f"sets_{exercise_id}"
        )

        sets = []

        for set_number in range(1, num_sets + 1):
            col1, col2, col3 = st.columns(3)

            col1.write(f"Set {set_number}")

            weight = col2.number_input(
                "Weight (lb)",
                min_value=0.0,
                max_value=9999.99,
                value=0.0,
                step=2.5,
                key=f"weight_{exercise_id}_{set_number}"
            )

            reps = col3.number_input(
                "Reps",
                min_value=1,
                value=10,
                step=1,
                key=f"reps_{exercise_id}_{set_number}"
            )

            sets.append({
                "weight": weight,
                "reps": reps
            })

        workout_exercises.append({
            "exercise_id": exercise_id,
            "sets": sets
        })
    st.divider()
    st.subheader("Workout Summary")

    total_sets = sum(
        len(exercise["sets"])
        for exercise in workout_exercises
    )

    total_volume = sum(
        exercise_set["weight"] * exercise_set["reps"]
        for exercise in workout_exercises
        for exercise_set in exercise["sets"]
    )

    col1, col2, col3 = st.columns(3)

    col1.metric("Exercises", len(workout_exercises))
    col2.metric("Total Sets", total_sets)
    col3.metric("Volume", f"{total_volume:,.0f} lb")
    if st.button("Save Workout", type="primary"):
        try:
            workout_id = create_workout(
                user_id,
                workout_date,
                title,
                workout_exercises
            )

            st.success(
                f"Workout saved successfully! ID: {workout_id}"
            )

        except ValueError as e:
            st.warning(str(e))

        except Exception as e:
            st.error(f"Unable to save workout: {e}")