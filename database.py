import sqlite3

DATABASE = "citypulse.db"


def connect_db():
    return sqlite3.connect(DATABASE)


def create_tables():

    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS reports (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category TEXT NOT NULL,
            description TEXT,
            latitude REAL NOT NULL,
            longitude REAL NOT NULL,
            image TEXT,
            status TEXT DEFAULT 'Reported',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    connection.commit()
    connection.close()


def add_report(category, description, latitude, longitude, image):

    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO reports
        (category, description, latitude, longitude, image)
        VALUES (?, ?, ?, ?, ?)
    """, (category, description, latitude, longitude, image))

    connection.commit()
    connection.close()


def get_reports():

    connection = connect_db()
    connection.row_factory = sqlite3.Row

    cursor = connection.cursor()
    cursor.execute("SELECT * FROM reports ORDER BY id DESC")

    reports = [dict(row) for row in cursor.fetchall()]

    connection.close()

    return reports