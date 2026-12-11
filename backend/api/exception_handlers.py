from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from api.services import InvalidTraitsError, PairNotFoundError


def register_exception_handlers(app: FastAPI) -> None:
    """Translate business exceptions into HTTP error responses, for every route."""

    @app.exception_handler(PairNotFoundError)
    async def _pair_not_found(_: Request, error: PairNotFoundError) -> JSONResponse:
        return _error_response(404, "not_found", ["path", "pair_id"], error)

    @app.exception_handler(InvalidTraitsError)
    async def _invalid_traits(_: Request, error: InvalidTraitsError) -> JSONResponse:
        return _error_response(422, "invalid_traits", ["body", "traits"], error)


def _error_response(
    status_code: int, error_type: str, loc: list[str], error: Exception
) -> JSONResponse:
    """Build an error in the same format as FastAPI's validation errors."""
    return JSONResponse(
        status_code=status_code,
        content={"detail": [{"type": error_type, "loc": loc, "msg": str(error)}]},
    )
