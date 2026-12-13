# Arquitetura inicial

Monólito modular: Django REST, PostgreSQL como fonte de verdade, Redis para filas/cache, React consumindo a API. Compose oferece ambiente local; produção exige HTTPS, observabilidade, backup e restauração validados.

## Apps
- `core`: saúde e endpoints comuns.
- `tenants`: empresa e associação; escopo obrigatório em todas as consultas.
- `users`: usuário customizado.
- `audit`: eventos append-only pela aplicação.
- `authentication`: autenticação e políticas (a completar).

## Isolamento
`X-Tenant-ID` seleciona uma empresa, mas o backend valida uma membership ativa em cada requisição e injeta `request.tenant`. Listagens e recuperação de objetos devem escopar o queryset à empresa autorizada. UUID não substitui autorização.

## Decisões
1. Monólito modular para reduzir custo e complexidade inicial.
2. Banco compartilhado com tenant explícito; cada módulo deve testar isolamento rigorosamente.
3. UUID para IDs expostos em API.
4. Sessão/CSRF no início; estratégia final de autenticação precisa revisão antes da produção.
