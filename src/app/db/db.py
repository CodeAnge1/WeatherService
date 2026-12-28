from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, Session

from app.config import settings


class Database:
    def __init__(self):
        self.engine = None
        self.session_factory = None
        self.username = None
        self.role = None

    def login(self, username: str, password: str):
        config = settings.db_cfg

        url = config.get_url(username, password)

        self.engine = create_engine(
            url,
            echo=config.use_logging,
            pool_size=config.pool_size,
            max_overflow=config.max_overflow,
        )

        self.session_factory = sessionmaker(self.engine, expire_on_commit=False)

        self.role = self.get_role()
        self.username = username

    def logout(self):
        if self.engine:
            self.engine.dispose()
        self.engine = None
        self.session_factory = None
        self.username = None
        self.role = None

    def get_role(self) -> str:
        with self.get_session() as session:
            role = session.scalar(text("""
                SELECT CASE
                    WHEN pg_has_role('admin', 'USAGE')
                        THEN 'admin'
                    WHEN pg_has_role('meteorologist', 'USAGE')
                        THEN 'meteorologist'
                    WHEN pg_has_role('analyst', 'USAGE')
                        THEN 'analyst'
                END
            """))

            if role is None:
                raise PermissionError("Нет доступа к приложению")

            return role
    
    def get_session(self) -> Session:
        return self.session_factory()
