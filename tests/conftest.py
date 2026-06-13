import os
import sys
from typing import Generator

import pytest
from fastapi.testclient import TestClient

# Add src folder to system path dynamically to avoid ImportErrors during testing
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src")))

from main import app


@pytest.fixture(scope="session")
def client() -> Generator[TestClient, None, None]:
    """Provides a synchronous FastAPI TestClient pointing to the app."""
    with TestClient(app) as test_client:
        yield test_client
