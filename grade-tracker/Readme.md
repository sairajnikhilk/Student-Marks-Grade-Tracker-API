Student Marks & Grade Tracker API

Technologies Used
* Python
* Flask
* Flask-CORS
* MySQL
* mysql-connector-python
* Postman

Project Structure

grade-tracker/
│
├── app.py
|
└── README.md


Server runs on: http://localhost:5000

sql
CREATE DATABASE grade_tracker;

USE grade_tracker;

CREATE TABLE students (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL UNIQUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE marks (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT NOT NULL,
    subject VARCHAR(100) NOT NULL,
    score DECIMAL(5,2) NOT NULL,
    max_score DECIMAL(5,2) NOT NULL DEFAULT 100,
    added_on TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (student_id)
    REFERENCES students(id)
    ON DELETE CASCADE
);

Step 1 — Add First Student
method - POST
url - http://localhost:5000/students

Body → raw → JSON
json
{
  "name": "Nikhil",
  "email": "nikhil@gmail.com"
}
then second.

step 2 - check stdent ids
method - GET
url - http://localhost:5000/students

step 3 — Add 3 Subjects for Student 1
post 
url - http://localhost:5000/students/1/marks
subject 1 (Maths)
{
  "subject": "Maths",
  "score": 95,
  "max_score": 100
}
Step 4 — See Complete Report
GET
http://localhost:5000/students/1/report

Step 5 — See Full Summary
GET
http://localhost:5000/summary

Testing

All APIs were tested using Postman.

Tested APIs include:

* POST /students
* GET /students
* POST /students/<id>/marks
* GET /students/<id>/report
* GET /summary
* DELETE /students/<id>



