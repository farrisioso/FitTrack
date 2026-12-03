USE fittrack;

INSERT INTO Users (name, email)
VALUES
    ('Alex Morgan', 'alex@example.com'),
    ('Jordan Smith', 'jordan@example.com'),
    ('Taylor Brooks', 'taylor@example.com');

INSERT INTO MuscleGroups (name)
VALUES
    ('Chest'),
    ('Back'),
    ('Shoulders'),
    ('Biceps'),
    ('Triceps'),
    ('Quadriceps'),
    ('Hamstrings'),
    ('Glutes'),
    ('Calves'),
    ('Core');


INSERT INTO Exercises (name, muscle_group_id)
VALUES
    ('Bench Press', 1),
    ('Incline Dumbbell Press', 1),
    ('Cable Fly', 1),

    ('Lat Pulldown', 2),
    ('Barbell Row', 2),
    ('Seated Cable Row', 2),

    ('Overhead Press', 3),
    ('Lateral Raise', 3),
    ('Rear Delt Fly', 3),

    ('Barbell Curl', 4),
    ('Hammer Curl', 4),
    ('Preacher Curl', 4),

    ('Tricep Pushdown', 5),
    ('Skull Crusher', 5),
    ('Overhead Tricep Extension', 5),

    ('Barbell Squat', 6),
    ('Leg Press', 6),
    ('Leg Extension', 6),

    ('Romanian Deadlift', 7),
    ('Seated Leg Curl', 7),
    ('Lying Leg Curl', 7),

    ('Hip Thrust', 8),
    ('Glute Bridge', 8),
    ('Cable Kickback', 8),

    ('Standing Calf Raise', 9),
    ('Seated Calf Raise', 9),
    ('Leg Press Calf Raise', 9),

    ('Crunch', 10),
    ('Hanging Leg Raise', 10),
    ('Cable Crunch', 10);