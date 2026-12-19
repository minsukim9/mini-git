"""테스트용 결정적 시계(FakeClock) 모듈."""

from datetime import datetime, timedelta


class FakeClock:
    """호출할 때마다 일정 간격으로 시각이 증가하는 테스트용 시계."""

    def __init__(self, start: datetime | None = None, step_seconds: int = 60) -> None:
        """시작 시각과 호출당 증가 초를 설정한다."""
        self._current = start or datetime(2024, 1, 15, 9, 0, 0)
        self._step = timedelta(seconds=step_seconds)

    def __call__(self) -> datetime:
        """현재 시각을 반환하고 다음 호출을 위해 시각을 전진시킨다."""
        value = self._current
        self._current = self._current + self._step
        return value
