import streamlit as st
import pandas as pd
import plotly.express as px
import os
import joblib
from database.queries import (
    get_all_students, get_student_profile, 
    get_student_attendance_history, get_student_marks
)

st.set_page_config(page_title="Student Profile", page_icon="🔄", layout="wide")
st.title("🔄 Student Profile")

student_id = None

# --- 1. ROW-LEVEL SECURITY ---
if st.session_state.role == "Student":
    student_id = st.session_state.reference_id
    st.info("🔒 Viewing your personalized academic profile.")
else:
    st.markdown("Search for a student to view their unified academic, personal, and AI risk profile.")
    students_df = get_all_students()
    
    if not students_df.empty:
        search_query = st.text_input("🔍 Search Student by Name or ID and press Enter")
        if search_query:
            students_df['ID_str'] = students_df['ID'].astype(str)
            filtered = students_df[
                students_df['Name'].str.contains(search_query, case=False, na=False) |
                (students_df['ID_str'] == search_query)
            ]
            if len(filtered) == 1:
                student_id = int(filtered.iloc[0]['ID'])
            elif len(filtered) > 1:
                st.info("Multiple matches found. Enter the exact ID from the list below:")
                st.dataframe(filtered[['ID', 'Name', 'Course', 'Semester']], hide_index=True)
            else:
                st.error("⚠️ No student found with that Name or ID.")
    else:
        st.warning("No students registered in the system yet.")

# --- 2. RENDER UNIFIED PROFILE ---
if student_id:
    profile = get_student_profile(student_id)
    
    if profile:
        st.divider()
        # Header
        st.subheader(f"🎓 {profile['Name']}")
        st.caption(f"**ID:** {profile['ID']} | **Course:** {profile['Course']} | **Semester:** {profile['Semester']}")
        
        # Data Extraction
        att_df = get_student_attendance_history(student_id)
        marks_df = get_student_marks(student_id)
        
        att_pct = 0.0
        if not att_df.empty:
            att_pct = (len(att_df[att_df['Status'] == 'Present']) / len(att_df)) * 100
            
        marks_pct = 0.0
        if not marks_df.empty:
            marks_pct = (marks_df['Marks Obtained'] / marks_df['Total Marks']).mean() * 100
        
        # AI Risk Inference
        risk_label = "N/A"
        risk_color = "off"
        model_path = 'ml_models/student_risk_model.pkl'
        
        if os.path.exists(model_path):
            model = joblib.load(model_path)
            features = pd.DataFrame({'attendance_pct': [att_pct], 'avg_marks': [marks_pct]})
            risk_pred = model.predict(features)[0]
            risk_label = risk_pred
            
            if "High" in risk_pred: risk_color = "inverse"
            elif "Low" in risk_pred: risk_color = "normal"
            else: risk_color = "off"
            
        # Top KPI Metrics
        m1, m2, m3 = st.columns(3)
        m1.metric("🎯 Overall Attendance", f"{att_pct:.1f}%", delta="Required: 75%", delta_color="off")
        m2.metric("📈 Avg Academic Score", f"{marks_pct:.1f}%")
        m3.metric("🧠 AI Risk Assessment", risk_label, delta="Live Model Prediction", delta_color=risk_color)
        
        st.divider()
        
        # Personal Details & Performance Charts
        col_info, col_charts = st.columns([1, 2.5])
        
        with col_info:
            with st.container(border=True):
                st.markdown("##### 📋 Personal Info")
                st.markdown(f"**Email:**\n{profile['Email']}")
                st.markdown(f"**Phone:**\n{profile['Phone']}")
                st.markdown(f"**Gender:**\n{profile['Gender']}")
                st.markdown(f"**DOB:**\n{profile['DOB']}")
                st.markdown(f"**Admission Date:**\n{profile['Admission Date']}")
                st.markdown(f"**Status:**\n{profile['Status']}")
            
        with col_charts:
            with st.container(border=True):
                st.markdown("##### 📊 Academic Performance Matrix")
                if not marks_df.empty:
                    marks_df['Score %'] = (marks_df['Marks Obtained'] / marks_df['Total Marks']) * 100
                    fig = px.bar(
                        marks_df, 
                        x='Subject', 
                        y='Score %', 
                        color='Exam', 
                        barmode='group', 
                        range_y=[0,100],
                        text_auto='.1f'
                    )
                    fig.update_layout(margin=dict(t=10, b=10, l=10, r=10), xaxis_title="")
                    st.plotly_chart(fig, use_container_width=True)
                else:
                    st.info("No exam records available to generate performance charts.")