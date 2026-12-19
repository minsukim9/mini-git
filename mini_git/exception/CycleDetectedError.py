"""DAG 비순환 불변식 위반(순환 감지) 예외 모듈."""

from mini_git.exception.MiniGitError import MiniGitError


class CycleDetectedError(MiniGitError):
    """커밋 그래프에서 순환(Cycle)이 감지되었을 때 발생하는 예외."""

    def __init__(self, detail: str = "Cycle detected in commit graph") -> None:
        """순환 감지 상세 메시지로 예외를 초기화한다."""
        super().__init__(detail)
