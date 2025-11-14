from fastapi import FastAPI, HTTPException, status
from .models import EmailRequest, CodeVerifyRequest
from .services import (
    redis_client,
    
    generate_verification_code,
    send_verification_email,
    store_code_in_redis,
    verify_code_from_redis
)

app = FastAPI(
    title="Sistema de Verificação de Email",
    description="Um projeto de estudo com FastAPI e Redis.",
    version="1.0.0"
)

@app.on_event("startup")
async def startup_event():
    """Ao iniciar o app, testa a conexão com o Redis."""
    try:
        await redis_client.ping()
        print("Conectado ao Redis com sucesso!")
    except Exception as e:
        print(f"ERRO: Não foi possível conectar ao Redis: {e}")

@app.on_event("shutdown")
async def shutdown_event():
    """Ao desligar o app, fecha a conexão com o Redis."""
    await redis_client.close()
    print("Conexão com o Redis fechada.")


@app.post("/send-verification-code", status_code=status.HTTP_200_OK)
async def send_code(request: EmailRequest):
    """
    1. Gera código.
    2. Salva no Redis (com expiração).
    3. Envia por e-mail (MailHog).
    """
    email = request.email.lower()
    code = generate_verification_code()
    
    await store_code_in_redis(email, code)
    await send_verification_email(email, code)
    
    return {"message": f"Código enviado para {email}."}


@app.post("/verify-code", status_code=status.HTTP_200_OK)
async def verify_code(request: CodeVerifyRequest):
    """
    1. Checa se o email e o código batem com o que está no Redis.
    """
    email = request.email.lower()
    
    is_valid = await verify_code_from_redis(email, request.code)
    
    if not is_valid:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Código inválido ou expirado."
        )
        
    return {"message": "Código verificado com sucesso!"}