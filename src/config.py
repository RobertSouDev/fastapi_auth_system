from pydantic_settings import BaseSettings
from pydantic import EmailStr

class Settings(BaseSettings):
    REDIS_HOST: str
    REDIS_PORT: int

    MAIL_USERNAME: str = ""
    MAIL_PASSWORD: str = ""
    MAIL_FROM: EmailStr
    MAIL_PORT: int
    MAIL_SERVER: str
    MAIL_FROM_NAME: str

    class Config:
        env_file = ".env" 

settings = Settings()