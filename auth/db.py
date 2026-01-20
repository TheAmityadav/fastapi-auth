from sqlmodel import create_engine,Session,SQLModel
from .schemas import UserSignup

db_url = "sqlite:///auth.db"
engine = create_engine(db_url,echo=True)


def create_db_on_start():
    print("🟢 Creating tables...")
    SQLModel.metadata.create_all(engine)
    print("🟢 Tables registered:", SQLModel.metadata.tables.keys())


def get_db():
    with Session(engine) as session:
        yield session
        
