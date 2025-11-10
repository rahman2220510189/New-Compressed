import sqlite3

def create_student_db():
    con = sqlite3.connect(database=r'student.db')
    cur = con.cursor()

    # === Check if student table already exists ===
    cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='student'")
    table_exists = cur.fetchone()

    if not table_exists:
        # === Fresh create ===
        cur.execute("""
            CREATE TABLE student(
                studentid INTEGER PRIMARY KEY AUTOINCREMENT,
                Name TEXT,
                Email TEXT,
                Contact TEXT,
                Gender TEXT,
                Department TEXT,
                UserType TEXT
            )
        """)
    else:
        # === Migration: check if Password column exists ===
        cur.execute("PRAGMA table_info(student)")
        columns = [col[1] for col in cur.fetchall()]

        if "Password" in columns:
            # Step 1: Create new table
            cur.execute("""
                CREATE TABLE IF NOT EXISTS student_new(
                    studentid INTEGER PRIMARY KEY AUTOINCREMENT,
                    Name TEXT,
                    Email TEXT,
                    Contact TEXT,
                    Gender TEXT,
                    Department TEXT,
                    UserType TEXT
                )
            """)

            # Step 2: Copy old data without Password
            cur.execute("""
                INSERT INTO student_new (studentid, Name, Email, Contact, Gender, UserType)
                SELECT studentid, Name, Email, Contact, Gender, UserType
                FROM student
            """)

            # Step 3: Drop old table
            cur.execute("DROP TABLE student")

            # Step 4: Rename new table
            cur.execute("ALTER TABLE student_new RENAME TO student")

    con.commit()
    con.close()
    print("Student DB ready (with Department column).")

create_student_db()
