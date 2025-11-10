import sqlite3

def create_db():
    con = sqlite3.connect(database=r'IMS.db')
    cur = con.cursor()

    # === Check if teacher table already exists ===
    cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='teacher'")
    table_exists = cur.fetchone()

    if not table_exists:
        # === Fresh create ===
        cur.execute("""
            CREATE TABLE teacher(
                teacherid INTEGER PRIMARY KEY,
                Name TEXT,
                Email TEXT,
                Contact TEXT,
                Gender TEXT,
                Department TEXT,
                UserType TEXT
            )
        """)
    else:
        # === Migration: check if Department column exists ===
        cur.execute("PRAGMA table_info(teacher)")
        columns = [col[1] for col in cur.fetchall()]

        if "Department" not in columns:
            # Step 1: Create new table with Department
            cur.execute("""
                CREATE TABLE IF NOT EXISTS teacher_new(
                    teacherid INTEGER PRIMARY KEY,
                    Name TEXT,
                    Email TEXT,
                    Contact TEXT,
                    Gender TEXT,
                    Department TEXT,
                    UserType TEXT
                )
            """)

            # Step 2: Copy old data (without Department)
            cur.execute("""
                INSERT INTO teacher_new (teacherid, Name, Email, Contact, Gender, UserType)
                SELECT teacherid, Name, Email, Contact, Gender, UserType
                FROM teacher
            """)

            # Step 3: Drop old table
            cur.execute("DROP TABLE teacher")

            # Step 4: Rename new table
            cur.execute("ALTER TABLE teacher_new RENAME TO teacher")

    con.commit()
    con.close()
    print("Teacher DB ready (with Department column).")

create_db()
