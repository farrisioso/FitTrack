CREATE DATABASE IF NOT EXISTS fittrack;

USE fittrack;

CREATE TABLE Users (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(255) NOT NULL UNIQUE
);

CREATE TABLE MuscleGroups (
    muscle_group_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(50) NOT NULL UNIQUE
);
CREATE TABLE Exercises (
    exercise_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE,
    muscle_group_id INT NOT NULL,
    FOREIGN KEY (muscle_group_id)
        REFERENCES MuscleGroups(muscle_group_id)
);
CREATE TABLE Workouts (
    workout_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    workout_date DATE NOT NULL,
    title VARCHAR(100) NOT NULL,
    FOREIGN KEY (user_id)
        REFERENCES Users(user_id)
);

CREATE TABLE WorkoutExercises (
    workout_exercise_id INT AUTO_INCREMENT PRIMARY KEY,
    workout_id INT NOT NULL,
    exercise_id INT NOT NULL,
    FOREIGN KEY (workout_id)
        REFERENCES Workouts(workout_id)
        ON DELETE CASCADE,
    FOREIGN KEY (exercise_id)
        REFERENCES Exercises(exercise_id),
    UNIQUE (workout_id, exercise_id)
);

CREATE TABLE ExerciseSets (
    set_id INT AUTO_INCREMENT PRIMARY KEY,
    workout_exercise_id INT NOT NULL,
    set_number INT NOT NULL,
    reps INT NOT NULL,
    weight DECIMAL(6,2) NOT NULL,

    FOREIGN KEY (workout_exercise_id)
        REFERENCES WorkoutExercises(workout_exercise_id)
        ON DELETE CASCADE,

    UNIQUE (workout_exercise_id, set_number),

    CHECK (set_number > 0),
    CHECK (reps > 0),
    CHECK (weight >= 0)
);