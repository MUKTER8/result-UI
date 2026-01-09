import sys
import webbrowser
from flask import Flask, jsonify, request, render_template
from datetime import datetime
import pandas as pd
import os
import signal 
app = Flask(__name__)

# ================= BASE DIR =================
def get_base_dir():
    if getattr(sys, 'frozen', False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))

BASE_DIR = get_base_dir()
MARKSHEET_DIR = os.path.join(BASE_DIR, "MarkSheet")

# ================= DEBUG =================
@app.route("/api/debug-path")
def debug_path():
    return jsonify({
        "BASE_DIR": BASE_DIR,
        "MARKSHEET_DIR": MARKSHEET_DIR,
        "exists_MARKSHEET": os.path.exists(MARKSHEET_DIR),
        "classes": os.listdir(MARKSHEET_DIR) if os.path.exists(MARKSHEET_DIR) else []
    })
# ================= SHUTDOWN =================
@app.route("/shutdown")
def shutdown():
    os.kill(os.getpid(), signal.SIGTERM)
    return "Server shutting down..."

# ================= SUBJECT MAX MARK =================
SUBJECT_MAX_MARKS = {
    "Aqayeed and Fikah": 100,
    "Arabic First Paper": 100,
    "Arabic Second Paper": 100,
    "Bangla First Paper": 100,
    "Bangla Second Paper": 50,
    "BGS": 100,
    "English First Paper": 100,
    "English Second Paper": 50,
    "ICT": 50,
    "Mathematics": 100,
    "Quran Mazid and Tajweed": 100,
    "Science": 100,
    "Special Development Course": 100,
    "Drawing, GK and Computer": 100,
    "General Knowledge": 50,
    "Drawing": 50
}

# ================= SAFE HELPERS =================
def safe_float(v):
    try:
        if pd.isna(v):
            return 0.0
        return float(v)
    except:
        return 0.0

def safe_int(v):
    try:
        if pd.isna(v):
            return 0
        return int(v)
    except:
        return 0

def safe_str(v):
    if pd.isna(v):
        return ""
    return str(v)

def capitalize_name(name):
    if not name:
        return ""
    return " ".join(word.capitalize() for word in str(name).split())

# ================= GRADING =================
def grade_100_marks(mark):
    if mark >= 80: return "A+", 5.00
    if mark >= 70: return "A", 4.00
    if mark >= 60: return "A-", 3.50
    if mark >= 50: return "B", 3.00
    if mark >= 40: return "C", 2.00
    if mark >= 33: return "D", 1.00
    return "F", 0.00

def grade_50_marks(mark):
    if mark >= 40: return "A+", 5.00
    if mark >= 35: return "A", 4.00
    if mark >= 30: return "A-", 3.50
    if mark >= 25: return "B", 3.00
    if mark >= 20: return "C", 2.00
    if mark >= 17: return "D", 1.00
    return "F", 0.00

def gpa_comment(gpa):
    if gpa == 5: return "Outstanding"
    if gpa >= 4.5: return "Excellent"
    if gpa >= 4.0: return "Very Good"
    if gpa >= 3.5: return "Good"
    if gpa >= 3.0: return "Satisfactory"
    if gpa >= 2.0: return "Needs Improvement"
    if gpa >= 1.0: return "Poor"
    return "Failed"

# ================= PAGES =================
@app.route("/")
def home():
    return render_template("index.html")

@app.route("/merit")
def merit_page():
    return render_template("merit.html")

# ================= STUDENT RESULT =================
@app.route("/api/student-result")
def student_result():
    class_name = request.args.get("class")
    section = request.args.get("section")
    student_id = request.args.get("id", type=int)

    if not class_name or not section or not student_id:
        return jsonify({"error": "Class, Section and ID required"}), 400

    section_path = os.path.join(MARKSHEET_DIR, class_name, section)
    if not os.path.exists(section_path):
        return jsonify({"error": "Invalid class or section"}), 404

    student_info = None
    subjects = {}
    total_marks = 0
    pass_subject = 0
    fail_subject = 0

    for file in os.listdir(section_path):
        if not file.endswith(".xlsx"):
            continue

        subject = file.replace(".xlsx", "")
        df = pd.read_excel(os.path.join(section_path, file))

        row_df = df[df["ID"] == student_id]
        if row_df.empty:
            continue

        row = row_df.iloc[0]

        if student_info is None:
            student_info = {
                "ID": safe_int(row.get("ID")),
                "Roll": safe_int(row.get("Roll")),
                "Name": capitalize_name(safe_str(row.get("Name"))),
                "Class": class_name,
                "Section": section
            }

        fm = safe_float(row.get("FirstMid"))
        fs = safe_float(row.get("FirstSemester"))
        sm = safe_float(row.get("SecondMid"))
        ss = safe_float(row.get("SecondSemester"))

        fm_g = safe_float(row.get("Mid1Grading"))
        fs_g = safe_float(row.get("Sem1Grading"))
        sm_g = safe_float(row.get("Mid2Grading"))
        ss_g = safe_float(row.get("Sem2Grading"))

        final_mark = round((fm + fs + sm + ss) / 3, 2)
        max_mark = SUBJECT_MAX_MARKS.get(subject, 100)

        grade, gpa = grade_50_marks(final_mark) if max_mark == 50 else grade_100_marks(final_mark)

        if gpa == 0:
            fail_subject += 1
        else:
            pass_subject += 1

        total_marks += final_mark

        subjects[subject] = {
            "firstMid": fm,
            "firstMidGPA": fm_g,
            "firstSemester": fs,
            "firstSemesterGPA": fs_g,
            "secondMid": sm,
            "secondMidGPA": sm_g,
            "secondSemester": ss,
            "secondSemesterGPA": ss_g,
            "final_mark": final_mark,
            "max_mark": max_mark,
            "grade": grade,
            "gpa": gpa
        }

    if student_info is None:
        return jsonify({"error": "Student not found"}), 404

    status = "FAILED" if fail_subject >= 3 else "PASSED"
    avg_gpa = round(sum(s["gpa"] for s in subjects.values()) / len(subjects), 2) if subjects else 0
    comment = "Failed" if status == "FAILED" else gpa_comment(avg_gpa)

    return jsonify({
        "student": student_info,
        "subjects": subjects,
        "totalMarks": round(total_marks, 2),
        "avg_gpa": avg_gpa,
        "comment": comment,
        "pass_subject": pass_subject,
        "fail_subject": fail_subject,
        "status": status,
        "publication_year": datetime.now().year
    })

# ================= MERIT LIST =================
@app.route("/api/merit-list")
def merit_list():
    class_name = request.args.get("class")
    section = request.args.get("section")

    if not class_name or not section:
        return jsonify({"error": "Class and Section required"}), 400

    section_path = os.path.join(MARKSHEET_DIR, class_name, section)
    if not os.path.exists(section_path):
        return jsonify({"error": "Invalid class or section"}), 404

    students = {}

    for file in os.listdir(section_path):
        if not file.endswith(".xlsx"):
            continue

        subject = file.replace(".xlsx", "")
        max_mark = SUBJECT_MAX_MARKS.get(subject, 100)
        df = pd.read_excel(os.path.join(section_path, file))

        for _, row in df.iterrows():
            try:
                sid = int(row["ID"])
            except:
                continue

            fm = safe_float(row.get("FirstMid"))
            fs = safe_float(row.get("FirstSemester"))
            sm = safe_float(row.get("SecondMid"))
            ss = safe_float(row.get("SecondSemester"))

            final_mark = round((fm + fs + sm + ss) / 3, 2)
            _, gpa = grade_50_marks(final_mark) if max_mark == 50 else grade_100_marks(final_mark)

            if sid not in students:
                students[sid] = {
                    "ID": sid,
                    "Roll": safe_int(row.get("Roll")),
                    "Name": capitalize_name(safe_str(row.get("Name"))),
                    "total_marks": 0,
                    "pass_subject": 0,
                    "fail_subject": 0,
                    "gpa_sum": 0,
                    "subject_count": 0
                }

            students[sid]["total_marks"] += final_mark
            students[sid]["gpa_sum"] += gpa
            students[sid]["subject_count"] += 1

            if gpa == 0:
                students[sid]["fail_subject"] += 1
            else:
                students[sid]["pass_subject"] += 1

    merit = []
    for s in students.values():
        avg = round(s["gpa_sum"] / s["subject_count"], 2) if s["subject_count"] else 0
        merit.append({
            "ID": s["ID"],
            "Roll": s["Roll"],
            "Name": s["Name"],
            "total_marks": round(s["total_marks"], 2),
            "average": avg,
            "status": "FAILED" if s["fail_subject"] >= 3 else "PASSED",
            "pass_subject": s["pass_subject"],
            "fail_subject": s["fail_subject"]
        })

    merit.sort(key=lambda x: (x["fail_subject"], -x["average"], -x["total_marks"], x["Roll"]))

    for i, m in enumerate(merit, start=1):
        m["merit"] = i

    return jsonify({
        "merit_list": merit,
        "publication_year": datetime.now().year
    })

# ================= RUN =================
if __name__ == "__main__":
    webbrowser.open("http://127.0.0.1:5000")
    app.run(host="127.0.0.1", port=5000, debug=False)
