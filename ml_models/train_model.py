import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
import joblib
from database.connection import init_connection
import os

def train_risk_model():
    conn = init_connection()
    if not conn:
        print("Database connection failed.")
        return

    # 1. EXTRACT: Fetch raw data from MySQL
    print("1. Fetching raw data from ERP database...")
    att_df = pd.read_sql("SELECT student_id, status FROM attendance", conn)
    
    marks_query = """
        SELECT m.student_id, m.marks_obtained, e.total_marks 
        FROM marks m 
        JOIN exams e ON m.exam_id = e.exam_id
    """
    marks_df = pd.read_sql(marks_query, conn)
    conn.close()

    # 2. TRANSFORM (Pandas): Calculate Attendance Percentage
    print("2. Engineering features with Pandas...")
    # Map statuses to mathematical weights
    status_weights = {'Present': 1.0, 'Absent': 0.0}
    att_df['score'] = att_df['status'].map(status_weights)
    
    att_summary = att_df.groupby('student_id')['score'].mean().reset_index()
    att_summary.rename(columns={'score': 'attendance_pct'}, inplace=True)
    att_summary['attendance_pct'] *= 100

    # 3. TRANSFORM (Pandas): Calculate Average Exam Percentage
    marks_df['percentage'] = (marks_df['marks_obtained'] / marks_df['total_marks']) * 100
    marks_summary = marks_df.groupby('student_id')['percentage'].mean().reset_index()
    marks_summary.rename(columns={'percentage': 'avg_marks'}, inplace=True)

    # 4. MERGE & LABEL: Combine datasets and define the "Target" variable
    df = pd.merge(att_summary, marks_summary, on='student_id')

    def categorize_risk(row):
        if row['attendance_pct'] < 75 or row['avg_marks'] < 50:
            return 'High Risk'
        elif row['attendance_pct'] < 85 and row['avg_marks'] < 70:
            return 'Medium Risk'
        else:
            return 'Low Risk'

    df['risk_level'] = df.apply(categorize_risk, axis=1)

    # 5. TRAIN: Scikit-learn Random Forest Model
    print("3. Training Random Forest Classifier...")
    X = df[['attendance_pct', 'avg_marks']] # Features
    y = df['risk_level']                    # Target
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)

    accuracy = model.score(X_test, y_test)
    print(f"4. Model trained successfully! Accuracy: {accuracy * 100:.1f}%")

    # 6. EXPORT: Save the trained model file for Streamlit to use
    os.makedirs('ml_models', exist_ok=True)
    joblib.dump(model, 'ml_models/student_risk_model.pkl')
    print("✅ Model serialized and saved to: ml_models/student_risk_model.pkl")

if __name__ == "__main__":
    train_risk_model()