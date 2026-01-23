from passlib.context import CryptContext

pass_context = CryptContext(schemes=["argon2"], deprecated="auto")

class Hasher():
    
    @staticmethod
    def hash_pass(palin_pass : str) -> str:
        return pass_context.hash(palin_pass)
    
    @staticmethod
    def verify_pass(plain_pass : str, hash_pass : str) -> bool:
        return pass_context.verify(plain_pass,hash_pass)
    
