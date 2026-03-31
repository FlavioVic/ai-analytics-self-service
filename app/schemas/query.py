from typing import Any, Dict

from pydantic import BaseModel, Field, field_validator

from app.core.config import settings


class QueryRequest(BaseModel):
    natural_language_query: str = Field(
        ...,
        min_length=1,
        description="Pergunta em linguagem natural sobre os dados da loja.",
    )

    @field_validator("natural_language_query")
    @classmethod
    def strip_and_check_length(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("A pergunta não pode ser vazia.")
        if len(v) > settings.MAX_NL_QUERY_LENGTH:
            raise ValueError(
                f"Pergunta muito longa. Máximo: {settings.MAX_NL_QUERY_LENGTH} caracteres."
            )
        return v


class QueryResponse(BaseModel):
    natural_language_query: str
    sql_query: str
    results: Dict[str, Any]
    results_json: str
    interpretation: str = ""
