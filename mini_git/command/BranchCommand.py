"""BRANCH 명령 핸들러 모듈."""

from mini_git.cli.OutputFormatter import OutputFormatter
from mini_git.core.Repository import Repository
from mini_git.exception.InvalidArgsError import InvalidArgsError
from mini_git.interface.CommandHandler import CommandHandler
from mini_git.model.CommandRequest import CommandRequest
from mini_git.model.CommandResult import CommandResult


class BranchCommand(CommandHandler):
    """BRANCH <branch_name> 명령을 처리하여 새 브랜치를 생성한다."""

    def __init__(self, repository: Repository, formatter: OutputFormatter) -> None:
        """저장소와 출력 포맷터를 주입받는다."""
        self._repository = repository
        self._formatter = formatter

    @property
    def name(self) -> str:
        """명령어 식별자 'BRANCH'를 반환한다."""
        return "BRANCH"

    def execute(self, request: CommandRequest) -> CommandResult:
        """브랜치 이름 유효성을 검증하고 현재 HEAD 위치에 브랜치를 생성한다."""
        if request.options or len(request.args) != 1:
            raise InvalidArgsError("Usage: BRANCH <branch_name>")

        branch_name = request.args[0].strip()
        if not branch_name or any(ch.isspace() for ch in branch_name):
            raise InvalidArgsError("Branch name must be non-empty without whitespace")

        self._repository.create_branch(branch_name)
        return CommandResult(output=self._formatter.format_branch_created(branch_name))
