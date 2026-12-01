import streamlit as st
import bcrypt
from database.queries import get_all_users

st.set_page_config(page_title="EduAnalytics ERP", page_icon="🎓", layout="wide")

from utils.styles import apply_modern_ui

st.set_page_config(page_title="EduAnalytics ERP", page_icon="🎓", layout="wide")
apply_modern_ui()

# 1. Initialize Security Session State
if "authenticated" not in st.session_state:
    st.session_state.authenticated = False
    st.session_state.role = None
    st.session_state.username = None
    st.session_state.reference_id = None

# 2. Login Gateway
if not st.session_state.authenticated:
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.title("🔐 EduAnalytics ERP")
        st.markdown("Please sign in to access the system.")
        
        with st.container(border=True):
            with st.form("login_form"):
                username_input = st.text_input("Username")
                password_input = st.text_input("Password", type="password")
                submit_btn = st.form_submit_button("Login", type="primary", use_container_width=True)
                
                if submit_btn:
                    users = get_all_users()
                    user_dict = {u['username']: u for u in users}
                    
                    if username_input in user_dict:
                        stored_hash = user_dict[username_input]['password_hash'].encode('utf-8')
                        if bcrypt.checkpw(password_input.encode('utf-8'), stored_hash):
                            st.session_state.authenticated = True
                            st.session_state.role = user_dict[username_input]['role']
                            st.session_state.username = username_input
                            st.session_state.reference_id = user_dict[username_input]['reference_id']
                            st.rerun()
                        else:
                            st.error("❌ Incorrect password.")
                    else:
                        st.error("❌ Username not found.")

# 3. Dynamic Navigation Router
else:
    # Define all available page objects
    dashboard = st.Page("views/01_Dashboard.py", title="Dashboard", icon="🏠", default=True)
    students = st.Page("views/02_Students.py", title="Students", icon="🎓")
    faculty = st.Page("views/03_Faculty.py", title="Faculty", icon="👨‍🏫")
    attendance = st.Page("views/04_Attendance.py", title="Attendance", icon="📅")
    exams = st.Page("views/05_Exams.py", title="Exams", icon="📝")
    risk_analytics = st.Page("views/06_Risk_Analytics.py", title="Risk Analytics", icon="🧠")
    student_profile = st.Page("views/07_Student_360.py", title="Student 360°", icon="🔄")

    # Build the sidebar array based strictly on the user's role
    if st.session_state.role == "Admin":
        pages = [dashboard, students, faculty, attendance, exams, risk_analytics]
        
    elif st.session_state.role == "Faculty":
        # Faculty cannot manage other faculty
        pages = [dashboard, students, attendance, exams, risk_analytics, student_profile]
        
    elif st.session_state.role == "Student":
        # Students only see their dashboard, attendance, and exams
        pages = [dashboard, attendance, exams, student_profile]
    


    # Initialize the navigation
    pg = st.navigation(pages)

    # Render the user profile and logout button at the bottom of the sidebar
    with st.sidebar:
        st.markdown("""
<div class="brand-box">
<div class="brand-logo">
<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#FFFFFF" stroke-width="2.2"><path d="M22 10v6M2 10l10-5 10 5-10 5z"/><path d="M6 12v5c3 3 9 3 12 0v-5"/></svg>
</div>
<div>
<div style="font-family:'Plus Jakarta Sans',sans-serif;font-size:1.08rem;font-weight:800;color:#F8FAFC;line-height:1.1;">EduAnalytics</div>
<div style="font-size:0.72rem;color:#818CF8;font-weight:600;letter-spacing:0.06em;">ERP SUITE</div>
</div>
</div>
""", unsafe_allow_html=True)

        initials = st.session_state.username[:2].upper()
        st.markdown(f"""
<div class="user-card">
<div class="avatar-circle" style="background:linear-gradient(135deg,#6366F1,#EC4899);">{initials}</div>
<div>
<div style="font-size:0.88rem;font-weight:700;color:#F8FAFC;line-height:1.2;">{st.session_state.username}</div>
<div style="font-size:0.74rem;color:#94A3B8;">{st.session_state.role}</div>
</div>
</div>
""", unsafe_allow_html=True)

        if st.button("Sign Out", use_container_width=True):
            st.session_state.authenticated = False
            st.session_state.role = None
            st.session_state.username = None
            st.session_state.reference_id = None
            st.rerun()

    # Execute the selected page
    pg.run()