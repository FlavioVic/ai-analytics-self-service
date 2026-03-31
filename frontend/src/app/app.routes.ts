import { Routes } from '@angular/router';

export const routes: Routes = [
  { path: '', loadComponent: () => import('./features/query/query.component').then(m => m.QueryComponent) },
  { path: '**', redirectTo: '' },
];
