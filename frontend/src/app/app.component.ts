import { Component } from '@angular/core';
import { RouterOutlet } from '@angular/router';

@Component({
  selector: 'app-root',
  standalone: true,
  imports: [RouterOutlet],
  template: `
    <div class="app">
      <header class="header">
        <div class="brand">
          <span class="logo" aria-hidden="true">🎮</span>
          <div class="brand-text">
            <h1>Insights</h1>
            <p class="tagline">Consultas em linguagem natural sobre seus dados. Esta demo usa a API da Steam: você pergunta em português (vendas, jogos, receita por plataforma) e a IA responde na hora. Você também pode conectar outra fonte de dados e usar do mesmo jeito.</p>
          </div>
        </div>
      </header>
      <main class="main">
        <router-outlet />
      </main>
      <footer class="footer">
        <span>Troque a fonte dos dados (Steam, loja, etc.) e continue perguntando em linguagem natural.</span>
      </footer>
    </div>
  `,
  styles: [`
    .app {
      min-height: 100vh;
      max-width: 1100px;
      margin: 0 auto;
      padding: 1.25rem 1.5rem;
      position: relative;
      z-index: 1;
    }
    .header {
      display: flex;
      align-items: center;
      justify-content: space-between;
      flex-wrap: wrap;
      gap: 1rem;
      margin-bottom: 2rem;
      padding: 1.25rem 1.5rem;
      background: var(--surface);
      backdrop-filter: blur(12px);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      box-shadow: var(--shadow);
    }
    .brand {
      display: flex;
      align-items: flex-start;
      gap: 1rem;
    }
    .logo {
      font-size: 2.5rem;
      line-height: 1;
    }
    .brand-text h1 {
      margin: 0 0 0.25rem 0;
      font-size: 1.6rem;
      font-weight: 700;
      letter-spacing: -0.02em;
    }
    .tagline {
      margin: 0;
      color: var(--text-muted);
      font-size: 0.9rem;
      line-height: 1.5;
      max-width: 56rem;
    }
    .main {
      min-height: 55vh;
    }
    .footer {
      margin-top: 2.5rem;
      padding: 1rem 1.5rem;
      text-align: center;
      font-size: 0.8rem;
      color: var(--text-muted);
      background: var(--surface);
      backdrop-filter: blur(8px);
      border: 1px solid var(--border);
      border-radius: var(--radius);
    }
  `],
})
export class AppComponent {}
