from backend.db import get_mongo_database
from datetime import datetime, time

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


def save_workout_journal(
    user_id,
    workout_id,
    workout_date,
    energy_level,
    mood,
    recovery,
    soreness,
    notes,
    tags
):
    if not 1 <= energy_level <= 10:
        raise ValueError("Energy must be between 1 and 10.")

    db = get_mongo_database()

    try:
        journal = {
            "user_id": user_id,
            "workout_id": workout_id,
            "date": datetime.combine(workout_date, time.min),
            "energy_level": energy_level,
            "mood": mood,
            "recovery": recovery,
            "soreness": soreness,
            "notes": notes,
            "tags": tags
        }

        result = db.workout_journals.update_one(
            {
                "user_id": user_id,
                "workout_id": workout_id
            },
            {"$set": journal},
            upsert=True
        )

        return result

    finally:
        db.client.close()
        
def save_exercise_feedback(
    user_id,
    workout_id,
    workout_exercise_id,
    exercise_id,
    workout_date,
    difficulty,
    form,
    notes,
    equipment_adjustments=None
):
    if not 1 <= difficulty <= 10:
        raise ValueError("Difficulty must be between 1 and 10.")

    db = get_mongo_database()

    try:
        document = {
            "user_id": user_id,
            "workout_id": workout_id,
            "workout_exercise_id": workout_exercise_id,
            "exercise_id": exercise_id,
            "date": datetime.combine(workout_date, time.min),
            "difficulty": difficulty,
            "feedback": {
                "form": form,
                "notes": notes
            }
        }

        update = {"$set": document}

        if equipment_adjustments:
            document["equipment_adjustments"] = equipment_adjustments
        else:
            update["$unset"] = {
                "equipment_adjustments": ""
            }

        result = db.exercise_feedback.update_one(
            {
                "workout_exercise_id": workout_exercise_id,
                "user_id": user_id
            },
            update,
            upsert=True
        )

        return result

    finally:
        db.client.close()