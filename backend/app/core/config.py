from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql+psycopg://ecommerce:ecommerce@localhost:5433/ecommerce"
    cors_origins: str = "http://localhost:5173"

    jwt_secret: str = "dev-secret-apenas-local-troque-em-producao-0123456789"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 15
    refresh_token_expire_days: int = 7

    # consulta de código de barras: "openfacts" (API real) ou "fake"
    barcode_provider: str = "openfacts"

    @property
    def cors_origins_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",")]


settings = Settings()
