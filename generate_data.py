import random
from datetime import datetime, timedelta
from database.connection import init_connection

def populate_mock_data():
    conn = init_connection()
    if not conn:
        print("Database connection failed.")
        return
    cursor = conn.cursor()

    first_names = ["Aarav", "Neha", "Rohan", "Priya", "Amit", "Kavya", "Rahul", "Sneha", "Vikram", "Anjali", "Karan", "Pooja", "Arjun", "Ritu", "Mohit"]
    last_names = ["Sharma", "Verma", "Gupta", "Singh", "Kumar", "Patel", "Jain", "Das", "Yadav", "Chauhan"]

    print("Generating 60 students for Semester 1...")
    student_ids = []
    
    for _ in range(60):
        name = f"{random.choice(first_names)} {random.choice(last_names)}"
        email = f"{name.lower().replace(' ', '.')}@example.com{random.randint(1,999)}"
        
        cursor.execute("""
            INSERT INTO students (full_name, email, phone, gender, dob, course_id, current_semester, admission_date)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """, (name, email, "9999999999", random.choice(["Male", "Female"]), "2006-05-14", 1, 1, "2026-08-01"))
        student_ids.append(cursor.lastrowid)

    print("Generating 30 days of attendance logs...")
    start_date = datetime(2026, 8, 15)
    attendance_records = []
    student_profiles = {}
    
    for s_id in student_ids:
        # Give each student a hidden base diligence metric (0.4 to 0.98)
        diligence = random.uniform(0.4, 0.98)
        student_profiles[s_id] = diligence
        
        for day_offset in range(30):
            current_date = start_date + timedelta(days=day_offset)
            if current_date.weekday() >= 5: continue # Skip weekends
            
            for sub_id in [1, 2, 3]: # Database, Python, Math
                if random.random() < diligence:
                    status = "Present"
                else:
                    status = "Absent"
                attendance_records.append((s_id, sub_id, current_date.strftime('%Y-%m-%d'), status))

    cursor.executemany("""
        INSERT IGNORE INTO attendance (student_id, subject_id, class_date, status) 
        VALUES (%s, %s, %s, %s)
    """, attendance_records)

    print("Generating correlated exam marks...")
    marks_records = []
    for s_id, diligence in student_profiles.items():
        for sub_id in [1, 2, 3]:
            # Midterm (Out of 50) - Base score on diligence + random noise
            mid_score = max(10, min(50, int((diligence * 45) + random.randint(-5, 5))))
            marks_records.append((s_id, sub_id, 1, mid_score))
            
            # End-Semester (Out of 100)
            end_score = max(25, min(100, int((diligence * 90) + random.randint(-10, 10))))
            marks_records.append((s_id, sub_id, 2, end_score))

    cursor.executemany("""
        INSERT IGNORE INTO marks (student_id, subject_id, exam_id, marks_obtained) 
        VALUES (%s, %s, %s, %s)
    """, marks_records)

    conn.commit()
    cursor.close()
    print("✅ Successfully injected mock data into the database! The ERP is now fully populated.")

if __name__ == "__main__":
    populate_mock_data()