from typing import Generator
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base
from sqlalchemy import URL
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.engine import Engine

containerized_database_urlObj = URL.create(
    "postgresql+psycopg2",
    username="homeuser",
    password="secret",
    database="homedb",
    host="homepy.org",
    port=5432,
)

#dev_database_urlObj = URL.create(
#    "postgresql+psycopg2",
#    username="robackadmin",
#    password="SecurePassword123!",
#    database="robackdb",
#    host="roback-dev-db5ab25b6.cxogquamyt8h.us-east-1.rds.amazonaws.com",
#    port=5432,
#)

#demo_database_urlObj = URL.create(
#    "postgresql+psycopg2",
#    username="robackdemoadmin",
#    password="SecurePassword123!",
#    database="robackdb",
#    host="roback-demo-dbb9acf5f.cxogquamyt8h.us-east-1.rds.amazonaws.com",
#    port=5432,
#)

Base = declarative_base()

def get_engine() -> Engine:
    return create_engine(containerized_database_urlObj)


def get_session_local(engine) -> sessionmaker[Session]:
    return sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db(engine="robackdb") -> Generator[Session, None, None]:
    session_local = get_session_local(get_engine())
    db = session_local()
    try:
        yield db
    finally:
        db.close()
