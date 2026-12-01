import os
import psycopg
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")


def create_session(session_id: str):
    return get_session_history(session_id)


def add_message(session_id: str, role: str, message: str):

    with psycopg.connect(DATABASE_URL) as conn:
        with conn.cursor() as cursor:

            cursor.execute(
                """
                INSERT INTO chat_messages (session_id, role, message)
                VALUES (%s, %s, %s)
                """,
                (session_id, role, message)
            )


def get_session_history(session_id: str):

    with psycopg.connect(DATABASE_URL) as conn:
        with conn.cursor() as cursor:

            cursor.execute(
                """
                SELECT role, message
                FROM chat_messages
                WHERE session_id = %s
                ORDER BY id
                """,
                (session_id,)
            )

            rows = cursor.fetchall()

            return [
                {
                    "role": row[0],
                    "message": row[1]
                }
                for row in rows
            ]