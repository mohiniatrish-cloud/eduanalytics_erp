import streamlit as st
import datetime
from database.queries import add_faculty, get_departments, get_all_faculty

st.set_page_config(page_title="Faculty Management", page_icon="👨‍🏫", layout="wide")

@st.dialog("✅ Registration Successful")
def show_success_popup(name):
    st.write(f"Professor **{name}** has been securely added to the database.")
    if st.button("Close"):
        st.rerun()

st.title("👨‍🏫 Faculty Management")

tab1, tab2 = st.tabs(["Add New Faculty", "View Faculty"])

with tab1:
    st.subheader("Faculty Registration Form")
    
    dept_list = get_departments()
    dept_options = {dept['dept_name']: dept['dept_id'] for dept in dept_list}
    
    with st.form("faculty_registration_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        
        with col1:
            full_name = st.text_input("Full Name")
            email = st.text_input("Email Address")
            phone = st.text_input("Phone Number")
            
        with col2:
            dept_name = st.selectbox("Department", list(dept_options.keys()))
            designation = st.selectbox("Designation", ["Assistant Professor", "Associate Professor", "Professor", "HOD", "Guest Faculty"])
            joining_date = st.date_input("Joining Date", value=datetime.date.today())
            
        submit_button = st.form_submit_button("Register Faculty")
        
        if submit_button:
            if not full_name.strip() or not email.strip() or not phone.strip():
                st.error("⚠️ All columns must be filled! Please complete the entire form.")
            else:
                dept_id = dept_options[dept_name]
                faculty_data = (full_name, email, phone, dept_id, designation, joining_date)
                
                if add_faculty(faculty_data):
                    show_success_popup(full_name)

with tab2:
    st.subheader("Registered Faculty Directory")
    
    faculty_df = get_all_faculty()
    
    if not faculty_df.empty:
        search_query = st.text_input("Search faculty by name or email")
        if search_query:
            filtered_df = faculty_df[
                faculty_df['Name'].str.contains(search_query, case=False, na=False) |
                faculty_df['Email'].str.contains(search_query, case=False, na=False)
            ]
        else:
            filtered_df = faculty_df

        st.dataframe(filtered_df, use_container_width=True)
    else:
        st.info("No faculty found in the database. Use Tab 1 to register a new member.")

# 1. Check if logged in
if not st.session_state.get("authenticated"):
    st.warning("🔒 Please log in from the main page to access this module.")
    st.stop()

# 2. Block Student Access
if st.session_state.get("role") == "Student":
    st.error("⛔ Access Denied: This module is restricted to Faculty and Administrators.")
    st.stop()