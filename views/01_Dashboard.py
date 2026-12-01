import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import joblib
import os
from database.connection import init_connection
from database.queries import (
    get_student_profile, get_student_attendance_history, get_student_marks
)

@st.cache_resource
def load_risk_model():
    model_path = 'ml_models/student_risk_model.pkl'
    return joblib.load(model_path) if os.path.exists(model_path) else None

def fetch_dashboard_data():
    """Fetches real student stats, attendance trends, and subject averages safely."""
    conn = init_connection()
    if conn is None:
        return pd.DataFrame(), pd.DataFrame(), pd.DataFrame()
    if not conn.is_connected():
        conn.reconnect()

    stats_query = """
        SELECT 
            s.student_id AS ID,
            s.full_name AS Name,
            COALESCE(c.course_name, 'General') AS Course,
            s.current_semester AS Semester,
            COALESCE(att.att_pct, 0) AS attendance_pct,
            COALESCE(mk.avg_marks, 0) AS avg_marks
        FROM students s
        LEFT JOIN courses c ON s.course_id = c.course_id
        LEFT JOIN (
            SELECT student_id, AVG(CASE WHEN status = 'Present' THEN 100.0 ELSE 0.0 END) AS att_pct
            FROM attendance
            GROUP BY student_id
        ) att ON s.student_id = att.student_id
        LEFT JOIN (
            SELECT m.student_id, AVG((m.marks_obtained / e.total_marks) * 100) AS avg_marks
            FROM marks m
            JOIN exams e ON m.exam_id = e.exam_id
            GROUP BY m.student_id
        ) mk ON s.student_id = mk.student_id
    """

    trend_query = """
        SELECT 
            class_date AS Date,
            AVG(CASE WHEN status = 'Present' THEN 100.0 ELSE 0.0 END) AS Attendance
        FROM attendance
        GROUP BY class_date
        ORDER BY class_date ASC
    """

    subject_query = """
        SELECT 
            sub.subject_name AS Subject,
            AVG((m.marks_obtained / e.total_marks) * 100) AS Avg_Score
        FROM marks m
        JOIN subjects sub ON m.subject_id = sub.subject_id
        JOIN exams e ON m.exam_id = e.exam_id
        GROUP BY sub.subject_name
        ORDER BY Avg_Score DESC
    """

    stats_df = pd.read_sql(stats_query, conn)
    trend_df = pd.read_sql(trend_query, conn)
    subj_df = pd.read_sql(subject_query, conn)
    return stats_df, trend_df, subj_df

def render_kpi(label, value, delta, delta_color, accent_class, icon_bg, stroke_hex, fill_rgba, icon_svg, wave_path):
    st.markdown(f"""
<div class="glass-kpi {accent_class}">
<div class="kpi-head">
<div>
<div class="kpi-label">{label}</div>
<div class="kpi-num">{value}</div>
<div class="kpi-delta" style="color:{delta_color};">{delta}</div>
</div>
<div class="kpi-icon-box" style="background:{icon_bg};">{icon_svg}</div>
</div>
<div class="kpi-spark">
<svg viewBox="0 0 220 42" width="100%" height="42" preserveAspectRatio="none">
<path d="{wave_path} L220,42 L0,42 Z" fill="{fill_rgba}" />
<path d="{wave_path}" fill="none" stroke="{stroke_hex}" stroke-width="2.2" />
</svg>
</div>
</div>
""", unsafe_allow_html=True)

# Clean Line SVG Icons
IC_USERS = '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#60A5FA" stroke-width="2"><path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/></svg>'
IC_ALERT = '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#FB7185" stroke-width="2"><path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/><line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/></svg>'
IC_TREND = '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#C084FC" stroke-width="2"><polyline points="23 6 13.5 15.5 8.5 10.5 1 18"/><polyline points="17 6 23 6 23 12"/></svg>'
IC_AWARD = '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#34D399" stroke-width="2"><circle cx="12" cy="8" r="7"/><polyline points="8.21 13.89 7 23 12 20 17 23 15.79 13.88"/></svg>'

# ==========================================
# 1. ADMIN & FACULTY EXECUTIVE DASHBOARD
# ==========================================
if st.session_state.role in ["Admin", "Faculty"]:
    st.markdown(f"""
<div class="exec-header">
<div>
<div class="exec-title">Executive Dashboard</div>
<div class="exec-sub">Real-time overview of institutional performance &amp; AI risk intelligence</div>
</div>
<div class="live-pill"><span class="live-dot"></span> AI Risk Model Active</div>
</div>
""", unsafe_allow_html=True)

    stats_df, trend_df, subj_df = fetch_dashboard_data()
    model = load_risk_model()

    total_students = len(stats_df)
    avg_att = stats_df['attendance_pct'].mean() if total_students > 0 else 0.0
    avg_score = stats_df['avg_marks'].mean() if total_students > 0 else 0.0

    # Run Live AI Risk Inference
    high_cnt = med_cnt = low_cnt = 0
    if not stats_df.empty and model is not None:
        stats_df['Risk'] = model.predict(stats_df[['attendance_pct', 'avg_marks']])
        high_cnt = len(stats_df[stats_df['Risk'] == 'High Risk'])
        med_cnt = len(stats_df[stats_df['Risk'] == 'Medium Risk'])
        low_cnt = len(stats_df[stats_df['Risk'] == 'Low Risk'])
    else:
        stats_df['Risk'] = 'Low Risk'

    # --- ROW 1: 4 GLOWING KPI CARDS ---
    k1, k2, k3, k4 = st.columns(4)
    with k1:
        render_kpi(
            "Total Students", f"{total_students:,}", "Active enrollments", "#60A5FA",
            "kpi-blue", "rgba(59,130,246,0.16)", "#3B82F6", "rgba(59,130,246,0.14)", IC_USERS,
            "M0,32 Q35,28 65,24 T130,18 T185,12 T220,8"
        )
    with k2:
        risk_pct = (high_cnt / total_students * 100) if total_students else 0
        render_kpi(
            "At-Risk Students", f"{high_cnt}", f"{risk_pct:.1f}% require intervention", "#FB7185",
            "kpi-rose", "rgba(244,63,94,0.16)", "#F43F5E", "rgba(244,63,94,0.14)", IC_ALERT,
            "M0,18 Q40,26 85,22 T155,14 T220,24"
        )
    with k3:
        render_kpi(
            "Avg Attendance", f"{avg_att:.1f}%", "Target threshold: 75%", "#C084FC",
            "kpi-purple", "rgba(168,85,247,0.16)", "#A855F7", "rgba(168,85,247,0.14)", IC_TREND,
            "M0,30 Q45,22 90,26 T160,14 T220,10"
        )
    with k4:
        render_kpi(
            "Avg Exam Score", f"{avg_score:.1f}%", "Across graded subjects", "#34D399",
            "kpi-emerald", "rgba(16,185,129,0.16)", "#10B981", "rgba(16,185,129,0.14)", IC_AWARD,
            "M0,34 Q50,24 100,20 T165,15 T220,9"
        )

    st.markdown("<div style='height: 14px;'></div>", unsafe_allow_html=True)

    # --- ROW 2: RISK DISTRIBUTION DONUT + ATTENDANCE TREND AREA CHART ---
    mid_left, mid_right = st.columns([1.05, 1.45])

    with mid_left:
        with st.container(border=True):
            st.markdown('<div class="card-title-row"><span class="card-title">Risk Distribution</span></div>', unsafe_allow_html=True)
            if total_students > 0:
                fig_donut = go.Figure(data=[go.Pie(
                    labels=['High Risk', 'Medium Risk', 'Low Risk'],
                    values=[high_cnt, med_cnt, low_cnt],
                    hole=0.68,
                    marker=dict(colors=['#F43F5E', '#F59E0B', '#10B981'], line=dict(color='#131A30', width=3)),
                    textinfo='none',
                    hovertemplate="<b>%{label}</b><br>Students: %{value} (%{percent})<extra></extra>"
                )])
                fig_donut.add_annotation(
                    text=f"<b>{total_students}</b><br><span style='font-size:12px;color:#94A3B8;'>Total Students</span>",
                    x=0.5, y=0.5, font=dict(size=24, color="#F8FAFC", family="Plus Jakarta Sans"), showarrow=False
                )
                fig_donut.update_layout(
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    margin=dict(t=10, b=10, l=10, r=10),
                    height=265,
                    legend=dict(
                        orientation="v", yanchor="middle", y=0.5, xanchor="left", x=0.92,
                        font=dict(color="#CBD5E1", size=13)
                    )
                )
                st.plotly_chart(fig_donut, use_container_width=True)
            else:
                st.info("No student data available for risk distribution.")

    with mid_right:
        with st.container(border=True):
            st.markdown('<div class="card-title-row"><span class="card-title">Attendance Trend</span></div>', unsafe_allow_html=True)
            if not trend_df.empty:
                trend_df['Date'] = pd.to_datetime(trend_df['Date'])
                # Group by week if there are many days to keep the curve clean
                if len(trend_df) > 10:
                    trend_df['Period'] = trend_df['Date'].dt.to_period('W').apply(lambda r: r.start_time.strftime('%d %b'))
                    plot_trend = trend_df.groupby('Period', sort=False)['Attendance'].mean().reset_index()
                    x_col = 'Period'
                else:
                    trend_df['Label'] = trend_df['Date'].dt.strftime('%d %b')
                    plot_trend = trend_df
                    x_col = 'Label'

                fig_area = go.Figure()
                fig_area.add_trace(go.Scatter(
                    x=plot_trend[x_col],
                    y=plot_trend['Attendance'],
                    mode='lines+markers+text',
                    text=[f"{v:.0f}%" for v in plot_trend['Attendance']],
                    textposition="top center",
                    textfont=dict(color="#CBD5E1", size=11),
                    line=dict(color='#3B82F6', width=3, shape='spline'),
                    marker=dict(size=8, color='#60A5FA', line=dict(color='#0B1020', width=2)),
                    fill='tozeroy',
                    fillcolor='rgba(59, 130, 246, 0.16)',
                    hovertemplate="<b>%{x}</b><br>Avg Attendance: %{y:.1f}%<extra></extra>"
                ))
                fig_area.update_layout(
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    margin=dict(t=22, b=10, l=10, r=15),
                    height=265,
                    xaxis=dict(showgrid=False, color="#94A3B8"),
                    yaxis=dict(range=[0, 108], showgrid=True, gridcolor="rgba(148,163,184,0.1)", color="#94A3B8", ticksuffix="%"),
                    showlegend=False
                )
                st.plotly_chart(fig_area, use_container_width=True)
            else:
                st.info("Log attendance records to populate the trend chart.")

    st.markdown("<div style='height: 14px;'></div>", unsafe_allow_html=True)

    # --- ROW 3: AT-RISK WATCHLIST + SUBJECT PERFORMANCE & QUICK ACCESS ---
    bot_left, bot_right = st.columns([1.25, 1.25])

    with bot_left:
        with st.container(border=True):
            h1, h2 = st.columns([3, 1])
            with h1:
                st.markdown('<div class="card-title">At-Risk Students Watchlist</div>', unsafe_allow_html=True)
            with h2:
                st.page_link("views/06_Risk_Analytics.py", label="View All →")

            at_risk_df = stats_df[stats_df['Risk'].isin(['High Risk', 'Medium Risk'])].sort_values(by=['attendance_pct', 'avg_marks']).head(5)

            if not at_risk_df.empty:
                avatar_colors = ["#6366F1", "#EC4899", "#0EA5E9", "#8B5CF6", "#F59E0B"]
                rows_html = ""
                for idx, (_, row) in enumerate(at_risk_df.iterrows()):
                    initials = "".join([w[0] for w in str(row['Name']).split()[:2]]).upper()
                    av_bg = avatar_colors[idx % len(avatar_colors)]
                    is_high = row['Risk'] == 'High Risk'
                    bar_color = "#F43F5E" if is_high else "#F59E0B"
                    risk_tag = "High" if is_high else "Medium"
                    att_val = row['attendance_pct']
                    rows_html += f'<div class="risk-row">'
                    rows_html += f'<div class="avatar-circle" style="background:{av_bg};">{initials}</div>'
                    rows_html += f'<div class="risk-info"><div class="risk-name">{row["Name"]}</div><div class="risk-meta">{row["Course"]} • Sem {row["Semester"]} • Avg {row["avg_marks"]:.0f}%</div></div>'
                    rows_html += f'<div class="bar-wrap"><div class="bar-label"><span style="color:{bar_color};font-weight:600;">{risk_tag}</span><span>{att_val:.0f}% Att</span></div><div class="bar-track"><div class="bar-fill" style="width:{min(100, max(8, att_val)):.0f}%;background:{bar_color};"></div></div></div>'
                    rows_html += '</div>'
                st.markdown(rows_html, unsafe_allow_html=True)
            else:
                st.success("All students are currently in the Low Risk category.")

    with bot_right:
        with st.container(border=True):
            h1, h2 = st.columns([3, 1])
            with h1:
                st.markdown('<div class="card-title">Subject Performance Overview</div>', unsafe_allow_html=True)
            with h2:
                st.page_link("views/05_Exams.py", label="Gradebook →")

            if not subj_df.empty:
                bar_palette = ["#6366F1", "#3B82F6", "#10B981", "#A855F7", "#F59E0B"]
                subj_html = ""
                for idx, (_, row) in enumerate(subj_df.head(4).iterrows()):
                    score = row['Avg_Score']
                    color = bar_palette[idx % len(bar_palette)]
                    subj_html += f'<div style="margin-bottom: 14px;">'
                    subj_html += f'<div style="display:flex;justify-content:space-between;font-size:0.84rem;margin-bottom:5px;"><span style="color:#E2E8F0;font-weight:500;">{row["Subject"]}</span><span style="color:{color};font-weight:700;">{score:.1f}%</span></div>'
                    subj_html += f'<div class="bar-track" style="height:8px;"><div class="bar-fill" style="width:{min(100, score):.0f}%;background:{color};"></div></div>'
                    subj_html += '</div>'
                st.markdown(subj_html, unsafe_allow_html=True)
            else:
                st.info("Enter exam scores to view subject averages.")

            st.markdown("<div style='height: 6px;'></div>", unsafe_allow_html=True)
            q1, q2 = st.columns(2)
            with q1:
                st.page_link("views/04_Attendance.py", label="Mark Attendance →")
            with q2:
                st.page_link("views/02_Students.py", label="Student Directory →")

# ==========================================
# 2. STUDENT PERSONAL DASHBOARD
# ==========================================
elif st.session_state.role == "Student":
    student_id = st.session_state.reference_id
    profile = get_student_profile(student_id)
    att_df = get_student_attendance_history(student_id)
    marks_df = get_student_marks(student_id)

    name = profile['Name'] if profile else st.session_state.username
    subtitle = f"{profile['Course']} • Semester {profile['Semester']} • Personal Academic Overview" if profile else "Personal Academic Overview"

    st.markdown(f"""
<div class="exec-header">
<div>
<div class="exec-title">Welcome back, {name}</div>
<div class="exec-sub">{subtitle}</div>
</div>
<div class="live-pill"><span class="live-dot"></span> Student Portal Active</div>
</div>
""", unsafe_allow_html=True)

    att_pct = (len(att_df[att_df['Status'] == 'Present']) / len(att_df)) * 100 if not att_df.empty else 0.0
    avg_marks = ((marks_df['Marks Obtained'] / marks_df['Total Marks']).mean() * 100) if not marks_df.empty else 0.0
    total_classes = len(att_df)

    k1, k2, k3 = st.columns(3)
    with k1:
        render_kpi(
            "Overall Attendance", f"{att_pct:.1f}%",
            "On track (≥75%)" if att_pct >= 75 else "Below 75% threshold",
            "#34D399" if att_pct >= 75 else "#FB7185",
            "kpi-emerald" if att_pct >= 75 else "kpi-rose",
            "rgba(16,185,129,0.16)" if att_pct >= 75 else "rgba(244,63,94,0.16)",
            "#10B981" if att_pct >= 75 else "#F43F5E",
            "rgba(16,185,129,0.14)" if att_pct >= 75 else "rgba(244,63,94,0.14)",
            IC_TREND, "M0,30 Q50,20 110,22 T220,10"
        )
    with k2:
        render_kpi(
            "Average Exam Score", f"{avg_marks:.1f}%", "Across graded exams", "#60A5FA",
            "kpi-blue", "rgba(59,130,246,0.16)", "#3B82F6", "rgba(59,130,246,0.14)",
            IC_AWARD, "M0,32 Q60,24 120,18 T220,11"
        )
    with k3:
        render_kpi(
            "Classes Logged", f"{total_classes}", "Current semester", "#C084FC",
            "kpi-purple", "rgba(168,85,247,0.16)", "#A855F7", "rgba(168,85,247,0.14)",
            IC_USERS, "M0,28 Q70,22 140,16 T220,12"
        )

    st.markdown("<div style='height: 14px;'></div>", unsafe_allow_html=True)
    sc1, sc2 = st.columns(2)

    with sc1:
        with st.container(border=True):
            st.markdown('<div class="card-title-row"><span class="card-title">My Attendance Split</span></div>', unsafe_allow_html=True)
            if not att_df.empty:
                present_c = len(att_df[att_df['Status'] == 'Present'])
                absent_c = len(att_df[att_df['Status'] == 'Absent'])
                fig_s = go.Figure(data=[go.Pie(
                    labels=['Present', 'Absent'], values=[present_c, absent_c], hole=0.68,
                    marker=dict(colors=['#10B981', '#F43F5E'], line=dict(color='#131A30', width=3)),
                    textinfo='none'
                )])
                fig_s.add_annotation(
                    text=f"<b>{att_pct:.0f}%</b><br><span style='font-size:12px;color:#94A3B8;'>Present</span>",
                    x=0.5, y=0.5, font=dict(size=24, color="#F8FAFC"), showarrow=False
                )
                fig_s.update_layout(
                    paper_bgcolor='rgba(0,0,0,0)', margin=dict(t=10, b=10, l=10, r=10), height=250,
                    legend=dict(font=dict(color="#CBD5E1"))
                )
                st.plotly_chart(fig_s, use_container_width=True)
            else:
                st.info("No attendance records found.")

    with sc2:
        with st.container(border=True):
            st.markdown('<div class="card-title-row"><span class="card-title">My Subject Scores</span></div>', unsafe_allow_html=True)
            if not marks_df.empty:
                marks_df['Score %'] = (marks_df['Marks Obtained'] / marks_df['Total Marks']) * 100
                subj_avg = marks_df.groupby('Subject')['Score %'].mean().reset_index()
                fig_b = go.Figure(data=[go.Bar(
                    x=subj_avg['Subject'], y=subj_avg['Score %'],
                    marker_color='#6366F1',
                    text=[f"{v:.0f}%" for v in subj_avg['Score %']],
                    textposition='outside', textfont=dict(color='#E2E8F0')
                )])
                fig_b.update_layout(
                    paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
                    margin=dict(t=20, b=10, l=10, r=10), height=250,
                    xaxis=dict(color="#94A3B8"),
                    yaxis=dict(range=[0, 112], gridcolor="rgba(148,163,184,0.1)", color="#94A3B8", ticksuffix="%")
                )
                st.plotly_chart(fig_b, use_container_width=True)
            else:
                st.info("No exam marks recorded yet.")