"""COMMIT 명령 핸들러 모듈."""

from mini_git.cli.OutputFormatter import OutputFormatter
from mini_git.core.Repository import Repository
from mini_git.exception.InvalidArgsError import InvalidArgsError
from mini_git.interface.CommandHandler import CommandHandler
from mini_git.model.CommandRequest import CommandRequest
from mini_git.model.CommandResult import CommandResult


class CommitCommand(CommandHandler):
    """COMMIT <message> 명령을 처리하여 새 커밋을 생성한다."""

    def __init__(self, repository: Repository, formatter: OutputFormatter) -> None:
        """저장소와 출력 포맷터를 주입받는다."""
        self._repository = repository
        self._formatter = formatter

    @property
    def name(self) -> str:
        """명령어 식별자 'COMMIT'을 반환한다."""
        return "COMMIT"

    def execute(self, request: CommandRequest) -> CommandResult:
        """커밋 메시지를 검증하고 새 커밋을 생성한 뒤 결과를 포맷팅한다."""
        if request.options or len(request.args) != 1 or not request.args[0].strip():
            raise InvalidArgsError('Usage: COMMIT "<message>"')

        message = request.args[0]
        commit = self._repository.commit(message)
        output = self._formatter.format_commit_created(
            branch_name=self._repository.current_branch,
            commit=commit,
        )
        return CommandResult(output=output)
