"""서비스에서 알리는 실패. 화면에 어떻게 보여 줄지는 main.py의 전역 처리가 정한다."""


class AppError(Exception):
    """사용자에게 안내할 수 있는 실패의 부모. status_code 와 제목을 함께 가진다."""

    status_code = 400
    title = "요청을 처리할 수 없습니다"


class NotFound(AppError):
    """찾는 데이터가 없다 (남의 예약도 없는 것으로 알린다)."""

    status_code = 404
    title = "해당 데이터를 찾을 수 없습니다"


class RuleError(AppError):
    """업무 규칙에 어긋난다. 메시지를 사용자에게 보여 준다."""


class SocialLoginError(AppError):
    """소셜 로그인을 마치지 못했다."""

    title = "소셜 로그인을 마치지 못했습니다"
