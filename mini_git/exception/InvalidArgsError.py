"""잘못된 명령어 인자 또는 문법 오류 예외 모듈."""

from mini_git.exception.MiniGitError import MiniGitError


class InvalidArgsError(MiniGitError):
    """명령어 문법이나 인자가 유효하지 않을 때 발생하는 예외."""

    def __init__(self, detail: str = "") -> None:
        """표준 'Invalid args' 접두사를 포함한 예외 메시지를 초기화한다."""
        message = f"Invalid args: {detail}" if detail else "Invalid args"
        super().__init__(message)
