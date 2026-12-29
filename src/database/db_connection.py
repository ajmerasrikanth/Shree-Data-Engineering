import os
import psycopg
from dotenv import load_dotenv

# Load database credentials from .env
load_dotenv()

def get_connection():
    connection = psycopg.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD")
    )

    return connection


if __name__ == "__main__":
    try:
        conn = get_connection()
        print("Successfully connected to Shree PostgreSQL!")

        conn.close()
        print("Database connection closed.")

    except Exception as error:
        print("Database connection failed:", error)


