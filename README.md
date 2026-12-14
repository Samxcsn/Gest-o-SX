# Gestão SX

**Sua empresa sob controle.** Plataforma modular da Zentrix Tech.

Esta base inicia a Fase 1: API Django multiempresa, associação de usuários, auditoria e shell React. Consulte [`documentation/ROADMAP.md`](documentation/ROADMAP.md).

## Requisitos
- Python 3.12+
- Node.js 20+
- Docker/Compose (para ambiente empacotado)

## Desenvolvimento
Copie `.env.example` para `.env` e ajuste segredos. Com Docker, execute `docker compose up --build`. API em `http://localhost:8001/api/` e interface em `http://localhost:5173/`.

Sem Docker: instale `backend/requirements-dev.txt`, aplique migrações e rode Django em `backend/`; rode `npm install` e `npm run dev` em `frontend/`.

## Funcionalidades operacionais nesta etapa
Cadastro/login de usuário, criação/listagem de empresas, membership multiempresa, papéis iniciais e auditoria. Cadastros comerciais, estoque, vendas e financeiro continuam no roadmap; a base ainda não é um ERP pronto para venda.

Esta fundação não é pronta para produção. Consulte `documentation/PROGRESS.md`.
