# FitTrack — Gym & Workout Analytics

## Project Overview

I created FitTrack, a database backed fitness app made to help anyone who goes to the gym track their workouts, progress, and recovery.
For me, I was motivated to make the app because I have been looking for a fitness app for a long time that is simple, useful, free, and can handle multiple users.
I designed FitTrack to use MySQL to store structured workout records and MongoDB to store flexible document information like journals, recovery, and feedback notes.
This way, I have combined the qualities of relational and non-relational databases to provide users with insights and workout performance progression.

## Application Features

Dashboard: Main page of the app which gives simple statistics and a chart for users to see their stats in a specific workout. They can also see recent journals.
Log Workout: Allows user to input statistics of weight, reps, stats, and exercise for a workout.
Workout History: Users can see complete workout history statistics for each day. They can also edit any mistakes in previous logs.
Exercise Analytics: Charts and statistics for each exercise allows users to see their targeted progress.
Workout Journal: Users can write about their workouts and their recovery. They can input simple notes on adjustments or issues they faced.

## Technology Stack
Programming Language- Python

SQL Database- MySQL

NoSQL Database- MongoDB

Additionally used streamlit, pandas, plotly, and github of course

## Installation and Setup

1. install python, mysql, etc.
2. clone repository and create environment
3. configure environment variables with your personal credentials
4. Execute database/sql/schema.sql     then     database/sql/seed.sql
5. generate sample workouts using generate_workouts
6. Generate sample documents using  database.nosql.seed    and    database.nosql.indexes
7. Activate the environment and run the app using streamlit run app.py

## Navigation

app.py - Main App

backend/ - functions and operations behind app

views/ -  application pages

.env.example - Environment variable template with empty credentials

requirements.txt - contains required Python dependencies

database/sql/ -  sql schema and more

database/nosql/ - mongodb data and scripts

## AI Usage

AI was used for coding consulation, debugging, testing, and recommendations on stylistics choices.