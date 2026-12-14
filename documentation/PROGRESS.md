# Progresso

## Fase atual
Fase 2 — Primeiro fluxo comercial vertical (fundação concluída; deploy pendente).

## Feito
- Workspace inspecionado: vazio, sem Git.
- Documentação de arquitetura, roadmap, modelo, segurança e aceite.
- Compose, cadastro/login por sessão com CSRF, cadastro de empresa, memberships/roles iniciais e auditoria.
- Seis testes de API passaram; migrações SQLite aplicadas; `manage.py check`, `makemigrations --check` e Ruff passaram.
- Build de produção do frontend passou; instalação npm reportou zero vulnerabilidades.
- Tema claro/escuro alternável com preferência persistida no navegador.
- Configuração de deployment Vercel e CI GitHub Actions adicionadas.
- Repositório privado publicado em `Samxcsn/Gest-o-SX`, branch `main`.
- Endpoint de saúde da API confirmou a conexão com o SQLite de desenvolvimento em `localhost:8001`.
- Fluxo local pelo navegador validado: cadastro de conta, sessão e criação/listagem de empresa.
- Clientes e produtos com escopo por empresa, validação e auditoria.
- Estoque com saldo e movimentos imutáveis, entradas/saídas auditadas e bloqueio de saída sem saldo.
- Vendas transacionais calculam preço no servidor, baixam estoque e criam recebível; cancelamento sem pagamento faz estorno de estoque.
- Contas a receber com pagamentos parciais/finais imutáveis e acesso financeiro por papel.
- Novas migrações adicionadas; suíte passou com nove testes, `manage.py check`, Ruff e verificação de migrações.

## Ambiente
Node 26/npm 11 e Python 3.12 via `uv` disponíveis. API e Vite podem rodar localmente; SQLite fica para desenvolvimento. Docker não está instalado. PostgreSQL/Compose ainda não foram validados.

## Pendências
- Validar integração visual via execução do stack completo.
- Completar convites, verificação/recuperação, 2FA, permissões granulares.
- Conectar as telas do frontend às APIs comerciais; o dashboard ainda contém áreas demonstrativas/estáticas.
- Completar estorno de pagamentos, contas a pagar, despesas, fornecedores, relatórios e demais fluxos do roadmap.
- Validar migrações e suíte contra PostgreSQL/Compose quando Docker estiver disponível.
- Criar projetos Vercel e configurar PostgreSQL gerenciado e variáveis de ambiente. O deployment comercial aguarda resolução do plano Hobby.
- Revisar segurança e implantação antes de qualquer alegação de prontidão comercial.
