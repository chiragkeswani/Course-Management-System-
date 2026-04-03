import sys
import os

# Add backend to path to import database
sys.path.append(os.path.join(os.getcwd(), 'backend'))

import database

def seed_demo_data():
    print("🌱 Seeding Demo Data into Course Management System...")
    
    # Ensure DB is initialized
    database.init_db()
    
    demo_students = [
        ("2024BCS001", "Chirag Keswani", "chirag@cms.edu", "9876543210"),
        ("2024BME042", "Ananya Sharma", "ananya@cms.edu", "9876543211"),
        ("2024BEC015", "Rahul Verma", "rahul@cms.edu", "9876543212"),
        ("2024BCE008", "Sanya Malhotra", "sanya@cms.edu", "9876543213")
    ]
    
    demo_courses = [
        ("CS101", "Intro to Computer Science", "Fundamentals of programming and algorithms.", 4),
        ("MA202", "Engineering Mathematics", "Calculus, Linear Algebra and Complex Analysis.", 4),
        ("PH101", "Quantum Physics", "Introduction to quantum mechanics and atomic structures.", 3),
        ("ME101", "Engineering Mechanics", "Statics and dynamics of rigid bodies.", 3)
    ]
    
    password = "pass123"
    
    with database.get_connection() as conn:
        # 1. Insert Courses
        print("📚 Inserting Courses...")
        for code, name, desc, credits in demo_courses:
            try:
                conn.execute("INSERT INTO courses (code, name, description, credits) VALUES (?, ?, ?, ?)",
                             (code, name, desc, credits))
            except Exception: pass # Skip if exists
            
        # 2. Insert Students
        print("🎓 Inserting Students (Password: pass123)...")
        for roll, name, email, phone in demo_students:
            salt = database.generate_salt()
            hash_pw = database.hash_password(password, salt)
            try:
                conn.execute("INSERT INTO students (roll_no, name, email, phone, password_hash, password_salt) VALUES (?, ?, ?, ?, ?, ?)",
                             (roll, name, email, phone, hash_pw, salt))
            except Exception: pass # Skip if exists
            
        conn.commit()
        
        # 3. Insert Enrollments
        print("🔗 Linking Students to Courses...")
        # Get IDs
        students = conn.execute("SELECT id FROM students").fetchall()
        courses = conn.execute("SELECT id FROM courses").fetchall()
        
        for s in students:
            # Enroll each student in 2 random courses
            import random
            selected_courses = random.sample(courses, 2)
            for c in selected_courses:
                try:
                    conn.execute("INSERT INTO enrollments (student_id, course_id) VALUES (?, ?)", (s[0], c[0]))
                except Exception: pass
        
        conn.commit()
    
    print("✨ Demo Data Seeding Complete!")

if __name__ == "__main__":
    seed_demo_data()
