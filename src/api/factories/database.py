from fastapi import Request
from odmantic import AIOEngine


def get_engine(request: Request) -> AIOEngine:
    """The engine created at startup in `src.main.lifespan`. Override this in tests."""
    return request.app.state.engine
