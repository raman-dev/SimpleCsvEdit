
import os
import sys
import getpass
from pathlib import Path

from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes


EXT = ".enc"


def derive_key(password, salt):
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=600_000,
    )
    return kdf.derive(password.encode())


def encrypt_file(path, password):
    path = Path(path)
    output = path.with_name(path.name + EXT)

    salt = os.urandom(16)
    nonce = os.urandom(12)

    key = derive_key(password, salt)
    encrypted = AESGCM(key).encrypt(
        nonce, path.read_bytes(), None
    )

    # Write encrypted data before deleting original
    output.write_bytes(salt + nonce + encrypted)

    path.unlink()
    print(f"Encrypted: {path}")


def decrypt_file(path, password):
    path = Path(path)
    data = path.read_bytes()

    if len(data) < 44:
        raise ValueError("Invalid encrypted file")

    salt = data[:16]
    nonce = data[16:28]
    encrypted = data[28:]

    key = derive_key(password, salt)
    decrypted = AESGCM(key).decrypt(nonce, encrypted, None)

    output = path.with_name(path.name[:-len(EXT)])

    # Write decrypted data before deleting encrypted file
    output.write_bytes(decrypted)

    path.unlink()
    print(f"Decrypted: {output}")


def process(target, password, mode):
    target = Path(target)

    if not target.exists():
        print(f"Not found: {target}")
        return

    if target.is_file():
        paths = [target]
    elif target.is_dir():
        paths = [
            Path(root) / filename
            for root, _, files in os.walk(target)
            for filename in files
        ]
    else:
        return

    for path in paths:
        try:
            if mode == "-e":
                if not path.name.endswith(EXT):
                    encrypt_file(path, password)

            elif path.name.endswith(EXT):
                decrypt_file(path, password)

        except Exception as e:
            print(f"Failed: {path}: {e}")


if __name__ == "__main__":
    if len(sys.argv) < 3 or sys.argv[1] not in ("-e", "-d"):
        print("Usage: python encrypt.py [-e|-d] file_or_folder [...]")
        sys.exit(1)

    mode = sys.argv[1]

    password = getpass.getpass("Password: ")

    if not password:
        sys.exit("Password cannot be empty")

    if mode == "-e":
        confirmation = getpass.getpass("Confirm password: ")

        if password != confirmation:
            sys.exit("Passwords do not match!")

    for target in sys.argv[2:]:
        process(target, password, mode)
