"""LOG 명령 핸들러 모듈."""

from mini_git.cli.OutputFormatter import OutputFormatter
from mini_git.core.Repository import Repository
from mini_git.exception.InvalidArgsError import InvalidArgsError
from mini_git.interface.CommandHandler import CommandHandler
from mini_git.model.CommandRequest import CommandRequest
from mini_git.model.CommandResult import CommandResult


class LogCommand(CommandHandler):
    """LOG 및 LOG --sort-by=date|author 명령을 처리한다."""

    VALID_SORT_CRITERIA = frozenset({"date", "author"})

    def __init__(self, repository: Repository, formatter: OutputFormatter) -> None:
        """저장소와 출력 포맷터를 주입받는다."""
        self._repository = repository
        self._formatter = formatter

    @property
    def name(self) -> str:
        """명령어 식별자 'LOG'를 반환한다."""
        return "LOG"

    def execute(self, request: CommandRequest) -> CommandResult:
        """옵션 유무에 따라 위상 정렬 로그 또는 정렬 기준별 로그를 출력한다."""
        if request.args:
            raise InvalidArgsError("Usage: LOG [--sort-by=date|author]")

        if not request.options:
            commits = self._repository.log()
            branch_refs = self._repository.get_branch_refs_by_commit()
            output = self._formatter.format_log(
                commits=commits,
                branch_refs=branch_refs,
                head_branch=self._repository.current_branch,
            )
            return CommandResult(output=output)

        if set(request.options.keys()) != {"sort-by"}:
            raise InvalidArgsError("Usage: LOG [--sort-by=date|author]")

        sort_by = request.options["sort-by"].lower()
        if sort_by not in self.VALID_SORT_CRITERIA:
            raise InvalidArgsError("Usage: LOG [--sort-by=date|author]")

        commits = self._repository.log(sort_by=sort_by)
        return CommandResult(output=self._formatter.format_log(commits=commits))
