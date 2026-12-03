import streamlit as st

from backend.sql_operations import get_workout_history

from backend.mongo_operations import (
    get_workout_journals,
    save_workout_journal
)

def show_journal(user_id):
    st.title("Workout Journal")
    st.caption("Track recovery, energy, soreness, and training notes")

    history = get_workout_history(user_id)
    journals = get_workout_journals(user_id)

    if not history:
        st.info("Log a workout before creating a journal.")
        return

    if "journal_message" in st.session_state:
        st.success(st.session_state.pop("journal_message"))

    st.subheader("Create or Edit Journal")

    workout_options = {
        workout["workout_id"]: workout
        for workout in history
    }

    workout_id = st.selectbox(
        "Select Workout",
        options=list(workout_options.keys()),
        format_func=lambda wid: (
            f'{workout_options[wid]["workout_date"]} - '
            f'{workout_options[wid]["title"]}'
        )
    )

    selected_workout = workout_options[workout_id]

    existing_journal = next(
        (
            journal for journal in journals
            if journal["workout_id"] == workout_id
        ),
        {}
    )

    with st.form(
        key=f"journal_{user_id}_{workout_id}"
    ):
        energy_level = st.slider(
            "Energy Level",
            min_value=1,
            max_value=10,
            value=existing_journal.get("energy_level", 5)
        )

        mood = st.text_input(
            "Mood",
            value=existing_journal.get("mood", ""),
            placeholder="e.g. Motivated"
        )

        recovery = st.text_input(
            "Recovery",
            value=existing_journal.get("recovery", ""),
            placeholder="e.g. Good"
        )

        soreness = st.text_input(
            "Muscle Soreness (comma separated)",
            value=", ".join(
                existing_journal.get("soreness", [])
            )
        )

        notes = st.text_area(
            "Workout Notes",
            value=existing_journal.get("notes", ""),
            height=150
        )

        tags = st.text_input(
            "Tags (comma separated)",
            value=", ".join(
                existing_journal.get("tags", [])
            )
        )

        submitted = st.form_submit_button(
            "Save Journal",
            type="primary"
        )
    if submitted:
        try:
            save_workout_journal(
                user_id=user_id,
                workout_id=workout_id,
                workout_date=selected_workout["workout_date"],
                energy_level=energy_level,
                mood=mood.strip(),
                recovery=recovery.strip(),
                soreness=[
                    item.strip()
                    for item in soreness.split(",")
                    if item.strip()
                ],
                notes=notes.strip(),
                tags=[
                    item.strip()
                    for item in tags.split(",")
                    if item.strip()
                ]
            )

            st.session_state["journal_message"] = (
                "Workout journal saved successfully!"
            )

            st.rerun()

        except Exception as e:
            st.error(f"Unable to save journal: {e}")
    st.divider()
    st.subheader("Journal History")

    if not journals:
        st.info("No journal entries recorded yet.")

    for journal in journals:
        journal_date = journal["date"].strftime("%B %d, %Y")

        with st.expander(
            f'{journal_date} - Workout #{journal["workout_id"]}'
        ):
            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Energy",
                f'{journal["energy_level"]}/10'
            )

            col2.metric("Mood", journal["mood"])
            col3.metric("Recovery", journal["recovery"])

            st.write(
                "Soreness:",
                ", ".join(journal.get("soreness", []))
                or "None"
            )

            st.write("Notes:", journal.get("notes", ""))

            st.write(
                "Tags:",
                ", ".join(journal.get("tags", []))
                or "None"
            )