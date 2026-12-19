"""저장소 미초기화 상태 예외 모듈."""

from mini_git.exception.MiniGitError import MiniGitError


class RepositoryNotInitializedError(MiniGitError):
    """INIT 명령 실행 전에 저장소 명령을 호출했을 때 발생하는 예외."""

    def __init__(self) -> None:
        """초기화 안내 메시지를 담아 예외를 초기화한다."""
        super().__init__("Repository not initialized. Run INIT <user_name> first.")
