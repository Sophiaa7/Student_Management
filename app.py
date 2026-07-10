import streamlit as st
import mysql.connector
from mysql.connector import Error
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="StudentHub", page_icon="🎓", layout="wide")

st.title("🎓 StudentHub")
st.markdown("### Advanced Student Management System")

# Simple Login
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False

if not st.session_state.logged_in:
    st.header("Login")
    col1, col2 = st.columns(2)
    username = col1.text_input("Username", "admin")
    password = col2.text_input("Password", "admin123", type="password")
    if st.button("Login"):
        if username == "admin" and password == "admin123":
            st.session_state.logged_in = True
            st.rerun()
        else:
            st.error("Invalid credentials!")
    st.stop()

# Database Connection
def get_connection():
    try:
        return mysql.connector.connect(
            host="localhost",
            user="root",
            password="",          # ← Your password here
            database="student_management"
        )
    except Error as e:
        st.error(f"❌ {e}")
        return None

# Sidebar
page = st.sidebar.selectbox(
    "Main Menu",
    ["Dashboard", "All Students", "Enrollments", "Performance", 
     "Add Student", "Enroll Student", "Delete Student"]
)

# ===================== PAGES =====================

if page == "Dashboard":
    st.header("📊 Overview Dashboard")
    conn = get_connection()
    if conn:
        col1, col2, col3, col4 = st.columns(4)
        cursor = conn.cursor()
        
        cursor.execute("SELECT COUNT(*) FROM students"); col1.metric("Students", cursor.fetchone()[0])
        cursor.execute("SELECT COUNT(*) FROM enrollments"); col2.metric("Enrollments", cursor.fetchone()[0])
        cursor.execute("SELECT COUNT(DISTINCT course_id) FROM enrollments"); col3.metric("Active Courses", cursor.fetchone()[0])
        cursor.execute("SELECT ROUND(AVG(gpa), 2) FROM student_gpa_view"); col4.metric("Avg GPA", cursor.fetchone()[0] or 0)
        
        # Charts
        gpa_df = pd.read_sql("SELECT gpa FROM student_gpa_view", conn)
        fig1 = px.histogram(gpa_df, x="gpa", title="GPA Distribution")
        st.plotly_chart(fig1, use_container_width=True)
        
        conn.close()

elif page == "All Students":
    st.header("👥 All Students")
    search = st.text_input("🔍 Search by name or email")
    
    conn = get_connection()
    if conn:
        query = "SELECT student_id, first_name, last_name, email, phone, status FROM students"
        if search:
            query += f" WHERE first_name LIKE '%{search}%' OR last_name LIKE '%{search}%' OR email LIKE '%{search}%'"
        df = pd.read_sql(query, conn)
        st.dataframe(df, use_container_width=True)
        conn.close()

elif page == "Enrollments":
    st.header("📚 Enrollments")
    conn = get_connection()
    if conn:
        df = pd.read_sql("""
            SELECT s.first_name, s.last_name, c.course_name, e.grade, 
                   e.semester, e.academic_year, f.first_name as faculty
            FROM enrollments e
            JOIN students s ON e.student_id = s.student_id
            JOIN courses c ON e.course_id = c.course_id
            LEFT JOIN faculty f ON e.faculty_id = f.faculty_id
        """, conn)
        st.dataframe(df, use_container_width=True)
        conn.close()

elif page == "Performance":
    st.header("📈 Academic Performance")
    conn = get_connection()
    if conn:
        df = pd.read_sql("SELECT * FROM student_gpa_view ORDER BY gpa DESC", conn)
        st.dataframe(df, use_container_width=True)
        
        fig = px.bar(df.head(10), x='full_name', y='gpa', 
                    title="Top 10 Students by GPA", color='gpa')
        st.plotly_chart(fig, use_container_width=True)
        conn.close()

elif page == "Add Student":
    st.header("➕ Add New Student")
    with st.form("add_student_form"):
        col1, col2 = st.columns(2)
        first = col1.text_input("First Name *")
        last = col2.text_input("Last Name *")
        email = st.text_input("Email *")
        phone = st.text_input("Phone")
        
        if st.form_submit_button("Add Student"):
            if first and last and email:
                conn = get_connection()
                if conn:
                    cursor = conn.cursor()
                    cursor.execute("""
                        INSERT INTO students (first_name, last_name, email, phone) 
                        VALUES (%s, %s, %s, %s)
                    """, (first, last, email, phone))
                    conn.commit()
                    st.success(f"✅ {first} {last} added successfully!")
                    conn.close()

elif page == "Enroll Student":
    st.header("📝 Enroll Student")
    col1, col2 = st.columns(2)
    student_id = col1.number_input("Student ID", min_value=1)
    course_id = col2.number_input("Course ID", min_value=1)
    faculty_id = st.number_input("Faculty ID", min_value=1)
    semester = st.selectbox("Semester", ["Fall", "Spring", "Summer"])
    year = st.number_input("Academic Year", value=2025)
    
    if st.button("Enroll Now"):
        conn = get_connection()
        if conn:
            cursor = conn.cursor()
            cursor.callproc('EnrollStudent', [student_id, course_id, faculty_id, semester, year])
            conn.commit()
            st.success("✅ Enrollment successful!")
            conn.close()

elif page == "Delete Student":
    st.header("🗑️ Delete Student")
    student_id = st.number_input("Enter Student ID to delete", min_value=1)
    if st.button("Delete Student", type="primary"):
        confirm = st.checkbox("I confirm I want to delete this student (This action cannot be undone)")
        if confirm:
            conn = get_connection()
            if conn:
                cursor = conn.cursor()
                cursor.execute("DELETE FROM students WHERE student_id = %s", (student_id,))
                conn.commit()
                st.success(f"Student ID {student_id} has been deleted.")
                conn.close()

st.sidebar.success("✅ Connected to MySQL")