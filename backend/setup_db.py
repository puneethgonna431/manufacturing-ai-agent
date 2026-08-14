import os
import psycopg
from dotenv import load_dotenv
from urllib.parse import urlparse

def create_database():
    load_dotenv()
    db_url = os.getenv("DATABASE_URL")

    if not db_url or "<PASSWORD>" in db_url:
        print("Please configure a valid DATABASE_URL in the .env file.")
        return False

    parsed = urlparse(db_url)
    db_name = parsed.path.lstrip("/")
    user = parsed.username
    password = parsed.password
    host = parsed.hostname
    port = parsed.port

    # Connect to the default 'postgres' database to create the new one
    try:
        conn = psycopg.connect(
            dbname="postgres",
            user=user,
            password=password,
            host=host,
            port=port,
            autocommit=True
        )
        cursor = conn.cursor()

        # Check if database exists
        cursor.execute("SELECT 1 FROM pg_database WHERE datname = %s", (db_name,))
        exists = cursor.fetchone()

        if exists:
            print(f"Database '{db_name}' already exists.")
        else:
            cursor.execute(f'CREATE DATABASE {db_name}')
            print(f"Database '{db_name}' created successfully.")

        cursor.close()
        conn.close()
        return True
    except Exception as e:
        print(f"Failed to create database: {e}")
        return False

if __name__ == "__main__":
    create_database()
