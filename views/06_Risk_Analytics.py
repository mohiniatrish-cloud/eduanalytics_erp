import streamlit as st
import pandas as pd
import joblib
import os
from database.connection import init_connection
from utils.mailer import send_warning_email
from database.queries import get_all_students # We need this to fetch the actual email addresses

st.set_page_config(page_title="AI Risk Analytics", page_icon="🧠", layout="wide")

# Custom CSS for risk badges
st.markdown("""
<style>
    .risk-High { background-color: #fee2e2; color: #991b1b; padding: 4px 8px; border-radius: 4px; font-weight: bold; }
    .risk-Medium { background-color: #fef3c7; color: #92400e; padding: 4px 8px; border-radius: 4px; font-weight: bold; }
    .risk-Low { background-color: #d1fae5; color: #065f46; padding: 4px 8px; border-radius: 4px; font-weight: bold; }
</style>
""", unsafe_allow_html=True)

st.title("🧠 AI Dropout Risk Predictor")
st.markdown("Machine Learning model analyzing real-time attendance and academic performance to predict student risk levels.")

@st.cache_resource
def load_model():
    model_path = 'ml_models/student_risk_model.pkl'
    if os.path.exists(model_path):
        return joblib.load(model_path)
    return None

def get_live_student_stats():
    """Fetches and aggregates real-time stats directly via SQL for the ML model."""
    conn = init_connection()
    if not conn: return pd.DataFrame()
    
    query = """
        SELECT 
            s.student_id AS 'ID', 
            s.full_name AS 'Name',
            COALESCE(AVG(CASE 
                WHEN a.status = 'Present' THEN 100.0 
                ELSE 0.0 END), 0) AS attendance_pct,
            COALESCE(AVG((m.marks_obtained / e.total_marks) * 100), 0) AS avg_marks
        FROM students s
        LEFT JOIN attendance a ON s.student_id = a.student_id
        LEFT JOIN marks m ON s.student_id = m.student_id
        LEFT JOIN exams e ON m.exam_id = e.exam_id
        GROUP BY s.student_id, s.full_name
    """
    df = pd.read_sql(query, conn)
    # Removed conn.close() so Streamlit can maintain the cached connection pool
    return df

# Load the Scikit-learn model
model = load_model()

if model is None:
    st.error("⚠️ AI Model not found. Please run the training script first.")
else:
    with st.spinner("Analyzing student data..."):
        # Fetch data and predict
        df = get_live_student_stats()
        
        if not df.empty:
            # Pass the exact features the model was trained on
            X_live = df[['attendance_pct', 'avg_marks']]
            df['Predicted Risk'] = model.predict(X_live)
            
            # Formatting for display
            df['Attendance'] = df['attendance_pct'].apply(lambda x: f"{x:.1f}%")
            df['Avg Grade'] = df['avg_marks'].apply(lambda x: f"{x:.1f}%")
            
            # Top Metrics (These stay static regardless of the filter)
            high_risk = len(df[df['Predicted Risk'] == 'High Risk'])
            med_risk = len(df[df['Predicted Risk'] == 'Medium Risk'])
            low_risk = len(df[df['Predicted Risk'] == 'Low Risk'])
            
            col1, col2, col3 = st.columns(3)
            col1.metric("🔴 High Risk Students", high_risk)
            col2.metric("🟡 Medium Risk Students", med_risk)
            col3.metric("🟢 Low Risk Students", low_risk)
            
            st.divider()
            
            # Table Header and Filter side-by-side
            h_col1, h_col2 = st.columns([3, 1])
            with h_col1:
                st.subheader("📋 Actionable Intelligence Report")
            with h_col2:
                risk_filter = st.selectbox(
                    "Filter by Risk", 
                    ["All Students", "High Risk", "Medium Risk", "Low Risk"],
                    label_visibility="collapsed"
                )
            
            # Filter the dataframe based on selection before formatting
            display_df = df[['ID', 'Name', 'Attendance', 'Avg Grade', 'Predicted Risk']].copy()
            
            if risk_filter != "All Students":
                display_df = display_df[display_df['Predicted Risk'] == risk_filter]
            
            # Convert risk column to styled HTML badges
            display_df['Predicted Risk'] = display_df['Predicted Risk'].apply(
                lambda x: f'<span class="risk-{x.split()[0]}">{x}</span>'
            )
            
            if not display_df.empty:
                # Render dataframe with HTML parsing enabled
                st.write(display_df.to_html(escape=False, index=False), unsafe_allow_html=True)
                
                # --- NEW EXPORT LOGIC ---
                st.markdown("<br>", unsafe_allow_html=True)
                
                # We use the raw 'df' to generate the CSV so it doesn't include the HTML span tags
                export_df = df[['ID', 'Name', 'Attendance', 'Avg Grade', 'Predicted Risk']].copy()
                if risk_filter != "All Students":
                    export_df = export_df[export_df['Predicted Risk'] == risk_filter]
                    
                csv_data = export_df.to_csv(index=False).encode('utf-8')
                st.download_button(
                    label=f"📥 Download {risk_filter} Report (CSV)",
                    data=csv_data,
                    file_name=f"Risk_Report_{risk_filter.replace(' ', '_')}.csv",
                    mime="text/csv",
                    type="primary"
                )
            else:
                st.info(f"No students currently fall under the '{risk_filter}' category.")
            
            # --- ACTION PANEL: EMAIL ALERTS ---
            if risk_filter in ["High Risk", "All Students"] and st.session_state.role in ["Admin", "Faculty"]:
                st.divider()
                st.subheader("⚠️ Intervention Actions")
                
                high_risk_df = df[df['Predicted Risk'] == 'High Risk']
                
                if not high_risk_df.empty:
                    st.warning(f"There are {len(high_risk_df)} High Risk students requiring intervention.")
                    
                    if st.button("📧 Send Automated Warning Emails", type="primary"):
                        # Fetch actual student emails from the database
                        all_students_meta = get_all_students()
                        
                        with st.spinner("Dispatching emails..."):
                            emails_sent = 0
                            for _, row in high_risk_df.iterrows():
                                # Match the student ID to get their actual email address
                                student_meta = all_students_meta[all_students_meta['ID'] == row['ID']]
                                
                                if not student_meta.empty:
                                    student_email = student_meta.iloc[0]['Email']
                                    
                                    # Trigger the SMTP mailer
                                    success = send_warning_email(
                                        student_name=row['Name'],
                                        student_email=student_email,
                                        attendance_pct=row['Attendance'],
                                        avg_marks=row['Avg Grade']
                                    )
                                    if success:
                                        emails_sent += 1
                                        
                            if emails_sent > 0:
                                st.success(f"✅ Successfully dispatched {emails_sent} warning emails!")
                            else:
                                st.info("No emails were sent (Ensure students have valid, non-example.com email addresses).")
            else:
                st.info(f"No students currently fall under the '{risk_filter}' category.")
            
        else:
            st.info("No student data available for analysis.")

# 1. Check if logged in
if not st.session_state.get("authenticated"):
    st.warning("🔒 Please log in from the main page to access this module.")
    st.stop()

# 2. Block Student Access
if st.session_state.get("role") == "Student":
    st.error("⛔ Access Denied: This module is restricted to Faculty and Administrators.")
    st.stop()


