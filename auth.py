import mysql.connector
from mysql.connector import Error
from flask import session
from werkzeug.security import generate_password_hash, check_password_hash
from config import DB_CONFIG, TABLE_USERS, COL_USERNAME, COL_EMAIL, COL_PASSWORD


class Auth:
    def __init__(self):
        self.connection = None
        self.connect()

    def connect(self):
        try:
            self.connection = mysql.connector.connect(**DB_CONFIG)
            print("✅ Database connection established for Auth")
        except Error as e:
            print(f"❌ Error connecting to database: {e}")
            self.connection = None

    def register(self, username, email, password):
        if not self.connection:
            self.connect()
            if not self.connection:
                return False, "Database connection failed"

        try:
            cursor = self.connection.cursor()

            # Check username exists
            cursor.execute(f"SELECT {COL_USERNAME} FROM {TABLE_USERS} WHERE {COL_USERNAME} = %s", (username,))
            if cursor.fetchone():
                return False, "Username already exists"

            # Check email exists
            cursor.execute(f"SELECT {COL_EMAIL} FROM {TABLE_USERS} WHERE {COL_EMAIL} = %s", (email,))
            if cursor.fetchone():
                return False, "Email already registered"

            # Hash password and insert
            password_hash = generate_password_hash(password)
            cursor.execute(f"""
                INSERT INTO {TABLE_USERS} ({COL_USERNAME}, {COL_EMAIL}, {COL_PASSWORD})
                VALUES (%s, %s, %s)
            """, (username, email, password_hash))

            self.connection.commit()
            cursor.close()
            return True, "Registration successful"

        except Error as e:
            return False, f"Registration failed: {str(e)}"

    def login(self, username, password):
        if not self.connection:
            self.connect()
            if not self.connection:
                return False, "Database connection failed"

        try:
            cursor = self.connection.cursor(dictionary=True)
            cursor.execute(f"""
                SELECT {COL_USERNAME}, {COL_EMAIL}, {COL_PASSWORD} 
                FROM {TABLE_USERS} 
                WHERE {COL_USERNAME} = %s
            """, (username,))

            user = cursor.fetchone()
            cursor.close()

            if not user:
                return False, "Invalid username or password"

            if check_password_hash(user[COL_PASSWORD], password):
                session['username'] = user[COL_USERNAME]
                session['email'] = user[COL_EMAIL]
                session['logged_in'] = True
                return True, "Login successful"
            else:
                return False, "Invalid username or password"

        except Error as e:
            return False, f"Login failed: {str(e)}"

    def logout(self):
        session.clear()
        return True, "Logout successful"

    def get_current_user(self):
        if 'logged_in' in session and session['logged_in']:
            return {
                'username': session.get('username'),
                'email': session.get('email')
            }
        return None

    def is_logged_in(self):
        return 'logged_in' in session and session['logged_in']

    def close(self):
        if self.connection and self.connection.is_connected():
            self.connection.close()


auth = Auth()