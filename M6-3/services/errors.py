"""서비스에서 알리는 실패. 화면에 어떻게 보여 줄지는 라우터와 main.py가 정한다."""


class NotFound(Exception):
    """찾는 데이터가 없다 (남의 예약도 없는 것으로 알린다)."""


class RuleError(Exception):
    """업무 규칙에 어긋난다. 메시지를 사용자에게 보여 준다."""
