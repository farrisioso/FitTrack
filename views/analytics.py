import streamlit as st
import pandas as pd
import plotly.express as px

from backend.sql_operations import (
    get_exercises,
    get_strength_progression,
    get_exercise_workouts
)

from backend.mongo_operations import (
    get_exercise_feedback,
    save_exercise_feedback
)

def show_analytics(user_id):
    st.title("Exercise Analytics")
    st.caption("Analyze exercise performance and training feedback")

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

    feedback = get_exercise_feedback(
        user_id, exercise_id
    )

    st.divider()
    st.subheader("Performance Summary")

    if progression:
        df = pd.DataFrame(progression)
        df["max_weight"] = df["max_weight"].astype(float)

        max_weight = df["max_weight"].max()
        starting_weight = df["max_weight"].iloc[0]
        latest_weight = df["max_weight"].iloc[-1]

        improvement = latest_weight - starting_weight

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Training Days", len(df))
        col2.metric("Heaviest Weight", f"{max_weight:g} lb")
        col3.metric("Latest Weight", f"{latest_weight:g} lb")
        col4.metric("Weight Change", f"{improvement:+g} lb")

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
        st.info("No performance data for this exercise.")

    st.divider()
    st.subheader("Exercise Difficulty")

    if feedback:
        feedback_df = pd.DataFrame(feedback)

        average_difficulty = feedback_df["difficulty"].mean()

        st.metric(
            "Average Difficulty",
            f"{average_difficulty:.1f}/10"
        )

        feedback_df = feedback_df.sort_values("date")

        fig = px.line(
            feedback_df,
            x="date",
            y="difficulty",
            markers=True,
            labels={
                "date": "Workout Date",
                "difficulty": "Difficulty Rating"
            }
        )

        fig.update_yaxes(range=[0, 10])

        st.plotly_chart(fig)

    else:
        st.info("No feedback recorded for this exercise.")

    st.divider()
    st.subheader("Add or Edit Exercise Feedback")

    workouts = get_exercise_workouts(user_id, exercise_id)

    if workouts:
        workout_options = {
            w["workout_exercise_id"]: w
            for w in workouts
        }

        selected_id = st.selectbox(
            "Select Workout",
            options=list(workout_options.keys()),
            format_func=lambda wid: (
                f"{workout_options[wid]['workout_date']} - "
                f"{workout_options[wid]['title']} "
                f"(#{workout_options[wid]['workout_id']})"
            )
        )

        selected_workout = workout_options[selected_id]

        existing = next(
            (
                entry for entry in feedback
                if entry["workout_exercise_id"] == selected_id
            ),
            {}
        )

        existing_feedback = existing.get("feedback", {})
        equipment = existing.get("equipment_adjustments", {})

        with st.form(
            key=f"feedback_{user_id}_{exercise_id}_{selected_id}"
        ):
            difficulty = st.slider(
                "Difficulty Rating",
                min_value=1,
                max_value=10,
                value=int(existing.get("difficulty", 5))
            )

            form = st.text_input(
                "Form Assessment",
                value=existing_feedback.get("form", "")
            )

            notes = st.text_area(
                "Exercise Notes",
                value=existing_feedback.get("notes", "")
            )

            st.caption("Optional Equipment Adjustments")

            grip = st.text_input(
                "Grip",
                value=str(equipment.get("grip", ""))
            )

            bench_angle = st.text_input(
                "Bench Angle (degrees)",
                value=str(equipment.get("bench_angle", ""))
            )

            submitted = st.form_submit_button(
                "Save Exercise Feedback"
            )

            if submitted:
                adjustments = dict(equipment)

                if grip.strip():
                    adjustments["grip"] = grip.strip()
                else:
                    adjustments.pop("grip", None)

                try:
                    if bench_angle.strip():
                        adjustments["bench_angle"] = float(
                            bench_angle
                        )
                    else:
                        adjustments.pop("bench_angle", None)

                    save_exercise_feedback(
                        user_id=user_id,
                        workout_id=selected_workout["workout_id"],
                        workout_exercise_id=selected_id,
                        exercise_id=exercise_id,
                        workout_date=selected_workout["workout_date"],
                        difficulty=difficulty,
                        form=form,
                        notes=notes,
                        equipment_adjustments=adjustments
                    )

                except Exception as error:
                    st.error(f"Unable to save feedback: {error}")

                else:
                    st.session_state["feedback_saved"] = True
                    st.rerun()

    else:
        st.info("Log this exercise in a workout before adding feedback.")

    if st.session_state.pop("feedback_saved", False):
        st.success("Exercise feedback saved successfully!")
    st.divider()
    st.subheader("Exercise Feedback History")

    for entry in feedback:
        feedback_date = entry["date"].strftime("%B %d, %Y")

        with st.expander(feedback_date):
            st.write("Difficulty:", entry["difficulty"], "/10")
            st.write("Form:", entry["feedback"]["form"])
            st.write("Notes:", entry["feedback"]["notes"])

            if "equipment_adjustments" in entry:
                st.write("Equipment Adjustments:")

                for key, value in entry["equipment_adjustments"].items():
                    st.write(
                        f"{key.replace('_', ' ').title()}: {value}"
                    )