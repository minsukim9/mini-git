"""Mini Git 실행 엔트리 포인트 및 의존성 조립(Composition Root) 모듈."""

from collections.abc import Callable
from datetime import datetime
from typing import Any

from mini_git.cli.CommandParser import CommandParser
from mini_git.cli.MiniGitCLI import MiniGitCLI
from mini_git.cli.OutputFormatter import OutputFormatter
from mini_git.command.AncestorsCommand import AncestorsCommand
from mini_git.command.BranchCommand import BranchCommand
from mini_git.command.CommandDispatcher import CommandDispatcher
from mini_git.command.CommitCommand import CommitCommand
from mini_git.command.ExitCommand import ExitCommand
from mini_git.command.InitCommand import InitCommand
from mini_git.command.LogCommand import LogCommand
from mini_git.command.PathCommand import PathCommand
from mini_git.command.SearchCommand import SearchCommand
from mini_git.command.SwitchCommand import SwitchCommand
from mini_git.core.CommitGraph import CommitGraph
from mini_git.core.CommitGraphAnalyzer import CommitGraphAnalyzer
from mini_git.core.InvertedCommitIndex import InvertedCommitIndex
from mini_git.core.MergeSorter import MergeSorter
from mini_git.core.Repository import Repository
from mini_git.core.Sha256HashGenerator import Sha256HashGenerator


def create_app(
    input_fn: Callable[[str], str] = input,
    output_fn: Callable[[str], None] = print,
    clock: Callable[[], datetime] = datetime.now,
) -> MiniGitCLI:
    """의존성 주입(DI)으로 Mini Git 구성 요소를 조립해 CLI 인스턴스를 생성한다."""
    sorter: MergeSorter[Any] = MergeSorter()
    graph = CommitGraph()
    analyzer = CommitGraphAnalyzer(sorter=sorter)
    index = InvertedCommitIndex()
    hash_generator = Sha256HashGenerator()

    repository = Repository(
        graph=graph,
        analyzer=analyzer,
        index=index,
        hash_generator=hash_generator,
        sorter=sorter,
        clock=clock,
    )
    formatter = OutputFormatter()
    parser = CommandParser()

    dispatcher = CommandDispatcher(
        handlers=[
            InitCommand(repository, formatter),
            BranchCommand(repository, formatter),
            SwitchCommand(repository, formatter),
            CommitCommand(repository, formatter),
            LogCommand(repository, formatter),
            PathCommand(repository, formatter),
            AncestorsCommand(repository, formatter),
            SearchCommand(repository, formatter),
            ExitCommand("EXIT"),
            ExitCommand("QUIT"),
        ]
    )

    return MiniGitCLI(
        parser=parser,
        dispatcher=dispatcher,
        input_fn=input_fn,
        output_fn=output_fn,
    )


def main() -> None:
    """Mini Git 대화형 CLI 프로그램을 시작한다."""
    app = create_app()
    app.run()


if __name__ == "__main__":
    main()
