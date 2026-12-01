import os

from sqlalchemy.engine import URL, Engine
from sqlmodel import SQLModel, create_engine, Session

class DatabaseProvider:
    _instance = None
    _connection: Engine | None = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)

        return cls._instance

    def initialize(self):
        """Create the database engine from the DB_* environment variables."""

        if self._connection is not None:
            return

        required = ("DB_HOST", "DB_NAME", "DB_USER", "DB_PASSWORD")

        config = {name: os.getenv(name) for name in required}
        missing = [name for name, value in config.items() if not value]

        if missing:
            raise ValueError(
                "Missing required database environment variables: "
                + ", ".join(missing)
            )

        raw_port = os.getenv("DB_PORT", "5432")

        try:
            port = int(raw_port)
        except ValueError as exc:
            raise ValueError("DB_PORT must be a valid integer") from exc

        database_url = URL.create(
            drivername="postgresql+psycopg2",
            username=config["DB_USER"],
            password=config["DB_PASSWORD"],
            host=config["DB_HOST"],
            port=port,
            database=config["DB_NAME"],
        )

        self._connection = create_engine(
            database_url,
            echo=True,
            pool_pre_ping=True,
        )

    @property
    def connection(self) -> Engine:
        if self._connection is None:
            raise RuntimeError("DatabaseService has not been initialized")

        return self._connection

    def get_session(self):
        with Session(self._connection) as session:
            yield session

    def create_db_and_tables(self):
        if not hasattr(self, "connection"):
            raise RuntimeError("Call initialize() before creating database tables")

        SQLModel.metadata.create_all(self._connection)

    def close(self):
        """Release the connection pool when the application shuts down."""
        if hasattr(self, "connection"):
            self._connection.dispose()
            del self._connection
