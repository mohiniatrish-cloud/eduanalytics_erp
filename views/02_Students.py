import streamlit as st
import datetime
from database.queries import add_student, get_courses, get_all_students

st.set_page_config(page_title="Student Management", page_icon="🧑‍🎓", layout="wide")

# 1. Define the Popup Window function
@st.dialog("✅ Registration Successful")
def show_success_popup(name):
    st.write(f"Student **{name}** has been securely added to the database.")
    if st.button("Close"):
        st.rerun()

st.title("🧑‍🎓 Student Management")

# Create tabs
tab1, tab2 = st.tabs(["Add New Student", "View Students"])

with tab1:
    st.subheader("Student Registration Form")
    
    course_list = get_courses()
    course_options = {course['course_name']: course['course_id'] for course in course_list}
    
    # 2. Form container
    with st.form("registration_form", clear_on_submit=False):
        col1, col2 = st.columns(2)
        
        with col1:
            full_name = st.text_input("Full Name")
            email = st.text_input("Email Address")
            phone = st.text_input("Phone Number")
            gender = st.selectbox("Gender", ["Male", "Female", "Other"])
            
        with col2:
            dob = st.date_input(
                "Date of Birth", 
                value=datetime.date(2005, 1, 1),
                min_value=datetime.date(1950, 1, 1),
                max_value=datetime.date.today()
            )
            course_name = st.selectbox("Select Course", list(course_options.keys()))
            semester = st.number_input("Current Semester", min_value=1, max_value=8, value=1)
            admission_date = st.date_input("Admission Date", value=datetime.date.today())
            
        submit_button = st.form_submit_button("Register Student")
        
        if submit_button:
            # 3. Strict Validation: Ensure no text fields are left blank
            if not full_name.strip() or not email.strip() or not phone.strip():
                st.error("⚠️ All columns must be filled! Please complete the entire form.")
            else:
                course_id = course_options[course_name]
                student_data = (full_name, email, phone, gender, dob, course_id, semester, admission_date)
                
                # 4. Trigger the popup if database insertion is successful
                if add_student(student_data):
                    show_success_popup(full_name)

with tab2:
    st.subheader("Registered Students Directory")
    
    students_df = get_all_students()
    
    if not students_df.empty:
        search_query = st.text_input("Search student by name or email")
        if search_query:
            filtered_df = students_df[
                students_df['Name'].str.contains(search_query, case=False, na=False) |
                students_df['Email'].str.contains(search_query, case=False, na=False)
            ]
        else:
            filtered_df = students_df

        st.dataframe(filtered_df, use_container_width=True)
        st.caption(f"Total registered students: {len(filtered_df)}")
    else:
        st.info("No students found in the database. Use Tab 1 to register a new student.")

# 1. Check if logged in
if not st.session_state.get("authenticated"):
    st.warning("🔒 Please log in from the main page to access this module.")
    st.stop()

# 2. Block Student Access
if st.session_state.get("role") == "Student":
    st.error("⛔ Access Denied: This module is restricted to Faculty and Administrators.")
    st.stop()