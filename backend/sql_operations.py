from backend.db import get_mysql_connection


def execute_query(query, params=()):
    conn = get_mysql_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute(query, params)
        return cursor.fetchall()

    finally:
        cursor.close()
        conn.close()

def get_users():
    query = """
        SELECT user_id, name
        FROM Users
        ORDER BY user_id
    """

    return execute_query(query)


def get_exercises():
    query = """
        SELECT
            e.exercise_id,
            e.name,
            mg.name AS muscle_group
        FROM Exercises e
        JOIN MuscleGroups mg
            ON e.muscle_group_id = mg.muscle_group_id
        ORDER BY e.name
    """

    return execute_query(query)

def get_strength_progression(user_id, exercise_id):
    query = """
        SELECT
            w.workout_date,
            e.name AS exercise_name,
            MAX(es.weight) AS max_weight
        FROM Workouts w
        JOIN WorkoutExercises we
            ON w.workout_id = we.workout_id
        JOIN Exercises e
            ON we.exercise_id = e.exercise_id
        JOIN ExerciseSets es
            ON we.workout_exercise_id = es.workout_exercise_id
        WHERE w.user_id = %s
            AND e.exercise_id = %s
        GROUP BY w.workout_date, e.name
        ORDER BY w.workout_date
    """

    return execute_query(
        query,
        (user_id, exercise_id)
    )

def get_muscle_group_volume(user_id):
    query = """
        SELECT
            mg.name AS muscle_group,
            SUM(es.weight * es.reps) AS total_volume
        FROM Workouts w
        JOIN WorkoutExercises we
            ON w.workout_id = we.workout_id
        JOIN Exercises e
            ON we.exercise_id = e.exercise_id
        JOIN MuscleGroups mg
            ON e.muscle_group_id = mg.muscle_group_id
        JOIN ExerciseSets es
            ON we.workout_exercise_id = es.workout_exercise_id
        WHERE w.user_id = %s
        GROUP BY mg.muscle_group_id, mg.name
        ORDER BY total_volume DESC
    """

    return execute_query(query, (user_id,))

def get_dashboard_stats(user_id):
    query = """
        SELECT
            COUNT(DISTINCT w.workout_id) AS total_workouts,
            COUNT(es.set_id) AS total_sets,
            COALESCE(SUM(es.weight * es.reps), 0) AS total_volume,
            COUNT(DISTINCT we.exercise_id) AS total_exercises
        FROM Workouts w
        LEFT JOIN WorkoutExercises we
            ON w.workout_id = we.workout_id
        LEFT JOIN ExerciseSets es
            ON we.workout_exercise_id = es.workout_exercise_id
        WHERE w.user_id = %s
    """

    return execute_query(query, (user_id,))[0]

def create_workout(user_id, workout_date, title, exercises):
    if not title.strip():
        raise ValueError("Workout title is required.")

    if not exercises:
        raise ValueError("At least one exercise is required.")

    for exercise in exercises:
        if not exercise["sets"]:
            raise ValueError("Each exercise must have at least one set.")
        for exercise_set in exercise["sets"]:
            if exercise_set["weight"] < 0:
                raise ValueError("Weight cannot be negative.")

            if exercise_set["reps"] <= 0:
                raise ValueError("Repetitions must be positive.")
    conn = get_mysql_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            """
            INSERT INTO Workouts
                (user_id, workout_date, title)
            VALUES (%s, %s, %s)
            """,
            (user_id, workout_date, title)
        )

        workout_id = cursor.lastrowid

        for exercise in exercises:
            exercise_id = exercise["exercise_id"]

            cursor.execute(
                """
                INSERT INTO WorkoutExercises
                    (workout_id, exercise_id)
                VALUES (%s, %s)
                """,
                (workout_id, exercise_id)
            )

            workout_exercise_id = cursor.lastrowid

            for set_number, exercise_set in enumerate(
                exercise["sets"], start=1
            ):
                weight = exercise_set["weight"]
                reps = exercise_set["reps"]

                cursor.execute(
                    """
                    INSERT INTO ExerciseSets
                        (workout_exercise_id,
                         set_number, reps, weight)
                    VALUES (%s, %s, %s, %s)
                    """,
                    (
                        workout_exercise_id,
                        set_number,
                        reps,
                        weight
                    )
                )

        conn.commit()
        return workout_id

    except Exception:
        conn.rollback()
        raise

    finally:
        cursor.close()
        conn.close()

def get_workout_history(user_id):
    query = """
        SELECT
            w.workout_id,
            w.workout_date,
            w.title,
            COUNT(DISTINCT we.exercise_id) AS exercises,
            COUNT(es.set_id) AS total_sets,
            COALESCE(SUM(es.weight * es.reps), 0) AS total_volume
        FROM Workouts w
        LEFT JOIN WorkoutExercises we
            ON w.workout_id = we.workout_id
        LEFT JOIN ExerciseSets es
            ON we.workout_exercise_id = es.workout_exercise_id
        WHERE w.user_id = %s
        GROUP BY w.workout_id, w.workout_date, w.title
        ORDER BY w.workout_date DESC, w.workout_id DESC
    """

    return execute_query(query, (user_id,))

def get_workout_details(user_id, workout_id):
    query = """
        SELECT
            es.set_id,
            e.name AS exercise_name,
            es.set_number,
            es.weight,
            es.reps
        FROM Workouts w
        JOIN WorkoutExercises we
            ON w.workout_id = we.workout_id
        JOIN Exercises e
            ON we.exercise_id = e.exercise_id
        JOIN ExerciseSets es
            ON we.workout_exercise_id = es.workout_exercise_id
        WHERE w.user_id = %s
            AND w.workout_id = %s
        ORDER BY we.workout_exercise_id, es.set_number
    """

    return execute_query(query, (user_id, workout_id))


def update_exercise_set(user_id, set_id, weight, reps):
    if weight < 0 or weight > 9999.99:
        raise ValueError("Invalid weight.")

    if reps <= 0:
        raise ValueError("Repetitions must be positive.")

    conn = get_mysql_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            """
            UPDATE ExerciseSets es
            JOIN WorkoutExercises we
                ON es.workout_exercise_id = we.workout_exercise_id
            JOIN Workouts w
                ON we.workout_id = w.workout_id
            SET es.weight = %s,
                es.reps = %s
            WHERE es.set_id = %s
                AND w.user_id = %s
            """,
            (weight, reps, set_id, user_id)
        )

        updated_rows = cursor.rowcount
        conn.commit()

        return updated_rows

    except Exception:
        conn.rollback()
        raise

    finally:
        cursor.close()
        conn.close()

def get_exercise_workouts(user_id, exercise_id):
    query = """
        SELECT
            w.workout_id,
            w.workout_date,
            w.title,
            we.workout_exercise_id,
            we.exercise_id
        FROM Workouts w
        JOIN WorkoutExercises we
            ON w.workout_id = we.workout_id
        WHERE w.user_id = %s
            AND we.exercise_id = %s
        ORDER BY w.workout_date DESC, w.workout_id DESC
    """

    return execute_query(
        query,
        (user_id, exercise_id)
    )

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