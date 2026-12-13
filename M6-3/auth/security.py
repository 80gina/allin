"""비밀번호를 해시(되돌릴 수 없는 값)로 바꾸고 확인한다."""
import bcrypt


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def verify_password(password: str, password_hash: str) -> bool:
    data = password.encode()
    if not password_hash.startswith("$2"):  # 소셜 로그인 계정은 비밀번호가 없다
        return False
    if len(data) > 72:  # bcrypt가 처리할 수 있는 최대 길이
        return False
    return bcrypt.checkpw(data, password_hash.encode())
