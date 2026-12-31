import { TestBed } from '@angular/core/testing';
import { provideHttpClient } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { ApiService, QueryResponse } from './api.service';

describe('ApiService', () => {
  let service: ApiService;
  let http: HttpTestingController;

  beforeEach(() => {
    TestBed.configureTestingModule({
      providers: [provideHttpClient(), provideHttpClientTesting()],
    });
    service = TestBed.inject(ApiService);
    http = TestBed.inject(HttpTestingController);
  });

  afterEach(() => http.verify());

  it('envia a pergunta por POST para /api/v1/query/', () => {
    const resposta: QueryResponse = {
      natural_language_query: 'top jogos',
      sql_query: 'SELECT 1',
      results: { data: [] },
      results_json: '[]',
    };
    let recebido: QueryResponse | undefined;

    service.runQuery({ natural_language_query: 'top jogos' }).subscribe((r) => (recebido = r));

    const req = http.expectOne('/api/v1/query/');
    expect(req.request.method).toBe('POST');
    expect(req.request.body).toEqual({ natural_language_query: 'top jogos' });
    req.flush(resposta);

    expect(recebido).toEqual(resposta);
  });
});
