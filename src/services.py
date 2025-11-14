import random
import redis.asyncio as redis
from redis.asyncio.client import Redis
from fastapi_mail import FastMail, MessageSchema, ConnectionConfig
from .config import settings 


redis_client: Redis = redis.Redis(
    host=settings.REDIS_HOST,
    port=settings.REDIS_PORT,
    decode_responses=True 
)


conf = ConnectionConfig(
    MAIL_USERNAME=settings.MAIL_USERNAME,
    MAIL_PASSWORD=settings.MAIL_PASSWORD,
    MAIL_FROM=settings.MAIL_FROM,
    MAIL_PORT=settings.MAIL_PORT,
    MAIL_SERVER=settings.MAIL_SERVER,
    MAIL_FROM_NAME=settings.MAIL_FROM_NAME,
    MAIL_STARTTLS=False,  
    MAIL_SSL_TLS=False,  
    USE_CREDENTIALS=False,
    VALIDATE_CERTS=False
)

fm = FastMail(conf)


def generate_verification_code() -> str:
    """Gera um código numérico simples de 6 dígitos."""
    return str(random.randint(100000, 999999))

async def send_verification_email(email: str, code: str):
    """Envia o e-mail (para o MailHog)."""
    
    html_content = f"""
    <html>
        <body>
            <h2>Olá!</h2>
            <p>Seu código de verificação é:</p>
            <h1 style="color: blue;">{code}</h1>
            <p>Este código expira em 5 minutos.</p>
        </body>
    </html>
    """
    message = MessageSchema(
        subject="Seu Código de Verificação",
        recipients=[email],
        body=html_content,
        subtype="html"
    )
    
    try:
        await fm.send_message(message)
    except Exception as e:
        print(f"Erro ao enviar e-mail (MailHog): {e}")

async def store_code_in_redis(email: str, code: str):
    """Armazena o código no Redis com expiração de 5 minutos."""
    key = f"verify_code:{email}"
    await redis_client.set(key, code, ex=300)

async def verify_code_from_redis(email: str, code: str) -> bool:
    """Verifica o código no Redis. Se for válido, deleta."""
    key = f"verify_code:{email}"
    
    stored_code = await redis_client.get(key)
    
    if stored_code and stored_code == code:
        await redis_client.delete(key)
        return True
    
    return False