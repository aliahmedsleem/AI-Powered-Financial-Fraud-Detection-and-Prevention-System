"""Print local environment settings; never commit generated secrets."""
import getpass
import secrets
from pwdlib import PasswordHash

def main():
    password = getpass.getpass("Choose analyst password (12+ characters): ")
    if len(password) < 12:
        raise SystemExit("Password too short")
    print("AUTH_SECRET=" + secrets.token_hex(32))
    print("ANALYST_USERNAME=analyst")
    print("ANALYST_PASSWORD_HASH=" + PasswordHash.recommended().hash(password))

if __name__ == "__main__":
    main()
