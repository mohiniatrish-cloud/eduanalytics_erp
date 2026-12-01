import streamlit as st
import pandas as pd
import mysql.connector
from database.connection import init_connection

# ==========================================
# STUDENT MODULE QUERIES
# ==========================================

def add_student(student_data):
    conn = init_connection()
    if conn is None:
        return False
        
    cursor = conn.cursor()
    query = """
        INSERT INTO students (full_name, email, phone, gender, dob, course_id, current_semester, admission_date)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
    """
    try:
        cursor.execute(query, student_data)
        conn.commit()
        return True
    except mysql.connector.Error as err:
        if err.errno == 1062:
            st.warning("Registration failed: A student with this email is already registered.")
        else:
            st.error(f"Database error: {err}")
        return False
    finally:
        cursor.close()

def get_courses():
    conn = init_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT course_id, course_name FROM courses")
    courses = cursor.fetchall()
    cursor.close()
    return courses

def get_all_students():
    conn = init_connection()
    if conn is None:
        return pd.DataFrame()
    
    query = """
        SELECT 
            s.student_id AS ID,
            s.full_name AS Name,
            s.email AS Email,
            s.phone AS Phone,
            s.gender AS Gender,
            c.course_name AS Course,
            s.current_semester AS Semester,
            s.status AS Status
        FROM students s
        LEFT JOIN courses c ON s.course_id = c.course_id
        ORDER BY s.student_id DESC
    """
    try:
        return pd.read_sql(query, conn)
    except Exception as e:
        st.error(f"Error fetching students: {e}")
        return pd.DataFrame()

# ==========================================
# FACULTY MODULE QUERIES
# ==========================================

def get_departments():
    conn = init_connection()
    if conn is None:
        return []
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT dept_id, dept_name FROM departments")
    departments = cursor.fetchall()
    cursor.close()
    return departments

def add_faculty(faculty_data):
    conn = init_connection()
    if conn is None:
        return False
        
    cursor = conn.cursor()
    query = """
        INSERT INTO faculty (full_name, email, phone, dept_id, designation, joining_date)
        VALUES (%s, %s, %s, %s, %s, %s)
    """
    try:
        cursor.execute(query, faculty_data)
        conn.commit()
        return True
    except mysql.connector.Error as err:
        if err.errno == 1062:
            st.warning("Registration failed: A faculty member with this email already exists.")
        else:
            st.error(f"Database error: {err}")
        return False
    finally:
        cursor.close()

def get_all_faculty():
    conn = init_connection()
    if conn is None:
        return pd.DataFrame()
    
    query = """
        SELECT 
            f.faculty_id AS ID,
            f.full_name AS Name,
            f.email AS Email,
            f.phone AS Phone,
            d.dept_name AS Department,
            f.designation AS Designation,
            f.status AS Status
        FROM faculty f
        LEFT JOIN departments d ON f.dept_id = d.dept_id
        ORDER BY f.faculty_id DESC
    """
    try:
        return pd.read_sql(query, conn)
    except Exception as e:
        st.error(f"Error fetching faculty: {e}")
        return pd.DataFrame()

# ==========================================
# ATTENDANCE MODULE QUERIES
# ==========================================

def get_subjects(course_id, semester):
    """Fetches subjects based on the selected course and semester."""
    conn = init_connection()
    if conn is None: return []
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT subject_id, subject_name FROM subjects WHERE course_id = %s AND semester = %s", (course_id, semester))
    subjects = cursor.fetchall()
    cursor.close()
    return subjects

def get_students_for_attendance(course_id, semester):
    """Fetches active students for a specific class to generate the attendance roster."""
    conn = init_connection()
    if conn is None: return []
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT student_id, full_name FROM students WHERE course_id = %s AND current_semester = %s AND status = 'Active'", (course_id, semester))
    students = cursor.fetchall()
    cursor.close()
    return students

def submit_attendance(attendance_data):
    """Uses executemany to bulk insert attendance records in one database call."""
    conn = init_connection()
    if conn is None: return 0
    cursor = conn.cursor()
    
    # INSERT IGNORE skips duplicates instead of crashing if a teacher accidentally submits twice
    query = """
        INSERT IGNORE INTO attendance (student_id, subject_id, class_date, status)
        VALUES (%s, %s, %s, %s)
    """
    try:
        cursor.executemany(query, attendance_data)
        conn.commit()
        return cursor.rowcount  # Returns the number of successfully saved records
    except Exception as e:
        st.error(f"Error submitting attendance: {e}")
        return 0
    finally:
        cursor.close()

def get_attendance_by_date(class_date, subject_id):
    """Fetches attendance records for a specific class on a specific date."""
    conn = init_connection()
    if conn is None: return pd.DataFrame()
    
    query = """
        SELECT 
            s.student_id AS 'Student ID',
            s.full_name AS 'Name',
            a.status AS 'Status'
        FROM attendance a
        JOIN students s ON a.student_id = s.student_id
        WHERE a.class_date = %s AND a.subject_id = %s
        ORDER BY s.student_id
    """
    try:
        return pd.read_sql(query, conn, params=(class_date, subject_id))
    except Exception as e:
        st.error(f"Error fetching records: {e}")
        return pd.DataFrame()

def get_student_attendance_history(student_id):
    """Fetches full attendance history for a specific student."""
    conn = init_connection()
    if conn is None: return pd.DataFrame()
    
    query = """
        SELECT 
            a.class_date AS Date,
            sub.subject_name AS Subject,
            a.status AS Status
        FROM attendance a
        JOIN subjects sub ON a.subject_id = sub.subject_id
        WHERE a.student_id = %s
        ORDER BY a.class_date ASC
    """
    try:
        return pd.read_sql(query, conn, params=(student_id,))
    except Exception as e:
        st.error(f"Error fetching history: {e}")
        return pd.DataFrame()

# ==========================================
# EXAMS & MARKS MODULE QUERIES
# ==========================================

def get_exams():
    """Fetches all configured exams."""
    conn = init_connection()
    if conn is None: return []
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT exam_id, exam_name, total_marks FROM exams ORDER BY exam_date DESC")
    exams = cursor.fetchall()
    cursor.close()
    return exams

def submit_marks(marks_data):
    """Bulk inserts exam marks for a class."""
    conn = init_connection()
    if conn is None: return 0
    cursor = conn.cursor()
    
    query = """
        INSERT INTO marks (student_id, subject_id, exam_id, marks_obtained)
        VALUES (%s, %s, %s, %s)
        ON DUPLICATE KEY UPDATE marks_obtained = VALUES(marks_obtained)
    """
    try:
        cursor.executemany(query, marks_data)
        conn.commit()
        return cursor.rowcount
    except Exception as e:
        st.error(f"Error submitting marks: {e}")
        return 0
    finally:
        cursor.close()

def get_student_marks(student_id):
    """Fetches all marks for a specific student."""
    conn = init_connection()
    if conn is None: return pd.DataFrame()
    
    query = """
        SELECT 
            sub.subject_name AS Subject,
            e.exam_name AS Exam,
            m.marks_obtained AS 'Marks Obtained',
            e.total_marks AS 'Total Marks'
        FROM marks m
        JOIN subjects sub ON m.subject_id = sub.subject_id
        JOIN exams e ON m.exam_id = e.exam_id
        WHERE m.student_id = %s
    """
    try:
        return pd.read_sql(query, conn, params=(student_id,))
    except Exception as e:
        st.error(f"Error fetching marks: {e}")
        return pd.DataFrame()

def get_class_marks(exam_id, course_id, semester):
    """Fetches bulk class marks to generate a gradebook."""
    conn = init_connection()
    if conn is None: return pd.DataFrame()
    
    query = """
        SELECT 
            s.student_id AS 'Student ID',
            s.full_name AS 'Name',
            sub.subject_name AS 'Subject',
            m.marks_obtained AS 'Marks'
        FROM marks m
        JOIN students s ON m.student_id = s.student_id
        JOIN subjects sub ON m.subject_id = sub.subject_id
        JOIN exams e ON m.exam_id = e.exam_id
        WHERE m.exam_id = %s AND s.course_id = %s AND s.current_semester = %s
        ORDER BY s.student_id
    """
    try:
        return pd.read_sql(query, conn, params=(exam_id, course_id, semester))
    except Exception as e:
        st.error(f"Error fetching class marks: {e}")
        return pd.DataFrame()

# ==========================================
# AUTHENTICATION MODULE QUERIES
# ==========================================
def get_all_users():
    """Fetches all users for the authentication system."""
    conn = init_connection()
    if conn is None: return []
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT username, password_hash, role, reference_id FROM users")
    users = cursor.fetchall()
    cursor.close()
    return users


def get_student_profile(student_id):
    """Fetches complete personal and academic details for a single student."""
    conn = init_connection()
    if conn is None: return None
    
    query = """
        SELECT 
            s.student_id AS ID,
            s.full_name AS Name,
            s.email AS Email,
            s.phone AS Phone,
            s.gender AS Gender,
            s.dob AS DOB,
            c.course_name AS Course,
            s.current_semester AS Semester,
            s.status AS Status,
            s.admission_date AS 'Admission Date'
        FROM students s
        LEFT JOIN courses c ON s.course_id = c.course_id
        WHERE s.student_id = %s
    """
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(query, (student_id,))
        result = cursor.fetchone()
        cursor.close()
        return result
    except Exception as e:
        st.error(f"Error fetching profile: {e}")
        return None
