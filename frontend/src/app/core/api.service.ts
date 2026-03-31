// Serviço HTTP para a API de consulta em linguagem natural
import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';

const API_BASE = '/api/v1';

export interface QueryRequest {
  natural_language_query: string;
}

export interface QueryResponse {
  natural_language_query: string;
  sql_query: string;
  results: Record<string, unknown>;
  results_json: string;
  // O que a IA entendeu e pesquisou (2–4 frases em português)
  interpretation?: string;
}

@Injectable({ providedIn: 'root' })
export class ApiService {
  constructor(private http: HttpClient) {}

  runQuery(body: QueryRequest): Observable<QueryResponse> {
    return this.http.post<QueryResponse>(`${API_BASE}/query/`, body);
  }
}
