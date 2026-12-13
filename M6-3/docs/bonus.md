# 보너스 과제

| 과제 | 구현 | 위치 |
| --- | --- | --- |
| 전역 예외 처리 | 커스텀 예외 `AppError`와 `@app.exception_handler`로 400·404·405·500을 같은 화면에 안내 | `main.py`, `services/errors.py`, `templates/error.html` |
| 검색·필터 | `/rooms?q=&capacity=&price=`, 입력한 조건만 더하는 동적 쿼리 | `repositories/room_repository.py` |
| OAuth2 소셜 로그인 | GitHub, Authorization Code Flow, `state` 확인 | `services/social_service.py`, `routers/auth_router.py` |
| 비밀번호 해싱·회원가입 | `/signup`, bcrypt 해시 저장 | `services/auth_service.py` |
| 외부 배포 | 설정 방법만 작성, **배포는 미실행** | 아래 5번 |

## 1. 확인 결과

앱을 임시 폴더에 복사해 서버를 띄우고 HTTP 요청으로 확인했습니다. GitHub와 통신하는 부분은 **가짜 응답으로 바꿔** 시험했으므로, 실제 GitHub 로그인은 **미실행**입니다.

```text
OK   없는 주소 404 안내 화면
OK   GET /logout 405 안내 화면
OK   예상 못 한 오류 500, 내부 내용 숨김
OK   보호 경로는 로그인으로
OK   가입 검사 3개 오류 400
OK   회원가입 후 자동 로그인
OK   중복 아이디 거절
OK   비밀번호는 bcrypt 해시로 저장
OK   가입한 계정으로 로그인
OK   이름 검색
OK   최소 인원 필터
OK   최대 요금 필터
OK   % 는 글자로 검색
OK   숫자 아닌 조건은 무시
OK   잘못된 번호 400
OK   없는 룸 404
OK   GitHub 버튼 보임
OK   GitHub 인증 주소로 이동 (state 포함)
OK   state 다르면 거절
OK   잘못된 code 거절
OK   GitHub 로그인 성공
OK   GitHub 회원 화면
OK   소셜 계정은 비밀번호 로그인 불가
OK   예약 신청
OK   결제 후 확정
OK   남의 예약은 404
26/26
```

## 2. GitHub 로그인 켜기

1. GitHub → Settings → Developer settings → OAuth Apps → New OAuth App
2. Homepage URL `http://localhost:8000`, Authorization callback URL `http://localhost:8000/auth/github/callback`
3. 발급받은 값을 환경변수로 넣고 서버를 실행합니다. 값은 코드·저장소·채팅에 적지 않습니다.

```powershell
$env:GITHUB_CLIENT_ID = Read-Host "Client ID"
$env:GITHUB_CLIENT_SECRET = Read-Host "Client Secret"
.venv\Scripts\python -m uvicorn main:app --port 8000
```

환경변수가 없으면 버튼이 보이지 않고 `/auth/github`는 404입니다.

## 3. 선택한 방식

> ✏️ 초안입니다. 본인 말로 고쳐 쓰세요.

- 소셜 계정은 `github:번호`를 아이디로 저장합니다. 아이디에 `:`는 가입에서 쓸 수 없어 겹치지 않고, 표 구조를 바꾸지 않아도 됩니다. 비밀번호 칸은 `!`라서 비밀번호로는 로그인할 수 없습니다.
- `state`는 다른 사이트가 만든 콜백 주소로 내 계정이 바뀌는 것을 막습니다.

## 4. 남은 한계

누구나 가입해 룸을 바꿀 수 있습니다. 로그인 시도 횟수 제한은 없습니다. 폼에 별도의 CSRF 토큰은 없고 `same_site=lax` 쿠키에 기댑니다.

## 5. 외부 배포 (Render, 본인이 실행)

| 항목 | 값 |
| --- | --- |
| Root Directory | `M6-3` |
| Build Command | `pip install -r requirements.txt` |
| Start Command | `uvicorn main:app --host 0.0.0.0 --port $PORT` |
| 환경변수 | `SECRET_KEY`(긴 임의 값), `HTTPS_ONLY=1`, `BASE_URL=https://서비스이름.onrender.com` |

배포 뒤에는 GitHub OAuth App의 callback URL도 배포 주소로 바꿉니다. 무료 서비스는 다시 시작하면 `database.db`가 처음 상태로 돌아갑니다.
