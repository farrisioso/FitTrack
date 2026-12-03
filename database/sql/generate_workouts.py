import random
from datetime import date, timedelta
from backend.db import get_mysql_connection

random.seed(4400)

WORKOUT_ROUTINES = {
    "Push Day": [
        "Bench Press",
        "Incline Dumbbell Press",
        "Overhead Press",
        "Tricep Pushdown"
    ],
    "Pull Day": [
        "Lat Pulldown",
        "Barbell Row",
        "Hammer Curl",
        "Rear Delt Fly"
    ],
    "Leg Day": [
        "Barbell Squat",
        "Romanian Deadlift",
        "Leg Extension",
        "Standing Calf Raise"
    ]
}

BASE_WEIGHTS = {
    "Bench Press": 95,
    "Incline Dumbbell Press": 30,
    "Overhead Press": 65,
    "Tricep Pushdown": 30,
    "Lat Pulldown": 80,
    "Barbell Row": 75,
    "Hammer Curl": 20,
    "Rear Delt Fly": 15,
    "Barbell Squat": 115,
    "Romanian Deadlift": 95,
    "Leg Extension": 60,
    "Standing Calf Raise": 70
}

USER_MULTIPLIERS = {
    "alex@example.com": 1.0,
    "jordan@example.com": 1.4,
    "taylor@example.com": 1.9
}

WORKOUTS_PER_USER = 20
SETS_PER_EXERCISE = 3

def generate_workouts():
    conn = get_mysql_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("SELECT user_id, email FROM Users")
        users = cursor.fetchall()

        cursor.execute("SELECT exercise_id, name FROM Exercises")
        exercises = {
            name: exercise_id
            for exercise_id, name in cursor.fetchall()
        }

        start_date = date(2026, 10, 1)
        routine_names = list(WORKOUT_ROUTINES.keys())

        for user_id, email in users:
            if email not in USER_MULTIPLIERS:
                continue

            multiplier = USER_MULTIPLIERS[email]

            for i in range(WORKOUTS_PER_USER):
                workout_date = start_date + timedelta(days=i * 2)
                routine = routine_names[i % len(routine_names)]

                cursor.execute(
                    """
                    INSERT INTO Workouts
                        (user_id, workout_date, title)
                    VALUES (%s, %s, %s)
                    """,
                    (user_id, workout_date, routine)
                )

                workout_id = cursor.lastrowid
                for exercise_name in WORKOUT_ROUTINES[routine]:
                    exercise_id = exercises[exercise_name]

                    cursor.execute(
                        """
                        INSERT INTO WorkoutExercises
                            (workout_id, exercise_id)
                        VALUES (%s, %s)
                        """,
                        (workout_id, exercise_id)
                    )

                    workout_exercise_id = cursor.lastrowid
                    for set_number in range(1, SETS_PER_EXERCISE + 1):
                        base_weight = BASE_WEIGHTS[exercise_name]

                        progression = 1 + (i * 0.01)
                        variation = random.uniform(0.95, 1.05)

                        weight = (
                            base_weight
                            * multiplier
                            * progression
                            * variation
                        )

                        weight = round(weight / 5) * 5
                        reps = random.randint(6, 12)

                        cursor.execute(
                            """
                            INSERT INTO ExerciseSets
                                (workout_exercise_id,
                                 set_number, reps, weight)
                            VALUES (%s, %s, %s, %s)
                            """,
                            (workout_exercise_id,
                             set_number, reps, weight)
                        )
        conn.commit()
        print("Workout data generated successfully!")

    except Exception as e:
        conn.rollback()
        print("Error:", e)
        raise
    finally:
        cursor.close()
        conn.close()


if __name__ == "__main__":
    generate_workouts()