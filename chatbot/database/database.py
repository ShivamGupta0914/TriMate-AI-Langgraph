from datetime import datetime

from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

from chatbot.config import DATABASE_URL


# ============================================================
# PostgreSQL Connection Pool
# ============================================================

pool = ConnectionPool(
    conninfo=DATABASE_URL,
    min_size=1,
    max_size=10,
    kwargs={
        "autocommit": True,
        "row_factory": dict_row,
    },
)


# ============================================================
# Database Initialization
# ============================================================

def init_db():
    with pool.connection() as conn:
        with conn.cursor() as cur:
            print("executing table creations")
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS conversations (
                    id SERIAL PRIMARY KEY,
                    thread_id VARCHAR(255) UNIQUE NOT NULL,
                    title VARCHAR(255) DEFAULT 'New Chat',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
                """
            )

            cur.execute(
                """
                CREATE INDEX IF NOT EXISTS idx_conversations_thread_id
                ON conversations(thread_id);
                """
            )

            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS chat_messages (
                    id SERIAL PRIMARY KEY,
                    thread_id VARCHAR(255) NOT NULL,
                    role VARCHAR(50) NOT NULL,
                    content TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
                """
            )

            cur.execute(
                """
                CREATE INDEX IF NOT EXISTS idx_chat_messages_thread_id
                ON chat_messages(thread_id);
                """
            )

# ============================================================
# Conversation
# ============================================================

def create_or_update_conversation(
    thread_id: str,
    first_message: str | None = None,
):
    with pool.connection() as conn:
        with conn.cursor() as cur:

            cur.execute(
                """
                SELECT id
                FROM conversations
                WHERE thread_id = %s
                """,
                (thread_id,),
            )

            conversation = cur.fetchone()

            now = datetime.utcnow()

            if not conversation:

                title = "New Chat"

                if first_message:
                    title = first_message.strip()[:40]

                    if len(first_message.strip()) > 40:
                        title += "..."

                cur.execute(
                    """
                    INSERT INTO conversations (
                        thread_id,
                        title,
                        created_at,
                        updated_at
                    )
                    VALUES (%s, %s, %s, %s)
                    """,
                    (
                        thread_id,
                        title,
                        now,
                        now,
                    ),
                )

            else:

                cur.execute(
                    """
                    UPDATE conversations
                    SET updated_at = %s
                    WHERE thread_id = %s
                    """,
                    (
                        now,
                        thread_id,
                    ),
                )

def validate_thread_exists(thread_id: str) -> bool:
    with pool.connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT 1
                FROM conversations
                WHERE thread_id = %s
                """,
                (thread_id,)
            )

            return cur.fetchone() is not None

# ============================================================
# List Conversations
# ============================================================

def list_conversations():
    with pool.connection() as conn:
        with conn.cursor() as cur:

            cur.execute(
                """
                SELECT
                    id,
                    thread_id,
                    title,
                    created_at,
                    updated_at
                FROM conversations
                ORDER BY updated_at DESC
                """
            )

            return cur.fetchall()


# ============================================================
# Save Chat Message
# ============================================================

def save_chat_message(
    thread_id: str,
    role: str,
    content: str,
):
    now = datetime.utcnow()

    with pool.connection() as conn:
        with conn.cursor() as cur:

            cur.execute(
                """
                INSERT INTO chat_messages (
                    thread_id,
                    role,
                    content,
                    created_at
                )
                VALUES (%s, %s, %s, %s)
                """,
                (
                    thread_id,
                    role,
                    content,
                    now,
                ),
            )

            cur.execute(
                """
                UPDATE conversations
                SET updated_at = %s
                WHERE thread_id = %s
                """,
                (
                    now,
                    thread_id,
                ),
            )

# ============================================================
# Get Chat History
# ============================================================

def get_chat_history(thread_id: str):
    with pool.connection() as conn:
        with conn.cursor() as cur:

            cur.execute(
                """
                SELECT
                    id,
                    thread_id,
                    role,
                    content,
                    created_at
                FROM chat_messages
                WHERE thread_id = %s
                ORDER BY created_at ASC, id ASC
                """,
                (thread_id,),
            )

            return cur.fetchall()


# ============================================================
# Save Long-Term Memory
# ============================================================

def save_memory(
    thread_id: str,
    memory: str,
):
    with pool.connection() as conn:
        with conn.cursor() as cur:

            cur.execute(
                """
                INSERT INTO long_term_memory (
                    thread_id,
                    memory,
                    created_at
                )
                VALUES (%s, %s, %s)
                """,
                (
                    thread_id,
                    memory,
                    datetime.utcnow(),
                ),
            )

    return "Memory saved successfully."


# ============================================================
# Search Long-Term Memory
# ============================================================

def search_memory(
    thread_id: str,
    query: str,
):
    with pool.connection() as conn:
        with conn.cursor() as cur:

            cur.execute(
                """
                SELECT
                    id,
                    thread_id,
                    memory,
                    created_at
                FROM long_term_memory
                WHERE thread_id = %s
                ORDER BY created_at DESC
                LIMIT 20
                """,
                (thread_id,),
            )

            memories = cur.fetchall()

    if not memories:
        return "No saved memory found."

    return "\n".join(
        f"- {memory['memory']}"
        for memory in memories
    )