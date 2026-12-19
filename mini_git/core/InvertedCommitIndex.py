"""역색인과 아호-코라식 구문 검증을 결합한 커밋 검색 모듈."""

from mini_git.core.AhoCorasickMatcher import AhoCorasickMatcher
from mini_git.interface.CommitIndex import CommitIndex
from mini_git.model.Commit import Commit


class InvertedCommitIndex(CommitIndex):
    """키워드와 작성자를 커밋 해시 목록으로 매핑하는 역색인 구현체.

    커밋 메시지는 공백 기준으로 분리(split)하고 소문자(lower)로 정규화하여 색인한다.
    작성자는 정확한 문자열을 키로 색인하여 전체 순회 없이 O(1)에 후보를 조회한다.
    """

    def __init__(self) -> None:
        """키워드 역색인, 작성자 역색인, 정규화 토큰 저장소를 초기화한다."""
        # dict[str, None]을 순서가 보존되는 O(1) 중복 제거 집합으로 활용한다.
        self._keyword_index: dict[str, dict[str, None]] = {}
        self._author_index: dict[str, dict[str, None]] = {}
        self._normalized_messages: dict[str, tuple[str, ...]] = {}

    def index_commit(self, commit: Commit) -> None:
        """커밋의 메시지 토큰과 작성자를 역색인에 추가한다."""
        tokens = self._tokenize(commit.message)
        for token in tokens:
            postings = self._keyword_index.setdefault(token, {})
            postings[commit.hash] = None

        author_postings = self._author_index.setdefault(commit.author, {})
        author_postings[commit.hash] = None

        self._normalized_messages[commit.hash] = tuple(tokens)

    def search_by_keyword(self, query: str) -> list[str]:
        """단일 또는 다중 토큰 키워드 질의에 해당하는 커밋 해시 목록을 반환한다.

        단일 키워드는 해시맵 조회 O(1) + 결과 복사 O(k)로 즉시 반환한다.
        다중 키워드는 가장 작은 포스팅 목록부터 교집합을 구해 후보만 검사한다.
        """
        tokens = self._tokenize(query)
        if not tokens:
            return []

        if len(tokens) == 1:
            postings = self._keyword_index.get(tokens[0])
            return list(postings.keys()) if postings else []

        posting_lists: list[dict[str, None]] = []
        for token in tokens:
            postings = self._keyword_index.get(token)
            if not postings:
                return []
            posting_lists.append(postings)

        # 후보 비교 횟수를 최소화하기 위해 가장 작은 포스팅 딕셔너리를 기준으로 교집합을 계산한다.
        smallest_postings = min(posting_lists, key=len)
        matcher = AhoCorasickMatcher([tokens])
        matched_hashes: list[str] = []

        for commit_hash in smallest_postings:
            if all(commit_hash in postings for postings in posting_lists):
                normalized_tokens = self._normalized_messages.get(commit_hash, ())
                if matcher.contains_match(normalized_tokens):
                    matched_hashes.append(commit_hash)

        return matched_hashes

    def search_by_author(self, author: str) -> list[str]:
        """작성자 역색인에서 해당 작성자의 커밋 해시 목록을 O(1) 조회로 반환한다."""
        postings = self._author_index.get(author)
        return list(postings.keys()) if postings else []

    def clear(self) -> None:
        """모든 역색인 데이터를 비운다."""
        self._keyword_index.clear()
        self._author_index.clear()
        self._normalized_messages.clear()

    @staticmethod
    def _tokenize(text: str) -> list[str]:
        """문자열을 공백으로 분리하고 소문자 토큰 리스트로 정규화한다."""
        return [token.lower() for token in text.split()]
