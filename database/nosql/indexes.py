from backend.db import get_mongo_database


def create_indexes():
    db = get_mongo_database()

    try:
        index_name = db.workout_journals.create_index(
            [("user_id", 1), ("date", -1)],
            name="idx_user_date"
        )

        print("Index created:", index_name)

        journal_index = db.workout_journals.create_index(
            [("workout_id", 1)],
            unique=True,
            name="idx_unique_workout"
        )

        print("Index created:", journal_index)

        feedback_index = db.exercise_feedback.create_index(
            [
                ("user_id", 1),
                ("exercise_id", 1),
                ("date", -1)
            ],
            name="idx_user_exercise_date"
        )

        print("Index created:", feedback_index)
        unique_feedback_index = db.exercise_feedback.create_index(
            [("workout_exercise_id", 1)],
            unique=True,
            name="idx_unique_workout_exercise"
        )

        print("Index created:", unique_feedback_index)
    finally:
        db.client.close()


if __name__ == "__main__":
    create_indexes()