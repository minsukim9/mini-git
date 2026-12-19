"""ANCESTORS 명령 핸들러 모듈."""

from mini_git.cli.OutputFormatter import OutputFormatter
from mini_git.core.Repository import Repository
from mini_git.exception.InvalidArgsError import InvalidArgsError
from mini_git.interface.CommandHandler import CommandHandler
from mini_git.model.CommandRequest import CommandRequest
from mini_git.model.CommandResult import CommandResult


class AncestorsCommand(CommandHandler):
    """ANCESTORS <commit_hash> 명령을 처리하여 모든 조상 커밋을 출력한다."""

    def __init__(self, repository: Repository, formatter: OutputFormatter) -> None:
        """저장소와 출력 포맷터를 주입받는다."""
        self._repository = repository
        self._formatter = formatter

    @property
    def name(self) -> str:
        """명령어 식별자 'ANCESTORS'를 반환한다."""
        return "ANCESTORS"

    def execute(self, request: CommandRequest) -> CommandResult:
        """커밋 해시 인자를 검증하고 도달 가능한 모든 조상 커밋 목록을 반환한다."""
        if request.options or len(request.args) != 1 or not request.args[0].strip():
            raise InvalidArgsError("Usage: ANCESTORS <commit_hash>")

        commit_hash = request.args[0].strip()
        ancestors = self._repository.ancestors(commit_hash)
        output = self._formatter.format_ancestors(commit_hash, ancestors)
        return CommandResult(output=output)
