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