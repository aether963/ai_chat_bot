import os
from dotenv import load_dotenv
from langchain_openai import OpenAIEmbeddings
from langchain_postgres import PGVector

load_dotenv()

DATABASE_URL = os.environ["DATABASE_URL"]


def get_vector_store():
    database_url = os.environ["DATABASE_URL"]

    # PGVector uses the synchronous psycopg driver.
    # Convert common PostgreSQL URL schemes if needed.
    if database_url.startswith("postgres://"):
        database_url = database_url.replace(
            "postgres://",
            "postgresql+psycopg://",
            1,
        )
    elif database_url.startswith("postgresql://"):
        database_url = database_url.replace(
            "postgresql://",
            "postgresql+psycopg://",
            1,
        )
    elif database_url.startswith("postgresql+asyncpg://"):
        database_url = database_url.replace(
            "postgresql+asyncpg://",
            "postgresql+psycopg://",
            1,
        )

    embeddings = OpenAIEmbeddings(
        model="text-embedding-3-small"
    )

    return PGVector(
        embeddings=embeddings,
        collection_name="chatbot_documents",
        connection=database_url,
        use_jsonb=True,
    )
