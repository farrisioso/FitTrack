from backend.db import get_mongo_database


def get_workout_journals(user_id):
    db = get_mongo_database()

    try:
        journals = list(
            db.workout_journals.find(
                {"user_id": user_id},
                {"_id": 0}
            ).sort("date", -1)
        )

        return journals

    finally:
        db.client.close()

def get_exercise_feedback(user_id, exercise_id):
    db = get_mongo_database()

    try:
        feedback = list(
            db.exercise_feedback.find(
                {
                    "user_id": user_id,
                    "exercise_id": exercise_id
                },
                {"_id": 0}
            ).sort("date", -1)
        )

        return feedback

    finally:
        db.client.close()