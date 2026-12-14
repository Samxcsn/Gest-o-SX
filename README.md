# Gestão SX

**Sua empresa sob controle.** Plataforma modular da Zentrix Tech.

Implementa o primeiro fluxo comercial vertical: empresas, clientes, catálogo, estoque, vendas e contas a receber, sobre Django/DRF, PostgreSQL e React. Consulte [`documentation/ROADMAP.md`](documentation/ROADMAP.md) e o estado de lançamento em [`documentation/PROGRESS.md`](documentation/PROGRESS.md).

## Requisitos
- Python 3.12+
- Node.js 20+
- Docker/Compose (para ambiente empacotado)

## Desenvolvimento
Copie `.env.example` para `.env` e ajuste segredos. Com Docker, execute `docker compose up --build`. API em `http://localhost:8001/api/` e interface em `http://localhost:5173/`.

Sem Docker: instale `backend/requirements-dev.txt`, aplique migrações e rode Django em `backend/`; rode `npm install` e `npm run dev` em `frontend/`.

## Funcionalidades implementadas
Cadastro com confirmação por e-mail, login por sessão/CSRF, recuperação de senha, empresas multi-tenant, clientes e catálogo, movimentações auditadas de estoque, vendas com preço do servidor e contas a receber com pagamentos parciais. O frontend oferece tema claro/escuro e operações básicas dos módulos.

**Ainda não é produção nem está pronto para venda.** O ambiente validado usa SQLite; PostgreSQL, email SMTP real, implantação, restauração de backups, revisão de segurança e cobrança de planos ainda precisam ser concluídos. Veja as pendências atuais em `documentation/PROGRESS.md`.

O checklist de liberação está em [`documentation/RELEASE_READINESS.md`](documentation/RELEASE_READINESS.md).
