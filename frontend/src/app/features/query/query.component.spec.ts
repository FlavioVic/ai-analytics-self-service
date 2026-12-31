import { ComponentFixture, TestBed } from '@angular/core/testing';
import { of, throwError } from 'rxjs';
import { ApiService, QueryResponse } from '../../core/api.service';
import { QueryComponent } from './query.component';

const HISTORY_KEY = 'gamestore_query_history';

function resposta(results: Record<string, unknown>): QueryResponse {
  return {
    natural_language_query: 'pergunta',
    sql_query: 'SELECT 1',
    results,
    results_json: JSON.stringify(results),
    interpretation: 'Entendi a pergunta.',
  };
}

describe('QueryComponent', () => {
  let fixture: ComponentFixture<QueryComponent>;
  let component: QueryComponent;
  let api: jasmine.SpyObj<ApiService>;

  beforeEach(async () => {
    localStorage.removeItem(HISTORY_KEY);
    api = jasmine.createSpyObj<ApiService>('ApiService', ['runQuery']);

    await TestBed.configureTestingModule({
      imports: [QueryComponent],
      providers: [{ provide: ApiService, useValue: api }],
    }).compileComponents();

    fixture = TestBed.createComponent(QueryComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  afterEach(() => localStorage.removeItem(HISTORY_KEY));

  describe('submit', () => {
    it('não chama a API com a pergunta vazia', () => {
      component.query = '   ';
      component.submit();
      expect(api.runQuery).not.toHaveBeenCalled();
    });

    it('envia a pergunta sem espaços nas pontas e guarda a resposta', () => {
      api.runQuery.and.returnValue(of(resposta({ data: [{ name: 'Celeste' }] })));
      component.query = '  top jogos  ';

      component.submit();

      expect(api.runQuery).toHaveBeenCalledWith({ natural_language_query: 'top jogos' });
      expect(component.response?.sql_query).toBe('SELECT 1');
      expect(component.loading).toBeFalse();
      expect(component.error).toBeNull();
    });

    it('mostra a mensagem de erro que a API devolve', () => {
      api.runQuery.and.returnValue(
        throwError(() => ({ error: { detail: 'Apenas consultas SELECT são permitidas.' } })),
      );
      component.query = 'apagar tudo';

      component.submit();

      expect(component.error).toBe('Apenas consultas SELECT são permitidas.');
      expect(component.loading).toBeFalse();
      expect(component.response).toBeNull();
    });

    it('usa uma mensagem padrão quando o erro não tem detalhe', () => {
      api.runQuery.and.returnValue(throwError(() => ({})));
      component.query = 'qualquer coisa';
      component.submit();
      expect(component.error).toBe('Erro ao executar consulta.');
    });

    it('volta para a aba Resultado a cada nova pergunta', () => {
      api.runQuery.and.returnValue(of(resposta({ data: [] })));
      component.setTab('sql');
      component.query = 'outra pergunta';
      component.submit();
      expect(component.activeTab).toBe('resultado');
    });
  });

  describe('histórico', () => {
    it('salva a pergunta no localStorage, sem repetir e com a mais recente primeiro', () => {
      api.runQuery.and.returnValue(of(resposta({ data: [] })));

      for (const q of ['a', 'b', 'a']) {
        component.query = q;
        component.submit();
      }

      expect(component.history).toEqual(['a', 'b']);
      expect(JSON.parse(localStorage.getItem(HISTORY_KEY) ?? '[]')).toEqual(['a', 'b']);
    });

    it('guarda no máximo 20 perguntas', () => {
      api.runQuery.and.returnValue(of(resposta({ data: [] })));
      for (let i = 0; i < 25; i++) {
        component.query = `pergunta ${i}`;
        component.submit();
      }
      expect(component.history.length).toBe(20);
      expect(component.history[0]).toBe('pergunta 24');
    });

    it('não salva pergunta que deu erro', () => {
      api.runQuery.and.returnValue(throwError(() => ({})));
      component.query = 'falhou';
      component.submit();
      expect(component.history).toEqual([]);
    });

    it('ignora um histórico corrompido no localStorage', () => {
      localStorage.setItem(HISTORY_KEY, '{não é json');
      const novo = TestBed.createComponent(QueryComponent).componentInstance;
      expect(novo.history).toEqual([]);
    });
  });

  describe('formatação do resultado', () => {
    it('monta as colunas da tabela a partir da primeira linha', () => {
      component.response = resposta({ data: [{ nome: 'Hades', preco: 50 }] });
      expect(component.tableKeys).toEqual(['nome', 'preco']);
      expect(component.isGrouped).toBeFalse();
    });

    it('reconhece resultado agrupado', () => {
      component.response = resposta({ PC: [{ name: 'A' }], Switch: [] });
      expect(component.isGrouped).toBeTrue();
      expect(component.groupKeys).toEqual(['PC', 'Switch']);
      expect(component.itemsForGroup('PC').length).toBe(1);
    });

    it('converte células vazias e objetos em texto', () => {
      expect(component.getCellValue({ a: null }, 'a')).toBe('');
      expect(component.getCellValue({ a: { b: 1 } }, 'a')).toBe('{"b":1}');
      expect(component.getCellValue({ a: 3 }, 'a')).toBe('3');
      expect(component.getCellValue('texto', 'a')).toBe('');
    });

    it('formata receita em reais e quantidade em unidades', () => {
      expect(component.itemLabel({ product_name: 'Hades', total_revenue: 1234.5 })).toBe(
        'Hades — R$ 1.234,50',
      );
      expect(component.itemLabel({ name: 'Celeste', quantity_sold: 7 })).toBe('Celeste — 7 un.');
      expect(component.itemLabel('solto')).toBe('solto');
    });
  });

  describe('tela', () => {
    it('desliga o botão de enviar enquanto a pergunta está vazia', () => {
      const botao: HTMLButtonElement = fixture.nativeElement.querySelector('.btn-primary');
      expect(botao.disabled).toBeTrue();
    });

    it('troca de aba ao clicar', () => {
      component.response = resposta({ data: [{ nome: 'Hades' }] });
      fixture.detectChanges();

      const abas: HTMLButtonElement[] = Array.from(fixture.nativeElement.querySelectorAll('.tab'));
      abas[2].click();
      fixture.detectChanges();

      expect(component.activeTab).toBe('sql');
      expect(abas[2].classList).toContain('active');
    });
  });
});
