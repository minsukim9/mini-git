"""존재하지 않는 커밋 해시 참조 예외 모듈."""

from mini_git.exception.MiniGitError import MiniGitError


class UnknownCommitError(MiniGitError):
    """존재하지 않는 커밋 해시를 조회하거나 참조했을 때 발생하는 예외."""

    def __init__(self, commit_hash: str) -> None:
        """표준 'Unknown commit: <hash>' 메시지를 설정한다."""
        self.commit_hash = commit_hash
        super().__init__(f"Unknown commit: {commit_hash}")
