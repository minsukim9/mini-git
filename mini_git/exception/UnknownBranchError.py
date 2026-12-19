"""존재하지 않는 브랜치 참조 예외 모듈."""

from mini_git.exception.MiniGitError import MiniGitError


class UnknownBranchError(MiniGitError):
    """존재하지 않는 브랜치 이름을 지정했을 때 발생하는 예외."""

    def __init__(self, branch_name: str) -> None:
        """표준 'Unknown branch: <name>' 메시지를 설정한다."""
        self.branch_name = branch_name
        super().__init__(f"Unknown branch: {branch_name}")
