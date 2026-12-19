"""INIT 명령 핸들러 모듈."""

from mini_git.cli.OutputFormatter import OutputFormatter
from mini_git.core.Repository import Repository
from mini_git.exception.InvalidArgsError import InvalidArgsError
from mini_git.interface.CommandHandler import CommandHandler
from mini_git.model.CommandRequest import CommandRequest
from mini_git.model.CommandResult import CommandResult


class InitCommand(CommandHandler):
    """INIT <user_name> 명령을 처리하여 저장소를 초기화한다."""

    def __init__(self, repository: Repository, formatter: OutputFormatter) -> None:
        """저장소와 출력 포맷터를 주입받는다."""
        self._repository = repository
        self._formatter = formatter

    @property
    def name(self) -> str:
        """명령어 식별자 'INIT'을 반환한다."""
        return "INIT"

    def execute(self, request: CommandRequest) -> CommandResult:
        """사용자 이름 인자를 검증하고 저장소를 초기화한다."""
        if request.options or len(request.args) != 1 or not request.args[0].strip():
            raise InvalidArgsError("Usage: INIT <user_name>")

        user_name = request.args[0].strip()
        self._repository.init(user_name)
        output = self._formatter.format_init(
            branch_name=self._repository.current_branch,
            user_name=self._repository.current_author,
        )
        return CommandResult(output=output)
