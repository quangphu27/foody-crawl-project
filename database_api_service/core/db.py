from sqlmodel import Session, create_engine
from core.config import settings

engine = create_engine(str(settings.SQLALCHEMY_DATABASE_URL))


def get_session():
    session = Session(engine)
    try:
        yield session
    finally:
        session.close()
