"""PATH 명령 핸들러 모듈."""

from mini_git.cli.OutputFormatter import OutputFormatter
from mini_git.core.Repository import Repository
from mini_git.exception.InvalidArgsError import InvalidArgsError
from mini_git.interface.CommandHandler import CommandHandler
from mini_git.model.CommandRequest import CommandRequest
from mini_git.model.CommandResult import CommandResult


class PathCommand(CommandHandler):
    """PATH <commit1> <commit2> 명령을 처리하여 두 커밋 간 최단 경로를 출력한다."""

    def __init__(self, repository: Repository, formatter: OutputFormatter) -> None:
        """저장소와 출력 포맷터를 주입받는다."""
        self._repository = repository
        self._formatter = formatter

    @property
    def name(self) -> str:
        """명령어 식별자 'PATH'를 반환한다."""
        return "PATH"

    def execute(self, request: CommandRequest) -> CommandResult:
        """두 커밋 해시 인자를 검증하고 무방향 최단 경로 결과를 반환한다."""
        if request.options or len(request.args) != 2:
            raise InvalidArgsError("Usage: PATH <commit1> <commit2>")

        commit1, commit2 = request.args[0].strip(), request.args[1].strip()
        if not commit1 or not commit2:
            raise InvalidArgsError("Usage: PATH <commit1> <commit2>")

        path = self._repository.shortest_path(commit1, commit2)
        return CommandResult(output=self._formatter.format_path(path))
