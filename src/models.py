from pydantic import BaseModel, EmailStr

class EmailRequest(BaseModel):
    """ Schema para solicitar um código. """
    email: EmailStr

class CodeVerifyRequest(BaseModel):
    """ Schema para validar um código. """
    email: EmailStr
    code: str