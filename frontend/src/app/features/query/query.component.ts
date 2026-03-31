// Componente de consulta em linguagem natural: histórico, abas Resultado/JSON/SQL
import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { ApiService, QueryResponse } from '../../core/api.service';

const HISTORY_KEY = 'gamestore_query_history';
const HISTORY_MAX = 20;

type ResultTab = 'resultado' | 'json' | 'sql';

@Component({
  selector: 'app-query',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './query.component.html',
  styleUrls: ['./query.component.scss'],
})
export class QueryComponent {
  query = '';
  loading = false;
  error: string | null = null;
  response: QueryResponse | null = null;
  activeTab: ResultTab = 'resultado';
  copyFeedback = false;
  history: string[] = [];

  constructor(private api: ApiService) {
    this.loadHistory();
  }

  private loadHistory(): void {
    try {
      const raw = localStorage.getItem(HISTORY_KEY);
      this.history = raw ? JSON.parse(raw) : [];
    } catch {
      this.history = [];
    }
  }

  private saveToHistory(q: string): void {
    const trimmed = q.trim();
    if (!trimmed) return;
    this.history = [trimmed, ...this.history.filter((x) => x !== trimmed)].slice(0, HISTORY_MAX);
    try {
      localStorage.setItem(HISTORY_KEY, JSON.stringify(this.history));
    } catch {
      // ignore
    }
  }

  get isGrouped(): boolean {
    if (!this.response?.results) return false;
    const keys = Object.keys(this.response.results);
    if (keys.length === 0) return false;
    if (keys.length === 1 && keys[0] === 'data') return false;
    return true;
  }

  get groupKeys(): string[] {
    if (!this.response?.results) return [];
    return Object.keys(this.response.results).filter((k) => k !== 'data');
  }

  get dataList(): unknown[] {
    if (!this.response?.results) return [];
    const data = this.response.results['data'];
    return Array.isArray(data) ? data : [];
  }

  itemsForGroup(key: string): unknown[] {
    const val = this.response?.results[key];
    return Array.isArray(val) ? val : [];
  }

  get tableKeys(): string[] {
    const first = this.dataList[0];
    if (first && typeof first === 'object' && !Array.isArray(first)) {
      return Object.keys(first as Record<string, unknown>);
    }
    return [];
  }

  getCellValue(row: unknown, key: string): string {
    if (row == null || typeof row !== 'object' || Array.isArray(row)) return '';
    const r = row as Record<string, unknown>;
    const v = r[key];
    if (v == null) return '';
    if (typeof v === 'object') return JSON.stringify(v);
    return String(v);
  }

  itemLabel(item: unknown): string {
    if (item == null) return '';
    if (typeof item === 'object' && !Array.isArray(item)) {
      const o = item as Record<string, unknown>;
      const name =
        o['product_name'] != null
          ? String(o['product_name'])
          : o['name'] != null
            ? String(o['name'])
            : '';
      const revenue =
        o['total_revenue'] != null
          ? Number(o['total_revenue'])
          : o['revenue'] != null
            ? Number(o['revenue'])
            : null;
      const qty =
        o['quantity_sold'] != null
          ? Number(o['quantity_sold'])
          : o['total_sold'] != null
            ? Number(o['total_sold'])
            : null;
      if (revenue != null && !isNaN(revenue))
        return `${name} — R$ ${revenue.toLocaleString('pt-BR', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;
      if (qty != null && !isNaN(qty)) return `${name} — ${qty} un.`;
      return name || JSON.stringify(item);
    }
    return String(item);
  }

  setQuery(q: string): void {
    this.query = q;
    this.error = null;
    this.response = null;
  }

  setTab(tab: ResultTab): void {
    this.activeTab = tab;
  }

  copyJson(): void {
    if (!this.response?.results_json) return;
    navigator.clipboard.writeText(this.response.results_json).then(() => {
      this.copyFeedback = true;
      setTimeout(() => (this.copyFeedback = false), 2000);
    });
  }

  submit(): void {
    this.query = this.query.trim();
    if (!this.query) return;
    this.loading = true;
    this.error = null;
    this.response = null;
    this.activeTab = 'resultado';
    this.api.runQuery({ natural_language_query: this.query }).subscribe({
      next: (res: QueryResponse) => {
        this.response = res;
        this.saveToHistory(this.query);
        this.loading = false;
      },
      error: (err: { error?: { detail?: string }; message?: string }) => {
        this.error = err?.error?.detail || err?.message || 'Erro ao executar consulta.';
        this.loading = false;
      },
    });
  }
}
