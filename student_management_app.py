import mysql.connector
from mysql.connector import Error
import os
from datetime import date

# ==================== DATABASE CONNECTION ====================
def get_connection():
    try:
        connection = mysql.connector.connect(
            host='localhost',
            user='root',
            password='Ade19777@',           # ← Put your MySQL password here
            database='student_management'
        )
        return connection
    except Error as e:
        print(f"\n❌ Database connection failed: {e}")
        return None

# ==================== HELPER FUNCTIONS ====================
def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def print_header(title):
    clear_screen()
    print("="*60)
    print(f"          {title}")
    print("="*60)

# ==================== MAIN MENU ====================
def main_menu():
    while True:
        print_header("STUDENT MANAGEMENT SYSTEM")
        print("1. View All Students")
        print("2. View Student Details & Courses")
        print("3. View GPA Report")
        print("4. Add New Student")
        print("5. Enroll Student in Course")
        print("6. Update Grade")
        print("7. Delete Student")
        print("8. Students on Probation")
        print("9. Exit")
        print("="*60)
        
        choice = input("\nEnter your choice (1-9): ").strip()
        
        if choice == '1':
            view_all_students()
        elif choice == '2':
            view_student_courses()
        elif choice == '3':
            view_gpa_report()
        elif choice == '4':
            add_new_student()
        elif choice == '5':
            enroll_student()
        elif choice == '6':
            update_grade()
        elif choice == '7':
            delete_student()
        elif choice == '8':
            view_probation_students()
        elif choice == '9':
            print("\n👋 Thank you for using the Student Management System!")
            break
        else:
            print("❌ Invalid option! Please choose 1-9.")

        input("\nPress Enter to continue...")

# ==================== CORE FUNCTIONS ====================

def view_all_students():
    print_header("ALL STUDENTS")
    conn = get_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT student_id, first_name, last_name, status FROM students ORDER BY last_name")
            students = cursor.fetchall()
            for s in students:
                print(f"ID: {s[0]:<4} | {s[1]} {s[2]:<20} | Status: {s[3]}")
        except Error as e:
            print(f"Error: {e}")
        finally:
            conn.close()

def view_student_courses():
    try:
        sid = int(input("Enter Student ID: "))
        print_header(f"COURSES FOR STUDENT ID {sid}")
        conn = get_connection()
        if conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT c.course_code, c.course_name, e.grade, e.semester, e.academic_year 
                FROM enrollments e
                JOIN courses c ON e.course_id = c.course_id
                WHERE e.student_id = %s
            """, (sid,))
            rows = cursor.fetchall()
            if rows:
                for row in rows:
                    print(f"{row[0]} - {row[1]:<35} | Grade: {row[2]} | {row[3]} {row[4]}")
            else:
                print("No courses found.")
    except:
        print("❌ Invalid Student ID!")

def view_gpa_report():
    print_header("GPA REPORT")
    conn = get_connection()
    if conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM student_gpa_view ORDER BY gpa DESC")
        for row in cursor.fetchall():
            print(f"{row[1]:<25} | Courses: {row[2]} | GPA: {row[3]:.2f} | Status: {row[4]}")
        conn.close()

def add_new_student():
    print_header("ADD NEW STUDENT")
    first_name = input("First Name: ").strip()
    last_name = input("Last Name: ").strip()
    email = input("Email: ").strip()
    
    conn = get_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO students (first_name, last_name, email) 
                VALUES (%s, %s, %s)
            """, (first_name, last_name, email))
            conn.commit()
            print(f"✅ Student '{first_name} {last_name}' added successfully!")
        except Error as e:
            print(f"❌ Error adding student: {e}")
        finally:
            conn.close()

def enroll_student():
    print_header("ENROLL STUDENT")
    try:
        student_id = int(input("Student ID: "))
        course_id = int(input("Course ID: "))
        faculty_id = int(input("Faculty ID: "))
        semester = input("Semester (Fall/Spring/Summer): ").strip()
        year = int(input("Academic Year: "))
        
        conn = get_connection()
        if conn:
            cursor = conn.cursor()
            cursor.callproc('EnrollStudent', [student_id, course_id, faculty_id, semester, year])
            conn.commit()
            print("✅ Enrollment successful!")
    except Exception as e:
        print(f"❌ Error: {e}")

def update_grade():
    print_header("UPDATE GRADE")
    try:
        enrollment_id = int(input("Enrollment ID: "))
        grade = input("New Grade (A+, A, B+, etc.): ").upper().strip()
        
        conn = get_connection()
        if conn:
            cursor = conn.cursor()
            cursor.execute("UPDATE enrollments SET grade = %s WHERE enrollment_id = %s", (grade, enrollment_id))
            conn.commit()
            print("✅ Grade updated successfully!")
    except:
        print("❌ Invalid input!")

def delete_student():
    print_header("DELETE STUDENT")
    try:
        student_id = int(input("Enter Student ID to delete: "))
        confirm = input(f"Are you sure you want to delete student {student_id}? (yes/no): ").lower()
        if confirm == 'yes':
            conn = get_connection()
            if conn:
                cursor = conn.cursor()
                cursor.execute("DELETE FROM students WHERE student_id = %s", (student_id,))
                conn.commit()
                print("✅ Student deleted successfully!")
    except:
        print("❌ Operation cancelled or invalid ID.")

def view_probation_students():
    print_header("STUDENTS ON PROBATION")
    conn = get_connection()
    if conn:
        cursor = conn.cursor()
        cursor.execute("SELECT full_name, gpa FROM student_gpa_view WHERE status = 'Probation'")
        results = cursor.fetchall()
        if results:
            for row in results:
                print(f"⚠️  {row[0]:<25} | GPA: {row[1]:.2f}")
        else:
            print("No students on probation currently.")
        conn.close()

# Run App
if __name__ == "__main__":
    main_menu()