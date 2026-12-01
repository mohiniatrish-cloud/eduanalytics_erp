import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import streamlit as st

def send_warning_email(student_name, student_email, attendance_pct, avg_marks):
    """Sends an automated warning email to a high-risk student."""
    
    # ⚠️ Replace these with a real Gmail address and an App Password
    sender_email = "your_test_email@gmail.com" 
    sender_password = "your_16_digit_app_password" 
    
    # Do not send if email is missing or dummy
    if not student_email or "@example.com" in student_email:
        return False
    
    msg = MIMEMultipart()
    msg['From'] = sender_email
    msg['To'] = student_email
    msg['Subject'] = "URGENT: Academic Risk Alert - EduAnalytics ERP"
    
    body = f"""
    Dear {student_name},
    
    This is an automated alert from the EduAnalytics Administration System.
    
    Our predictive analytics model has flagged your academic profile as HIGH RISK for the current semester based on the following metrics:
    - Current Attendance: {attendance_pct}
    - Average Grades: {avg_marks}
    
    University policy requires maintaining a minimum 75% attendance and passing academic grades. Please schedule a meeting with your Faculty Advisor immediately to discuss an academic recovery plan.
    
    Regards,
    Office of Academic Administration
    """
    
    msg.attach(MIMEText(body, 'plain'))
    
    try:
        # Connect to Gmail's SMTP server
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(sender_email, sender_password)
        server.sendmail(sender_email, student_email, msg.as_string())
        server.quit()
        return True
    except Exception as e:
        print(f"SMTP Error: {e}")
        return False