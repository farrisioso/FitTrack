import random
from datetime import datetime, time
from backend.db import get_mysql_connection, get_mongo_database

random.seed(4400)


MOODS = [
    "Motivated",
    "Focused",
    "Tired",
    "Energetic",
    "Relaxed"
]

RECOVERY_LEVELS = [
    "Good",
    "Moderate",
    "Poor"
]

JOURNAL_NOTES = [
    "Felt strong throughout the workout.",
    "Increased weight on several exercises.",
    "Focused on improving technique.",
    "Felt tired but completed all sets.",
    "Good session with controlled repetitions.",
    "Need more recovery before the next session."
]

SORENESS = {
    "Push Day": ["Chest", "Shoulders", "Triceps"],
    "Pull Day": ["Back", "Biceps"],
    "Leg Day": ["Quadriceps", "Hamstrings", "Calves"]
}

FORM_RATINGS = [
    "Excellent",
    "Good",
    "Needs improvement"
]

FEEDBACK_NOTES = [
    "Controlled repetitions throughout.",
    "Could improve range of motion.",
    "Weight felt manageable.",
    "Last few repetitions were challenging.",
    "Improved technique from previous session.",
    "Focus on maintaining proper form."
]

def seed_journals():
    conn = get_mysql_connection()
    cursor = conn.cursor(dictionary=True)
    db = get_mongo_database()

    try:
        cursor.execute("""
            SELECT workout_id, user_id, workout_date, title
            FROM Workouts
            ORDER BY workout_id
        """)

        workouts = cursor.fetchall()

        print("Workouts found:", len(workouts))
        for workout in workouts:
            title = workout["title"]

            journal = {
                "user_id": workout["user_id"],
                "workout_id": workout["workout_id"],
                "date": datetime.combine(
                    workout["workout_date"], time.min
                ),
                "energy_level": random.randint(4, 10),
                "mood": random.choice(MOODS),
                "recovery": random.choice(RECOVERY_LEVELS),
                "soreness": random.sample(
                    SORENESS[title],
                    random.randint(0, len(SORENESS[title]))
                ),
                "notes": random.choice(JOURNAL_NOTES),
                "tags": [
                    title.lower().replace(" ", "-")
                ]
            }

            db.workout_journals.update_one(
                {"workout_id": workout["workout_id"]},
                {"$setOnInsert": journal},
                upsert=True
            )

        print("Journal documents:", 
              db.workout_journals.count_documents({}))

    finally:
        cursor.close()
        conn.close()
        db.client.close()

def seed_exercise_feedback():
    conn = get_mysql_connection()
    cursor = conn.cursor(dictionary=True)
    db = get_mongo_database()

    try:
        cursor.execute("""
            SELECT
                we.workout_exercise_id,
                w.workout_id,
                w.user_id,
                w.workout_date,
                e.exercise_id,
                e.name AS exercise_name
            FROM WorkoutExercises we
            JOIN Workouts w
                ON we.workout_id = w.workout_id
            JOIN Exercises e
                ON we.exercise_id = e.exercise_id
            ORDER BY we.workout_exercise_id
        """)

        records = cursor.fetchall()

        print("Workout exercises found:", len(records))

        for record in records:
            document = {
                "user_id": record["user_id"],
                "workout_id": record["workout_id"],
                "exercise_id": record["exercise_id"],
                "workout_exercise_id": record["workout_exercise_id"],
                "date": datetime.combine(
                    record["workout_date"], time.min
                ),
                "difficulty": random.randint(4, 10),
                "feedback": {
                    "form": random.choice(FORM_RATINGS),
                    "notes": random.choice(FEEDBACK_NOTES)
                }
            }

            if record["exercise_name"] == "Bench Press":
                document["equipment_adjustments"] = {
                    "grip": random.choice([
                        "Narrow", "Standard", "Wide"
                    ]),
                    "bench_angle": 0
                }

            elif record["exercise_name"] == "Lat Pulldown":
                document["equipment_adjustments"] = {
                    "grip": random.choice([
                        "Wide", "Neutral", "Close"
                    ])
                }

            db.exercise_feedback.update_one(
                {
                    "workout_exercise_id":
                        record["workout_exercise_id"]
                },
                {"$setOnInsert": document},
                upsert=True
            )

        print(
            "Exercise feedback documents:",
            db.exercise_feedback.count_documents({})
        )
    finally:
        cursor.close()
        conn.close()
        db.client.close()

if __name__ == "__main__":
    seed_journals()
    seed_exercise_feedback()

