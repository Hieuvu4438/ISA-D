import os
from dataclasses import dataclass


@dataclass
class Settings:
    database_url: str = os.getenv('DATABASE_URL', 'sqlite:///./atelier.db')
    environment: str = os.getenv('APP_ENV', 'development')
    frontend_url: str = os.getenv('FRONTEND_URL', 'http://localhost:5173')
    cookie_secure: bool = os.getenv('COOKIE_SECURE', 'false').lower() == 'true'
    payment_provider: str = os.getenv('PAYMENT_PROVIDER', 'mock')
    stripe_secret_key: str = os.getenv('STRIPE_SECRET_KEY', '')
    stripe_webhook_secret: str = os.getenv('STRIPE_WEBHOOK_SECRET', '')
    carrier_url: str = os.getenv('CARRIER_API_URL', '')
    carrier_key: str = os.getenv('CARRIER_API_KEY', '')
    carrier_webhook_secret: str = os.getenv('CARRIER_WEBHOOK_SECRET', '')
    llm_url: str = os.getenv('LLM_BASE_URL', '')
    llm_key: str = os.getenv('LLM_API_KEY', '')
    llm_model: str = os.getenv('LLM_MODEL', '')
    ai_neural: bool = os.getenv('AI_NEURAL_ENABLED', 'false').lower() == 'true'
    smtp_host: str = os.getenv('SMTP_HOST', '')
    smtp_user: str = os.getenv('SMTP_USER', '')
    smtp_password: str = os.getenv('SMTP_PASSWORD', '')
    smtp_from: str = os.getenv('SMTP_FROM', 'atelier@localhost')
    auto_create_db: bool = os.getenv('AUTO_CREATE_DB', 'true').lower() == 'true'
    demo_seed: bool = os.getenv('DEMO_SEED', 'true').lower() == 'true'

    @property
    def production(self):
        return self.environment == 'production'


settings = Settings()
