import json
import re
from datetime import datetime

import google.genai as genai
from google.genai import types as genai_types

from app.core.config import settings
from app.core.logger import log
from app.domain.exceptions import AIServiceError
from app.domain.ports.ai_port import NLToSQLPort
from app.domain.ports.schema_port import SchemaInspectorPort

_BUSINESS_RULES = """
## CONVENÇÕES DO DOMÍNIO

### Status de pedidos
- "Vendas", "receita", "faturamento" → filtrar SEMPRE orders.status = 'completed'
- Cancelados / reembolsados apenas se o usuário pedir explicitamente

### Métricas-padrão
- Receita líquida (padrão): SUM(oi.quantity * oi.price_at_time_of_purchase * (1 - COALESCE(oi.discount_percent, 0) / 100))
- Receita bruta (se pedir "bruto"): SUM(oi.quantity * oi.price_at_time_of_purchase)
- Quantidade vendida: SUM(oi.quantity)
- Nº de pedidos: COUNT(DISTINCT o.id)
- Clientes únicos: COUNT(DISTINCT o.customer_id)
- Ticket médio: receita_total / NULLIF(COUNT(DISTINCT o.id), 0)

### Aliases obrigatórios (português)
product_name, category_name, platform_name, total_revenue, quantity_sold,
region, payment_method, customer_name, mes, ano, dia, faixa_etaria

### Aliases de tabela
p (products), c (categories), pl (platforms), o (orders),
oi (order_items), cust (customers), seg (customer_segments)

### Boas práticas SQL
- COALESCE(oi.discount_percent, 0) em toda fórmula de receita líquida
- NULLIF(denominador, 0) em divisões para evitar divisão por zero
- GROUP BY com TODAS as colunas não agregadas do SELECT
- ORDER BY + LIMIT em rankings (padrão 30 se não especificado)

### Contexto do domínio (valores típicos)
- categories.name → gênero do jogo: Ação, RPG, FPS, Esportes, Aventura, Indie, Estratégia, Simulação
- platforms.name → PC, PlayStation 5, Xbox Series X|S, Nintendo Switch, Steam
- customers.region → Sul, Sudeste, Nordeste, Norte, Centro-Oeste
- orders.payment_method → pix, cartao_credito, boleto, carteira
- orders.status → completed, cancelled, refunded
"""


class GeminiAdapter(NLToSQLPort):
    """
    Adapter that implements NLToSQLPort using Google Gemini (google-genai SDK).

    The database schema is discovered at runtime via SchemaInspectorPort.
    The current date is injected dynamically on every call.
    """

    def __init__(self, schema_inspector: SchemaInspectorPort) -> None:
        self._schema_inspector = schema_inspector
        self._client = genai.Client(api_key=settings.GOOGLE_API_KEY)

    def convert(self, natural_language_query: str) -> tuple[str, str]:
        schema_ddl = self._schema_inspector.get_schema_ddl()
        prompt = self._build_prompt(natural_language_query, schema_ddl)

        try:
            response = self._client.models.generate_content(
                model=settings.GOOGLE_MODEL,
                contents=prompt,
                config=genai_types.GenerateContentConfig(
                    response_mime_type="application/json",
                ),
            )
            return self._parse_response(response.text)
        except AIServiceError:
            raise
        except Exception as exc:
            log.error("Gemini API error: {}", exc)
            raise AIServiceError(f"Serviço de IA indisponível: {exc}") from exc

    def _build_prompt(self, query: str, schema_ddl: str) -> str:
        today = datetime.now().strftime("%Y-%m-%d")
        return f"""Você é um analista de dados especialista em PostgreSQL para uma loja de jogos digitais.
Converta a pergunta do usuário em SQL válido para PostgreSQL.

## SCHEMA DO BANCO (detectado automaticamente em {today})
{schema_ddl}

## DATA DE HOJE: {today}
Use CURRENT_DATE para todas as datas relativas ("este mês", "últimos 30 dias", etc.).

{_BUSINESS_RULES}

## PERGUNTA DO USUÁRIO
{query}

## FORMATO DE RESPOSTA — retorne APENAS um objeto JSON com estes dois campos:
{{
  "interpretation": "2 a 4 frases em português descrevendo o que foi entendido e como foi calculado",
  "sql": "SELECT ... (SQL válido para PostgreSQL, sem ponto-e-vírgula no final)"
}}"""

    def _parse_response(self, raw: str) -> tuple[str, str]:
        cleaned = re.sub(r"```(?:json)?|```", "", raw).strip()
        try:
            data = json.loads(cleaned)
        except json.JSONDecodeError as exc:
            log.error("Resposta inválida do Gemini: {}", raw[:500])
            raise AIServiceError("A IA retornou uma resposta em formato inválido.") from exc

        if not isinstance(data, dict):
            log.error("Gemini retornou {} em vez de objeto JSON.", type(data).__name__)
            raise AIServiceError("A IA retornou um formato inesperado.")

        interpretation = str(data.get("interpretation", "")).strip()
        sql = str(data.get("sql", "")).strip().rstrip(";")

        if not sql:
            raise AIServiceError("A IA não gerou um SQL válido para esta pergunta.")

        return interpretation, sql
