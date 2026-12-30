# Configuração da aplicação: variáveis de ambiente (.env) e limites de segurança
from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


# Variáveis carregadas do .env; database_url montado a partir de POSTGRES_*
class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    APP_NAME: str = "GameStore BI API"
    API_V1_STR: str = "/api/v1"

    POSTGRES_USER: str
    POSTGRES_PASSWORD: str
    POSTGRES_DB: str
    POSTGRES_HOST: str
    POSTGRES_PORT: int

    # URL de conexão PostgreSQL (psycopg2)
    @property
    def database_url(self) -> str:
        return f"postgresql+psycopg2://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"

    GOOGLE_API_KEY: str
    GOOGLE_MODEL: str = "gemini-2.5-flash"

    STEAM_API_KEY: str | None = None

    # Origens CORS permitidas (separadas por vírgula)
    CORS_ORIGINS: str = "http://localhost:4200,http://127.0.0.1:4200,http://localhost:80,http://frontend"

    MAX_NL_QUERY_LENGTH: int = 2000
    MAX_SQL_ROWS: int = 10000
    SQL_TIMEOUT_SECONDS: int = 60

    # Papel do Postgres sem privilégios de escrita usado para rodar o SQL gerado
    # pela IA. Vazio desliga a troca de papel (a transação continua só leitura).
    SQL_READONLY_ROLE: str = "gamestore_readonly"


# Retorna instância única de Settings (cache)
@lru_cache()
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
