from pydantic import MySQLDsn, computed_field
from pydantic_settings import BaseSettings
from pydantic_core import MultiHostUrl


class Settings(BaseSettings):
    API_V1_STR: str = "/api/v1"
    DB_USER: str
    DB_PASSWORD: str
    DB_HOST: str
    DB_PORT: int
    DB_NAME: str

    class Config:
        env_file = ".env"

    @computed_field
    @property
    def SQLALCHEMY_DATABASE_URL(self) -> MySQLDsn:
        return MultiHostUrl.build(
            scheme="mysql+pymysql",
            username=self.DB_USER,
            password=self.DB_PASSWORD,
            host=self.DB_HOST,
            port=self.DB_PORT,
            path=self.DB_NAME,
        )


settings = Settings()
