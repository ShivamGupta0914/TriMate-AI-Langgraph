from langgraph.checkpoint.postgres import PostgresSaver
import psycopg
from chatbot.config import DATABASE_URL
from psycopg.rows import dict_row

conn = psycopg.connect(
    DATABASE_URL,
    row_factory=dict_row,
    autocommit=True
)

checkpointer = PostgresSaver(conn)
checkpointer.setup()
