import sys
from pathlib import Path

import pytest

from skillrepo.providers.command import CommandProvider
from skillrepo.providers.base import ProviderError
from skillrepo.scanner import scan_inboxes
from skillrepo.storage import atomic_write_text
from skillrepo.watcher import WatchLock

from .conftest import make_skill


def test_path_traversal_is_blocked(repo):
    with pytest.raises(ValueError):
        repo.safe_path("../outside")


def test_atomic_write(repo):
    path = repo.root / "atomic" / "file.txt"
    atomic_write_text(path, "sicher")
    assert path.read_text(encoding="utf-8") == "sicher"
    assert not list(path.parent.glob("*.tmp"))


def test_command_provider_rejects_bad_json(repo):
    make_skill(repo)
    from skillrepo.analyzer import build_request
    from skillrepo.scanner import scan_inboxes
    source = repo.skills_dir / "test-skill" / "prompts" / "inbox" / "x.md"
    source.write_text("x", encoding="utf-8")
    request = build_request(repo, scan_inboxes(repo).records[0])
    provider = CommandProvider([sys.executable, "-c", "print('not-json')"])
    with pytest.raises(ProviderError):
        provider.analyze(request)


def test_command_provider_timeout(repo):
    make_skill(repo)
    from skillrepo.analyzer import build_request
    source = repo.skills_dir / "test-skill" / "prompts" / "inbox" / "x.md"
    source.write_text("x", encoding="utf-8")
    from skillrepo.scanner import scan_inboxes
    request = build_request(repo, scan_inboxes(repo).records[0])
    provider = CommandProvider([sys.executable, "-c", "import time; time.sleep(1)"], timeout_seconds=0)
    with pytest.raises(ProviderError):
        provider.analyze(request)


def test_watch_lock_prevents_parallel_run(repo):
    lock = WatchLock(repo.system_dir / "locks" / "watch.lock")
    with lock:
        with pytest.raises(RuntimeError):
            with WatchLock(repo.system_dir / "locks" / "watch.lock"):
                pass
