"""이미 존재하는 브랜치 중복 생성 예외 모듈."""

from mini_git.exception.MiniGitError import MiniGitError


class BranchAlreadyExistsError(MiniGitError):
    """이미 존재하는 브랜치 이름으로 생성을 시도했을 때 발생하는 예외."""

    def __init__(self, branch_name: str) -> None:
        """중복 브랜치 오류 메시지를 설정한다."""
        self.branch_name = branch_name
        super().__init__(f"Branch already exists: {branch_name}")
