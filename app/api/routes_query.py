import json

from fastapi import APIRouter, Depends
from fastapi.exceptions import RequestValidationError
from sqlalchemy.orm import Session

from app.application.use_cases.natural_language_query_use_case import NaturalLanguageQueryUseCase
from app.core.database import engine, get_db
from app.domain.exceptions import AIServiceError, QueryExecutionError, UnsafeQueryError
from app.infrastructure.ai.gemini_adapter import GeminiAdapter
from app.infrastructure.db.query_executor import SQLAlchemyQueryExecutor
from app.infrastructure.db.schema_inspector import SQLAlchemySchemaInspector
from app.schemas.query import QueryRequest, QueryResponse
from fastapi import HTTPException

router = APIRouter()

# Shared schema inspector — introspects the DB once and caches the result.
_schema_inspector = SQLAlchemySchemaInspector(engine)


def _build_use_case(db: Session = Depends(get_db)) -> NaturalLanguageQueryUseCase:
    """FastAPI dependency that wires the concrete adapters into the use case."""
    return NaturalLanguageQueryUseCase(
        ai_service=GeminiAdapter(_schema_inspector),
        executor=SQLAlchemyQueryExecutor(db),
    )


@router.post("/query/", response_model=QueryResponse)
def run_natural_language_query(
    request: QueryRequest,
    use_case: NaturalLanguageQueryUseCase = Depends(_build_use_case),
) -> QueryResponse:
    # Validation (length, empty) is handled by QueryRequest schema validators.
    try:
        result = use_case.execute(request.natural_language_query)
    except UnsafeQueryError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except AIServiceError as exc:
        raise HTTPException(status_code=503, detail=str(exc))
    except QueryExecutionError as exc:
        raise HTTPException(status_code=422, detail=str(exc))

    return QueryResponse(
        natural_language_query=result.natural_language_query,
        sql_query=result.sql_query,
        results={"data": result.rows},
        results_json=json.dumps(result.rows, ensure_ascii=False, indent=2, default=str),
        interpretation=result.interpretation,
    )
