"""중복 커밋 해시 저장 시도 예외 모듈."""

from mini_git.exception.MiniGitError import MiniGitError


class DuplicateCommitError(MiniGitError):
    """이미 존재하는 커밋 해시를 그래프에 다시 추가할 때 발생하는 예외."""

    def __init__(self, commit_hash: str) -> None:
        """중복 커밋 해시 오류 메시지를 설정한다."""
        self.commit_hash = commit_hash
        super().__init__(f"Duplicate commit hash: {commit_hash}")
