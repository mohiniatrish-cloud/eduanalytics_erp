import streamlit as st
import pandas as pd
from database.queries import (
    get_courses, get_subjects, get_students_for_attendance, 
    get_all_students, get_exams, submit_marks, get_student_marks, get_class_marks
)

st.set_page_config(page_title="Exams & Marks", page_icon="📝", layout="wide")
st.title("📝 Exams & Marks Management")

# ==========================================
# 1. STUDENT VIEW (No Tabs)
# ==========================================
if st.session_state.role == "Student":
    st.subheader("🎓 My Academic Report")
    st.info("🔒 Viewing your personal exam scores.")
    
    student_id = st.session_state.reference_id
    marks_df = get_student_marks(student_id)
    
    if not marks_df.empty:
        marks_df['Percentage'] = (marks_df['Marks Obtained'] / marks_df['Total Marks']) * 100
        marks_df['Percentage'] = marks_df['Percentage'].round(1).astype(str) + '%'
        
        st.dataframe(marks_df, use_container_width=True, hide_index=True)
    else:
        st.info("No exam marks found for your profile.")

# ==========================================
# 2. ADMIN / FACULTY VIEW (With Tabs)
# ==========================================
else:
    st.markdown("Record and analyze student academic performance.")
    
    tab1, tab2 = st.tabs(["✍️ Enter Marks", "📊 Class Gradebook"])

    with tab1:
        with st.container(border=True):
            st.subheader("1. Class & Exam Details")
            col1, col2, col3, col4 = st.columns(4)

            with col1:
                exam_list = get_exams()
                exam_options = {f"{e['exam_name']} (Out of {e['total_marks']})": e for e in exam_list} if exam_list else {}
                selected_exam_label = st.selectbox("Select Exam", options=list(exam_options.keys()))
                selected_exam = exam_options.get(selected_exam_label)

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

        if selected_subject and selected_exam:
            students = get_students_for_attendance(course_id, selected_semester)
            
            if not students:
                st.info("No active students found. Register students first.")
            else:
                with st.container(border=True):
                    st.subheader(f"2. Enter Marks for {selected_subject}")
                    
                    search_query = st.text_input("🔍 Search specific student by Name or ID (Leave blank to view entire class)")
                    
                    if search_query:
                        students = [s for s in students if search_query.lower() in s['full_name'].lower() or search_query == str(s['student_id'])]
                    
                    if not students:
                        st.warning("⚠️ No student found matching that search in this class.")
                    else:
                        with st.form("marks_form"):
                            marks_input = {}
                            max_marks = selected_exam['total_marks']
                            
                            h_col1, h_col2 = st.columns([2, 1])
                            h_col1.markdown("##### 🎓 Student")
                            h_col2.markdown(f"##### 💯 Marks (Max: {max_marks})")
                            st.divider()
                            
                            for student in students:
                                r_col1, r_col2 = st.columns([2, 1])
                                with r_col1:
                                    st.markdown(f"**{student['full_name']}** *(ID: {student['student_id']})*")
                                with r_col2:
                                    marks_input[student['student_id']] = st.number_input(
                                        "Marks", 
                                        min_value=0.0, 
                                        max_value=float(max_marks), 
                                        step=0.5,
                                        value=None,  # <-- FIX: Makes the input completely blank by default
                                        key=f"mark_{student['student_id']}",
                                        label_visibility="collapsed"
                                    )
                                st.markdown("<hr style='margin: 0.2em 0; opacity: 0.1;'>", unsafe_allow_html=True)
                            
                            submit_btn = st.form_submit_button("💾 Save Marks", type="primary", use_container_width=True)
                            
                            if submit_btn:
                                subject_id = subject_options[selected_subject]
                                exam_id = selected_exam['exam_id']
                                
                                # FIX: Only extract data if the teacher actually typed a number in the box
                                marks_data = [
                                    (s_id, subject_id, exam_id, mark) 
                                    for s_id, mark in marks_input.items()
                                    if mark is not None 
                                ]
                                
                                if not marks_data:
                                    st.warning("⚠️ No marks were entered. Please type a score before saving.")
                                else:
                                    records_saved = submit_marks(marks_data)
                                    if records_saved > 0:
                                        st.success(f"✅ {records_saved} student records updated successfully!")

    with tab2:
        with st.container(border=True):
            st.subheader("📊 Class Gradebook Dashboard")
            st.markdown("Filter by exam and class to view a comprehensive results matrix.")
            
            f_col1, f_col2, f_col3 = st.columns(3)
            
            with f_col1:
                view_exam_list = get_exams()
                view_exam_options = {e['exam_name']: e['exam_id'] for e in view_exam_list} if view_exam_list else {}
                selected_view_exam = st.selectbox("🎯 Filter by Exam", options=list(view_exam_options.keys()), key="view_exam")
                
            with f_col2:
                selected_view_course = st.selectbox("📚 Filter by Course", options=list(course_options.keys()), key="view_course")
                
            with f_col3:
                selected_view_sem = st.number_input("📅 Filter by Semester", min_value=1, max_value=8, value=1, key="view_sem")
                
            st.divider()
            
            if selected_view_exam and selected_view_course:
                exam_id = view_exam_options[selected_view_exam]
                course_id = course_options[selected_view_course]
                
                class_marks_df = get_class_marks(exam_id, course_id, selected_view_sem)
                
                if not class_marks_df.empty:
                    gradebook_df = class_marks_df.pivot_table(
                        index=['Student ID', 'Name'],
                        columns='Subject',
                        values='Marks',
                        aggfunc='first'
                    ).reset_index()
                    
                    gradebook_df.columns.name = None
                    st.dataframe(gradebook_df, use_container_width=True, hide_index=True)
                    st.caption(f"Showing results for {len(gradebook_df)} students.")
                    
                    # CSV Export Button
                    st.markdown("<br>", unsafe_allow_html=True)
                    csv_data = gradebook_df.to_csv(index=False).encode('utf-8')
                    st.download_button(
                        label="📥 Download Class Gradebook (CSV)",
                        data=csv_data,
                        file_name=f"Class_Gradebook_Sem{selected_view_sem}.csv",
                        mime="text/csv",
                        type="primary"
                    )
                else:
                    st.info("No marks have been recorded for this specific class and exam combination yet.")
                