

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-6d57590e7816467582e0422a140575d2-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3ODA1Njc2ODgsInAiOnsicm9hIjp7Im5zIjpbIjAxOWU5MjFhLWI5MDEtNzMyOC04ODdmLWJhZGJmNGYwMmE5MCJdfSwicnciOnsibnMiOlsiMDE5ZTkyMWEtYjkwMS03MzI4LTg4N2YtYmFkYmY0ZjAyYTkwIl19fSwicmlkIjoiNWYyOTY3OGEtMTM0NC00NjcwLTlmN2ItM2I5YzUzNWFjNjI2In0.uTGOrbyJHa-2ph0PgbgB-yURSSc7bbchBKOY2ckVYgjASyFmezu12l8kfVRE2Bd_wSLqS-bBT9F5kKxcQDi1Cw",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

