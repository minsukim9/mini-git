"""CommitGraph 및 CommitGraphAnalyzer 단위 테스트 모듈."""

from datetime import datetime, timedelta
import unittest

from mini_git.core.CommitGraph import CommitGraph
from mini_git.core.CommitGraphAnalyzer import CommitGraphAnalyzer
from mini_git.core.MergeSorter import MergeSorter
from mini_git.exception.CycleDetectedError import CycleDetectedError
from mini_git.exception.DuplicateCommitError import DuplicateCommitError
from mini_git.exception.UnknownCommitError import UnknownCommitError
from mini_git.model.Commit import Commit


class CommitGraphAnalyzerTest(unittest.TestCase):
    """DAG 불변식, 위상 정렬, 최단 경로 사전순 동률 처리, 조상 탐색을 검증한다."""

    def setUp(self) -> None:
        """그래프 저장소와 탐색기를 초기화한다."""
        self.sorter: MergeSorter[object] = MergeSorter()
        self.graph = CommitGraph()
        self.analyzer = CommitGraphAnalyzer(sorter=self.sorter)
        self.base_time = datetime(2024, 1, 15, 9, 0, 0)

    def _make_commit(
        self,
        commit_hash: str,
        parents: tuple[str, ...] = (),
        offset_minutes: int = 0,
        author: str = "Alice",
    ) -> Commit:
        """테스트용 커밋 객체를 생성한다."""
        return Commit(
            hash=commit_hash,
            message=f"msg {commit_hash}",
            author=author,
            timestamp=self.base_time + timedelta(minutes=offset_minutes),
            parents=parents,
            sequence=offset_minutes,
        )

    def test_dag_rejects_duplicate_and_unknown_parents_and_self_cycle(self) -> None:
        """중복 해시, 미존재 부모 참조, 자기 순환 참조를 모두 차단한다."""
        c1 = self._make_commit("c1")
        self.graph.add_commit(c1)

        with self.assertRaises(DuplicateCommitError):
            self.graph.add_commit(c1)

        with self.assertRaises(UnknownCommitError):
            self.graph.add_commit(self._make_commit("c2", parents=("missing",)))

        with self.assertRaises(CycleDetectedError):
            self.graph.add_commit(self._make_commit("c3", parents=("c3",)))

    def test_topological_order_parents_always_before_children_with_multi_parent(self) -> None:
        """다이아몬드 다중 부모 DAG에서도 모든 부모가 자식보다 먼저 출력된다."""
        self.graph.add_commit(self._make_commit("r", (), 0))
        self.graph.add_commit(self._make_commit("a", ("r",), 10))
        self.graph.add_commit(self._make_commit("b", ("r",), 5))
        self.graph.add_commit(self._make_commit("m", ("a", "b"), 20))

        ordered_hashes = [c.hash for c in self.analyzer.topological_order(self.graph)]
        self.assertEqual(ordered_hashes, ["r", "b", "a", "m"])

    def test_shortest_path_lexicographical_tie_breaking_on_diamond(self) -> None:
        """동일 길이 최단 경로가 여러 개일 때 사전순 최소 경로를 선택한다."""
        # s -> b0 -> a1 -> t 와 s -> a2 -> z9 -> t 중 "s->a2->z9->t"가 사전순으로 더 작다.
        self.graph.add_commit(self._make_commit("s", (), 0))
        self.graph.add_commit(self._make_commit("b0", ("s",), 1))
        self.graph.add_commit(self._make_commit("a2", ("s",), 2))
        self.graph.add_commit(self._make_commit("a1", ("b0",), 3))
        self.graph.add_commit(self._make_commit("z9", ("a2",), 4))
        self.graph.add_commit(self._make_commit("t", ("a1", "z9"), 5))

        path = self.analyzer.shortest_path(self.graph, "s", "t")
        self.assertEqual(path, ["s", "a2", "z9", "t"])

    def test_shortest_path_returns_none_when_disconnected(self) -> None:
        """연결되지 않은 두 커밋 사이의 최단 경로 조회 시 None을 반환한다."""
        self.graph.add_commit(self._make_commit("r1", (), 0))
        self.graph.add_commit(self._make_commit("r2", (), 1))
        self.assertIsNone(self.analyzer.shortest_path(self.graph, "r1", "r2"))

    def test_shortest_path_same_node(self) -> None:
        """동일 커밋을 시작과 끝으로 지정하면 길이 1 경로를 반환한다."""
        self.graph.add_commit(self._make_commit("r1", (), 0))
        self.assertEqual(self.analyzer.shortest_path(self.graph, "r1", "r1"), ["r1"])

    def test_ancestors_returns_all_reachable_without_duplicates(self) -> None:
        """다중 부모 DAG에서 모든 조상 커밋을 중복 없이 빠짐없이 반환한다."""
        self.graph.add_commit(self._make_commit("r", (), 0))
        self.graph.add_commit(self._make_commit("a", ("r",), 1))
        self.graph.add_commit(self._make_commit("b", ("r",), 2))
        self.graph.add_commit(self._make_commit("m", ("a", "b"), 3))

        ancestor_hashes = [c.hash for c in self.analyzer.ancestors(self.graph, "m")]
        self.assertEqual(set(ancestor_hashes), {"r", "a", "b"})
        self.assertEqual(len(ancestor_hashes), 3)
        self.assertEqual(self.analyzer.ancestors(self.graph, "r"), [])
