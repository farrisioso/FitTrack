USE fittrack;

-- Query 1: Strength progression for a selected user and exercise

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
WHERE w.user_id = 1
    AND e.name = 'Bench Press'
GROUP BY w.workout_date, e.name
ORDER BY w.workout_date;

-- Query 2: Total training volume by muscle group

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
WHERE w.user_id = 1
GROUP BY mg.muscle_group_id, mg.name
ORDER BY total_volume DESC;