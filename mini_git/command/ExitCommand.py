"""EXIT 및 QUIT 명령 핸들러 모듈."""

from mini_git.exception.InvalidArgsError import InvalidArgsError
from mini_git.interface.CommandHandler import CommandHandler
from mini_git.model.CommandRequest import CommandRequest
from mini_git.model.CommandResult import CommandResult


class ExitCommand(CommandHandler):
    """REPL 루프를 종료하는 EXIT / QUIT 명령 핸들러."""

    def __init__(self, command_name: str) -> None:
        """등록할 종료 명령 이름(EXIT 또는 QUIT)을 설정한다."""
        self._name = command_name.upper()

    @property
    def name(self) -> str:
        """대문자 종료 명령어 이름을 반환한다."""
        return self._name

    def execute(self, request: CommandRequest) -> CommandResult:
        """불필요한 인자가 없으면 종료 플래그(should_exit=True)를 반환한다."""
        if request.args or request.options:
            raise InvalidArgsError(f"Usage: {self._name}")
        return CommandResult(output="Bye.", should_exit=True)
