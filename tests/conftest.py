import pytest
from fxledger.storage.database import Database
from fxledger.storage.repositories import Repository


@pytest.fixture
def repository(tmp_path):
    return Repository(Database(tmp_path / "test.sqlite3"))
