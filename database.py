from sqlalchemy import Column, Integer, String, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# Настройки базы данных SQLite
DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


# Определение модели таблицы
class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    last_name = Column(String, index=True)
    first_name = Column(String)
    email = Column(String)
    phone = Column(String)


# Создание таблиц
Base.metadata.create_all(bind=engine)


# Функция для получения данных пользователя
def get_user_data(last_name: str):
    session = SessionLocal()
    try:
        user = session.query(User).filter(User.last_name == last_name).first()
        return user
    finally:
        session.close()


# Функция для добавления пользователя
def add_user(last_name: str, first_name: str, email: str, phone: str):
    session = SessionLocal()
    try:
        new_user = User(
            last_name=last_name, first_name=first_name, email=email, phone=phone
        )
        session.add(new_user)
        session.commit()
    finally:
        session.close()
