import base64
import os
from dataclasses import dataclass

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC


KEY_SIZE = 32
NONCE_SIZE = 12
SALT_SIZE = 16
PBKDF2_ITERATIONS = 200_000


@dataclass(frozen=True)
class EncryptedPayload:
    ciphertext: bytes
    nonce: str
    encryption_key: str | None = None
    salt: str | None = None


def _b64encode(value: bytes) -> str:
    return base64.urlsafe_b64encode(value).decode("ascii")


def _b64decode(value: str) -> bytes:
    return base64.urlsafe_b64decode(value.encode("ascii"))


def derive_key_from_password(password: str, salt: bytes) -> bytes:
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=KEY_SIZE,
        salt=salt,
        iterations=PBKDF2_ITERATIONS,
    )
    return kdf.derive(password.encode("utf-8"))


def encrypt_with_random_key(plaintext: bytes) -> EncryptedPayload:
    key = os.urandom(KEY_SIZE)
    nonce = os.urandom(NONCE_SIZE)
    ciphertext = AESGCM(key).encrypt(nonce, plaintext, None)
    return EncryptedPayload(
        ciphertext=ciphertext,
        nonce=_b64encode(nonce),
        encryption_key=_b64encode(key),
    )


def encrypt_with_password(plaintext: bytes, password: str) -> EncryptedPayload:
    salt = os.urandom(SALT_SIZE)
    key = derive_key_from_password(password, salt)
    nonce = os.urandom(NONCE_SIZE)
    ciphertext = AESGCM(key).encrypt(nonce, plaintext, None)
    return EncryptedPayload(
        ciphertext=ciphertext,
        nonce=_b64encode(nonce),
        salt=_b64encode(salt),
    )


def decrypt_with_random_key(ciphertext: bytes, nonce: str, encryption_key: str) -> bytes:
    key = _b64decode(encryption_key)
    return AESGCM(key).decrypt(_b64decode(nonce), ciphertext, None)


def decrypt_with_password(ciphertext: bytes, nonce: str, salt: str, password: str) -> bytes:
    key = derive_key_from_password(password, _b64decode(salt))
    return AESGCM(key).decrypt(_b64decode(nonce), ciphertext, None)
