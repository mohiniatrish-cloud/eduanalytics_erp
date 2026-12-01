import mysql.connector
from mysql.connector import Error
import streamlit as st

@st.cache_resource
def init_connection():
    """Initializes and returns a cached connection to the MySQL database."""
    try:
        connection = mysql.connector.connect(
            host="localhost",
            user="root",
            password="#Mohini8595@",  # <-- Replace with your MySQL root password
            database="eduanalytics_db"
        )
        if connection.is_connected():
            return connection
    except Error as e:
        st.error(f"Error connecting to MySQL: {e}")
        return None

def execute_read_query(connection, query, params=None):
    """Executes a SELECT query and returns the results."""
    cursor = connection.cursor(dictionary=True)
    try:
        cursor.execute(query, params)
        result = cursor.fetchall()
        return result
    except Error as e:
        st.error(f"Failed to read data: {e}")
        return None
    finally:
        cursor.close()