"""SWITCH 명령 핸들러 모듈."""

from mini_git.cli.OutputFormatter import OutputFormatter
from mini_git.core.Repository import Repository
from mini_git.exception.InvalidArgsError import InvalidArgsError
from mini_git.interface.CommandHandler import CommandHandler
from mini_git.model.CommandRequest import CommandRequest
from mini_git.model.CommandResult import CommandResult


class SwitchCommand(CommandHandler):
    """SWITCH <branch_name> 명령을 처리하여 HEAD 브랜치를 전환한다."""

    def __init__(self, repository: Repository, formatter: OutputFormatter) -> None:
        """저장소와 출력 포맷터를 주입받는다."""
        self._repository = repository
        self._formatter = formatter

    @property
    def name(self) -> str:
        """명령어 식별자 'SWITCH'를 반환한다."""
        return "SWITCH"

    def execute(self, request: CommandRequest) -> CommandResult:
        """대상 브랜치 이름을 검증하고 HEAD를 해당 브랜치로 이동한다."""
        if request.options or len(request.args) != 1 or not request.args[0].strip():
            raise InvalidArgsError("Usage: SWITCH <branch_name>")

        branch_name = request.args[0].strip()
        self._repository.switch_branch(branch_name)
        return CommandResult(output=self._formatter.format_branch_switched(branch_name))
