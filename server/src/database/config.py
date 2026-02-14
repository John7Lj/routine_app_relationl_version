from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    DB_URL: str
    jwt_secret_key: str
    jwt_algorithm: str
    jwt_refresh_expires_in: int
    jwt_access_expires_in: int
    email_secret_key: str
    email_salt: str
    redis_url: str
    mail_username: str
    mail_password: str
    mail_from: str
    mail_from_name: str
    mail_server: str
    mail_port: int
    model_config = SettingsConfigDict(env_file=".env",extra="ignore")
    domain:str

 
settings = Settings()