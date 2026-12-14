# Progresso

## Fase atual
Fase 1 — Fundação.

## Feito
- Workspace inspecionado: vazio, sem Git.
- Documentação de arquitetura, roadmap, modelo, segurança e aceite.
- Compose, cadastro/login por sessão com CSRF, cadastro de empresa, memberships/roles iniciais e auditoria.
- Cinco testes de API passaram; migrações SQLite aplicadas; `manage.py check`, `makemigrations --check` e Ruff passaram.
- Build de produção do frontend passou; instalação npm reportou zero vulnerabilidades.
- Tema claro/escuro alternável com preferência persistida no navegador.
- Configuração de deployment Vercel e CI GitHub Actions adicionadas.

## Ambiente
Node 26/npm 11 e Python 3.12 via `uv` disponíveis. API e Vite podem rodar localmente; SQLite fica para desenvolvimento. Docker não está instalado. PostgreSQL/Compose ainda não foram validados.

## Pendências
- Validar integração visual via execução do stack completo.
- Completar convites, verificação/recuperação, 2FA, permissões granulares.
- Criar módulos comerciais (clientes, produtos, estoque, vendas e financeiro); ainda não implementados.
- Validar migrações e suíte contra PostgreSQL/Compose quando Docker estiver disponível.
- Conectar o repositório GitHub, criar projetos Vercel e configurar PostgreSQL gerenciado e variáveis de ambiente.
- Revisar segurança e implantação antes de qualquer alegação de prontidão comercial.
