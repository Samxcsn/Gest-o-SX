# Critérios de aceite — Fase 1

- Stack inicia com Compose e serviços têm health checks.
- Usuário autenticado só lista empresas com membership ativa.
- Tenant alheio/inexistente é negado sem revelar dados.
- Rotas privadas negam acesso anônimo.
- Mutações administrativas registram ator, tenant, alvo e instante sem segredos.
- Modelos usam UUID; interface tem estados de carregamento/erro e é responsiva.
- DEBUG é desligado por padrão; credenciais produtivas não vêm no código.
- Migrações, checks e testes passam em ambiente suportado.
