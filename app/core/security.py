from pwdlib import PasswordHash

# Uses Argon2id with OWASP-recommended memory/time parameters by default
password_hash = PasswordHash.recommended()

def hash_password(plain_password: str) -> str:
    """Hashes a plaintext password with a unique random salt using Argon2id."""
    return password_hash.hash(plain_password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verifies a plaintext password against a stored Argon2id hash in constant time."""
    return password_hash.verify(plain_password, hashed_password)