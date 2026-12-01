import bcrypt
from database.connection import init_connection

def reset_passwords():
    conn = init_connection()
    if not conn:
        print("Database connection failed.")
        return
    cursor = conn.cursor()

    # Generate a fresh, exact hash for 'password123' using your local environment
    salt = bcrypt.gensalt()
    hashed_password = bcrypt.hashpw("password123".encode('utf-8'), salt)
    
    # We must decode it to a string before saving to MySQL
    hashed_string = hashed_password.decode('utf-8')

    # Update all users to use this guaranteed hash
    cursor.execute("UPDATE users SET password_hash = %s", (hashed_string,))
    conn.commit()
    cursor.close()
    conn.close()
    
    print("✅ Passwords successfully reset to 'password123'!")

if __name__ == "__main__":
    reset_passwords()