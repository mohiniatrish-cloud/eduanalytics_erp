import streamlit as st
import datetime
import pandas as pd
import plotly.express as px
from database.queries import (
    get_courses, get_subjects, get_students_for_attendance, 
    submit_attendance, get_all_students, get_student_attendance_history
)

st.set_page_config(page_title="Attendance", page_icon="📅", layout="wide")

# ==========================================
# REUSABLE DASHBOARD FUNCTION
# ==========================================
def render_dashboard(student_id):
    """Generates the Plotly dashboard to avoid duplicate code for Students vs Admins."""
    history_df = get_student_attendance_history(student_id)
    
    if not history_df.empty:
        history_df['Date'] = pd.to_datetime(history_df['Date'])
        
        # --- 1. KPI METRICS ---
        total_classes = len(history_df)
        present_count = len(history_df[history_df['Status'] == 'Present'])
        absent_count = len(history_df[history_df['Status'] == 'Absent'])
        overall_pct = (present_count / total_classes) * 100 if total_classes > 0 else 0
        
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("📅 Total Classes", total_classes)
        m2.metric("✅ Present", f"{present_count}", f"{(present_count/total_classes)*100:.1f}%" if total_classes else "0%")
        m3.metric("❌ Absent", f"{absent_count}", f"{(absent_count/total_classes)*100:.1f}%" if total_classes else "0%", delta_color="off")
        m4.metric("🎯 Overall Attendance", f"{overall_pct:.1f}%")
        
        st.divider()
        
        # --- 2. INTERACTIVE DASHBOARDS (PLOTLY) ---
        chart_col1, chart_col2 = st.columns(2)
        
        with chart_col1:
            st.markdown("##### 🍩 Overall Attendance Split")
            pie_data = pd.DataFrame({'Status': ['Present', 'Absent'], 'Count': [present_count, absent_count]})
            fig_pie = px.pie(
                pie_data, values='Count', names='Status', hole=0.4,
                color='Status', color_discrete_map={'Present': '#10b981', 'Absent': '#ef4444'}
            )
            fig_pie.update_layout(margin=dict(t=20, b=20, l=20, r=20))
            st.plotly_chart(fig_pie, use_container_width=True)
            
        with chart_col2:
            st.markdown("##### 📊 Subject-wise Attendance (%)")
            subj_stats = history_df.groupby('Subject').apply(
                lambda x: (len(x[x['Status'] == 'Present']) / len(x)) * 100
            ).reset_index(name='Attendance %')
            
            fig_bar = px.bar(
                subj_stats, x='Subject', y='Attendance %', 
                color='Attendance %', color_continuous_scale='viridis',
                range_y=[0, 100], text_auto='.1f'
            )
            fig_bar.update_layout(margin=dict(t=20, b=20, l=20, r=20), xaxis_title="", showlegend=False)
            st.plotly_chart(fig_bar, use_container_width=True)
        
        st.divider()
        
        # --- 3. DETAILED MATRIX VIEW ---
        st.markdown("##### 📋 Detailed Record Matrix")
        history_df['Day'] = history_df['Date'].dt.strftime('%a')
        history_df['Formatted Date'] = history_df['Date'].dt.strftime('%d %b %Y')
        
        pivot_df = history_df.pivot_table(
            index=['Formatted Date', 'Day'],
            columns='Subject',
            values='Status',
            aggfunc='first'
        ).reset_index()
        pivot_df.columns.name = None
        
        st.dataframe(pivot_df, use_container_width=True, hide_index=True)
        
    else:
        st.info("No attendance records found for this student.")


st.title("📅 Attendance Management")

# ==========================================
# 1. STUDENT VIEW (No Tabs)
# ==========================================
if st.session_state.role == "Student":
    st.subheader("🎓 My Attendance Dashboard")
    st.info("🔒 Viewing your personal attendance records.")
    
    # Calls the helper function using the logged-in student's ID
    render_dashboard(st.session_state.reference_id)

# ==========================================
# 2. ADMIN / FACULTY VIEW (With Tabs)
# ==========================================
else:
    st.markdown("Monitor and record daily student attendance across all departments.")
    
    tab1, tab2 = st.tabs(["📝 Mark Attendance", "📊 Analytics Dashboard"])

    with tab1:
        with st.container(border=True):
            st.subheader("1. Setup Class Details")
            col1, col2, col3, col4 = st.columns(4)

            with col1:
                class_date = st.date_input("Class Date", value=datetime.date.today(), max_value=datetime.date.today())
            with col2:
                course_list = get_courses()
                course_options = {c['course_name']: c['course_id'] for c in course_list} if course_list else {}
                selected_course = st.selectbox("Course", options=list(course_options.keys()))
            with col3:
                selected_semester = st.number_input("Semester", min_value=1, max_value=8, value=1)
            with col4:
                course_id = course_options.get(selected_course)
                subject_list = get_subjects(course_id, selected_semester)
                subject_options = {s['subject_name']: s['subject_id'] for s in subject_list} if subject_list else {}
                
                if subject_options:
                    selected_subject = st.selectbox("Subject", options=list(subject_options.keys()))
                else:
                    st.selectbox("Subject", ["No subjects found"], disabled=True)
                    selected_subject = None

        if selected_subject:
            students = get_students_for_attendance(course_id, selected_semester)
            
            if not students:
                st.info("No active students found. Register students first.")
            else:
                with st.container(border=True):
                    st.subheader("2. Attendance Roster")
                    
                    with st.form("attendance_form"):
                        attendance_status = {}
                        
                        h_col1, h_col2 = st.columns([1.5, 2])
                        h_col1.markdown("##### 🎓 Student")
                        h_col2.markdown("##### 📍 Status")
                        st.divider()
                        
                        for student in students:
                            r_col1, r_col2 = st.columns([1.5, 2])
                            with r_col1:
                                st.markdown(f"**{student['full_name']}**  \n*(ID: {student['student_id']})*")
                            with r_col2:
                                attendance_status[student['student_id']] = st.radio(
                                    "Status", 
                                    ["Present", "Absent"], 
                                    key=f"att_{student['student_id']}",
                                    horizontal=True,
                                    label_visibility="collapsed"
                                )
                            st.markdown("<hr style='margin: 0.5em 0; opacity: 0.2;'>", unsafe_allow_html=True)
                        
                        submit_btn = st.form_submit_button("💾 Save Attendance Records", type="primary", use_container_width=True)
                        
                        if submit_btn:
                            subject_id = subject_options[selected_subject]
                            attendance_data = [
                                (s_id, subject_id, class_date, status) 
                                for s_id, status in attendance_status.items()
                            ]
                            
                            records_saved = submit_attendance(attendance_data)
                            
                            if records_saved > 0:
                                st.success(f"✅ Successfully saved attendance for {records_saved} students!")
                            else:
                                st.warning("⚠️ No new records saved. Attendance for this class on this date may already exist.")
        else:
            st.info("👈 Configure course and subject details above to load the roster.")

    with tab2:
        students_df = get_all_students()
        
        if not students_df.empty:
            search_query = st.text_input("🔍 Enter Student Name or ID and press Enter", placeholder="e.g., 15 or Aarav")
            
            if search_query:
                students_df['ID_str'] = students_df['ID'].astype(str)
                filtered_students = students_df[
                    students_df['Name'].str.contains(search_query, case=False, na=False) |
                    (students_df['ID_str'] == search_query)
                ]
                
                if len(filtered_students) > 1:
                    st.info("Multiple students found. Please enter the exact ID from the list below:")
                    st.dataframe(filtered_students[['ID', 'Name', 'Course', 'Semester']], hide_index=True)
                    
                elif len(filtered_students) == 1:
                    student = filtered_students.iloc[0]
                    student_id = int(student['ID']) 
                    st.success(f"✅ Viewing Dashboard for: **{student['Name']}** (ID: {student_id})")
                    
                    # Calls the exact same helper function for the Admin's searched student
                    render_dashboard(student_id)
                else:
                    st.error("⚠️ No student found with that Name or ID.")
        else:
            st.warning("No students registered in the system yet.")