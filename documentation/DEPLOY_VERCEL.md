# Publicação no GitHub e Vercel

Vercel reconhece Django e Python automaticamente; o `manage.py` e `config/wsgi.py` são a entrada WSGI. Frontend e API ficam em dois projetos Vercel ligados ao mesmo repositório, com diretórios raiz diferentes.

**Plano:** a conta verificada está no Hobby, limitado a uso pessoal/não comercial. Um produto comercial exige Pro ou Enterprise. O Pro atualmente custa US$ 20/mês e inclui US$ 20 de crédito de uso; excedentes podem gerar cobrança. O spend management padrão pode permitir até US$ 200 por ciclo, então defina um teto menor antes de operar. O trial Pro de 14 dias volta para Hobby sem método de pagamento e não deve hospedar produção comercial depois desse prazo.

## Projeto API

1. Importe o repositório GitHub no Vercel e defina **Root Directory** como `backend`.
2. Selecione Python/Django (detecção automática).
3. Para produção, atribua um domínio HTTPS para a API no mesmo domínio registrável do frontend (por exemplo, `api.suaempresa.com.br` e `app.suaempresa.com.br`). Não lance autenticação por sessão em dois domínios independentes `*.vercel.app` sem validar cookies em todos os navegadores-alvo.
4. Conecte PostgreSQL gerenciado pela integração Neon; use a conexão pooled `DATABASE_URL`.
5. Configure Production e Preview com valores separados. `DATABASE_URL` de Preview deve apontar para branch/banco de homologação Neon; nunca compartilhe o banco de produção com previews. Use segredos e origens próprias para cada ambiente.
   - `DJANGO_SECRET_KEY`: segredo aleatório forte, diferente em cada ambiente.
   - `DJANGO_DEBUG=0`.
   - `DJANGO_ALLOWED_HOSTS=.vercel.app` (restrinja ao hostname próprio depois de configurar domínio).
   - `DATABASE_URL`: conexão PostgreSQL com SSL, fornecida pela Neon.
   - `CORS_ALLOWED_ORIGINS`: origem HTTPS exata do frontend no ambiente correspondente.
   - `CSRF_TRUSTED_ORIGINS`: a mesma origem HTTPS exata do frontend no ambiente correspondente.
   - `SECURE_SSL_REDIRECT=1` e `SECURE_HSTS_SECONDS=31536000` (padrões de produção); só habilite `SECURE_HSTS_INCLUDE_SUBDOMAINS=1` depois de confirmar HTTPS em todos os subdomínios.
   - `FRONTEND_URL`: domínio HTTPS exato do frontend, usado em links de confirmação e recuperação.
   - `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`, `EMAIL_USE_TLS=1` e `DEFAULT_FROM_EMAIL` para SMTP. O check de deploy bloqueia configuração de produção sem credenciais SMTP.
6. Antes de migrações de produção, faça backup verificável e aplique as migrações aprovadas usando somente a `DATABASE_URL` de produção: `python manage.py migrate` dentro de `backend/`. Não execute migrações destrutivas no build.
7. Confira `https://api.suaempresa.com.br/api/health/` antes de ligar o frontend.

## Projeto frontend

1. Importe o mesmo repositório como outro projeto Vercel e defina **Root Directory** como `frontend`.
2. Build `npm run build`, output `dist` (já descrito em `frontend/vercel.json`).
3. Configure `VITE_API_URL=https://api.suaempresa.com.br/api` para Production e Preview.
4. Faça deploy e confirme cadastro, login e criação da empresa no domínio HTTPS.
5. Atualize `CORS_ALLOWED_ORIGINS` e `CSRF_TRUSTED_ORIGINS` da API com a origem pública exata do app.
6. Troque `api.suaempresa.com.br` no CSP de `frontend/vercel.json` pelo domínio API escolhido antes do deploy de produção.

Antes de lançar, rode `python manage.py check --deploy` com as variáveis de produção e revise todos os avisos. HSTS preload e include-subdomains precisam de revisão com o domínio final para evitar bloquear subdomínios que não estejam servindo HTTPS.

O cadastro exige confirmação de e-mail; recuperação de senha usa token de uso único. Os e-mails devem ser testados no domínio e no provedor definitivos antes de abrir cadastro público.

## GitHub

Crie um repositório **privado** chamado `gestao-sx`, envie a branch `main` e importe-o nos dois projetos Vercel. Nunca envie `.env`, credenciais ou dados reais. Habilite proteção de branch e exija build/testes antes de promover mudanças.

## Limites conhecidos

Vercel executa funções sem estado persistente: SQLite e arquivos locais não servem como banco. PostgreSQL é obrigatório. O backend usa conexões curtas para ambiente serverless. Redis/Celery ainda não está ativado na hospedagem; tarefas longas exigirão uma fila ou serviço separado.
