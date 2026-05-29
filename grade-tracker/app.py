from flask import Flask, request, jsonify
from flask_cors import CORS
import mysql.connector
from mysql.connector import IntegrityError

app = Flask(__name__)
CORS(app)

@app.route('/')
def home():
    return jsonify({
        "message": "Student Marks & Grade Tracker API Running Successfully"
    })

#db

db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="nikhil@123",
    database="grade_tracker"
)

cursor = db.cursor(dictionary=True)


def calculate_grade(percentage):
    if percentage >= 90:
        return "A"
    elif percentage >= 75:
        return "B"
    elif percentage >= 60:
        return "C"
    elif percentage >= 45:
        return "D"
    else:
        return "F"


def get_remark(grade):
    remarks = {
        "A": "Outstanding",
        "B": "Well done",
        "C": "Keep improving",
        "D": "Needs attention",
        "F": "Please seek help"
    }

    return remarks.get(grade, "")


# routes

@app.route('/students', methods=['GET'])
def get_students():
    try:
        cursor.execute("SELECT * FROM students")
        students = cursor.fetchall()

        return jsonify(students), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 400


@app.route('/students/<int:id>', methods=['GET'])
def get_student(id):
    try:
        query = "SELECT * FROM students WHERE id = %s"
        cursor.execute(query, (id,))
        student = cursor.fetchone()

        if not student:
            return jsonify({"error": "Student not found"}), 404

        return jsonify(student), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 400


@app.route('/students', methods=['POST'])
def add_student():
    try:
        data = request.json

        name = data.get('name')
        email = data.get('email')

        if not name or not email:
            return jsonify({
                "error": "Name and email are required"
            }), 400

        query = """
            INSERT INTO students (name, email)
            VALUES (%s, %s)
        """

        cursor.execute(query, (name, email))
        db.commit()

        return jsonify({
            "message": "Student added successfully"
        }), 201

    except IntegrityError:
        return jsonify({
            "error": "Email already exists"
        }), 409

    except Exception as e:
        return jsonify({"error": str(e)}), 400


@app.route('/students/<int:id>', methods=['PUT'])
def update_student(id):
    try:
        data = request.json

        name = data.get('name')
        email = data.get('email')

        query = """
            UPDATE students
            SET name = %s, email = %s
            WHERE id = %s
        """

        cursor.execute(query, (name, email, id))
        db.commit()

        if cursor.rowcount == 0:
            return jsonify({
                "error": "Student not found"
            }), 404

        return jsonify({
            "message": "Student updated successfully"
        }), 200

    except IntegrityError:
        return jsonify({
            "error": "Email already exists"
        }), 409

    except Exception as e:
        return jsonify({"error": str(e)}), 400


@app.route('/students/<int:id>', methods=['DELETE'])
def delete_student(id):
    try:
        query = "DELETE FROM students WHERE id = %s"

        cursor.execute(query, (id,))
        db.commit()

        if cursor.rowcount == 0:
            return jsonify({
                "error": "Student not found"
            }), 404

        return jsonify({
            "message": "Student and marks deleted successfully"
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 400


# marks

@app.route('/students/<int:id>/marks', methods=['POST'])
def add_marks(id):
    try:
        data = request.json

        subject = data.get('subject')
        score = float(data.get('score'))
        max_score = float(data.get('max_score', 100))

        if not subject:
            return jsonify({
                "error": "Subject is required"
            }), 400

        if score < 0 or score > max_score:
            return jsonify({
                "error": "Score must be between 0 and max_score"
            }), 400

        # check student exists
        cursor.execute(
            "SELECT * FROM students WHERE id = %s",
            (id,)
        )

        student = cursor.fetchone()

        if not student:
            return jsonify({
                "error": "Student not found"
            }), 404

        query = """
            INSERT INTO marks
            (student_id, subject, score, max_score)
            VALUES (%s, %s, %s, %s)
        """

        cursor.execute(
            query,
            (id, subject, score, max_score)
        )

        db.commit()

        return jsonify({
            "message": "Marks added successfully"
        }), 201

    except Exception as e:
        return jsonify({"error": str(e)}), 400


@app.route('/students/<int:id>/marks', methods=['GET'])
def get_marks(id):
    try:
        subject_filter = request.args.get('subject')

        query = """
            SELECT * FROM marks
            WHERE student_id = %s
        """

        values = [id]

        if subject_filter:
            query += " AND subject = %s"
            values.append(subject_filter)

        cursor.execute(query, tuple(values))
        marks = cursor.fetchall()

        result = []

        for mark in marks:
            percentage = round(
                (float(mark['score']) / float(mark['max_score'])) * 100,
                2
            )

            grade = calculate_grade(percentage)

            result.append({
                "id": mark['id'],
                "subject": mark['subject'],
                "score": float(mark['score']),
                "max_score": float(mark['max_score']),
                "percentage": percentage,
                "grade": grade,
                "remark": get_remark(grade)
            })

        return jsonify(result), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 400


@app.route('/marks/<int:id>', methods=['DELETE'])
def delete_mark(id):
    try:
        query = "DELETE FROM marks WHERE id = %s"

        cursor.execute(query, (id,))
        db.commit()

        if cursor.rowcount == 0:
            return jsonify({
                "error": "Mark not found"
            }), 404

        return jsonify({
            "message": "Mark deleted successfully"
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 400


# report

@app.route('/students/<int:id>/report', methods=['GET'])
def student_report(id):
    try:
        cursor.execute(
            "SELECT * FROM students WHERE id = %s",
            (id,)
        )

        student = cursor.fetchone()

        if not student:
            return jsonify({
                "error": "Student not found"
            }), 404

        cursor.execute(
            "SELECT * FROM marks WHERE student_id = %s",
            (id,)
        )

        marks = cursor.fetchall()

        if not marks:
            return jsonify({
                "message": "No marks found for this student"
            }), 404

        subjects = []
        total_percentage = 0

        best_subject = None
        weakest_subject = None

        highest = -1
        lowest = 101

        for mark in marks:
            percentage = round(
                (float(mark['score']) / float(mark['max_score'])) * 100,
                2
            )

            grade = calculate_grade(percentage)

            subject_data = {
                "subject": mark['subject'],
                "score": float(mark['score']),
                "max_score": float(mark['max_score']),
                "percentage": percentage,
                "grade": grade,
                "remark": get_remark(grade)
            }

            subjects.append(subject_data)

            total_percentage += percentage

            if percentage > highest:
                highest = percentage
                best_subject = mark['subject']

            if percentage < lowest:
                lowest = percentage
                weakest_subject = mark['subject']

        average_percentage = round(
            total_percentage / len(marks),
            2
        )

        overall_grade = calculate_grade(average_percentage)

        status = "Pass" if average_percentage >= 45 else "Fail"

        return jsonify({
            "student_id": student['id'],
            "student_name": student['name'],
            "email": student['email'],
            "subjects": subjects,
            "average_percentage": average_percentage,
            "overall_grade": overall_grade,
            "status": status,
            "best_subject": best_subject,
            "weakest_subject": weakest_subject
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 400


# summary

@app.route('/summary', methods=['GET'])
def summary():
    try:
        cursor.execute("SELECT * FROM students")
        students = cursor.fetchall()

        total_students = len(students)

        if total_students == 0:
            return jsonify({
                "message": "No students found"
            }), 404

        grade_counts = {
            "A": 0,
            "B": 0,
            "C": 0,
            "D": 0,
            "F": 0
        }

        student_averages = []

        pass_count = 0
        fail_count = 0

        total_class_average = 0

        for student in students:

            cursor.execute(
                "SELECT * FROM marks WHERE student_id = %s",
                (student['id'],)
            )

            marks = cursor.fetchall()

            if not marks:
                continue

            total_percentage = 0

            for mark in marks:
                percentage = (
                    float(mark['score']) /
                    float(mark['max_score'])
                ) * 100

                total_percentage += percentage

            average = round(
                total_percentage / len(marks),
                2
            )

            total_class_average += average

            grade = calculate_grade(average)

            grade_counts[grade] += 1

            if average >= 45:
                pass_count += 1
            else:
                fail_count += 1

            student_averages.append({
                "name": student['name'],
                "average": average
            })

        if not student_averages:
            return jsonify({
                "message": "No marks data available"
            }), 404

        class_average = round(
            total_class_average / len(student_averages),
            2
        )

        highest_student = max(
            student_averages,
            key=lambda x: x['average']
        )

        lowest_student = min(
            student_averages,
            key=lambda x: x['average']
        )

        ranked_students = sorted(
            student_averages,
            key=lambda x: x['average'],
            reverse=True
        )

        return jsonify({
            "total_students": total_students,
            "class_average_percentage": class_average,
            "grade_counts": grade_counts,
            "highest_scoring_student": highest_student,
            "lowest_scoring_student": lowest_student,
            "pass_count": pass_count,
            "fail_count": fail_count,
            "ranked_students": ranked_students
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 400



@app.route('/students/search', methods=['GET'])
def search_students():
    try:
        name = request.args.get('name')

        query = """
            SELECT * FROM students
            WHERE name LIKE %s
        """

        cursor.execute(query, ('%' + name + '%',))

        students = cursor.fetchall()

        return jsonify(students), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 400

#runn

if __name__ == '__main__':
    app.run(debug=True)