# Progresso

## Fase atual
Fase 2 — Primeiro fluxo comercial vertical (fundação concluída; deploy pendente).

## Feito
- Workspace inspecionado: vazio, sem Git.
- Documentação de arquitetura, roadmap, modelo, segurança e aceite.
- Compose, cadastro/login por sessão com CSRF, cadastro de empresa, memberships/roles iniciais e auditoria.
- Testes da fundação passaram; a suíte atual tem 17 testes e passa em SQLite. `manage.py check`, `makemigrations --check` e Ruff passam.
- Build de produção do frontend passou; instalação npm reportou zero vulnerabilidades.
- Tema claro/escuro alternável com preferência persistida no navegador.
- Configuração de deployment Vercel e CI GitHub Actions adicionadas.
- Repositório privado publicado em `Samxcsn/Gest-o-SX`, branch `main`.
- Endpoint de saúde da API confirmou a conexão com o SQLite de desenvolvimento em `localhost:8001`.
- Fluxo local de conta e empresa validado; confirmação e recuperação de e-mail têm testes com backend de e-mail local, mas SMTP real não está configurado.
- Clientes e produtos com escopo por empresa, validação e auditoria.
- Estoque com saldo e movimentos imutáveis, entradas/saídas auditadas e bloqueio de saída sem saldo.
- Vendas transacionais calculam preço no servidor, baixam estoque e criam recebível; cancelamento sem pagamento faz estorno de estoque.
- Contas a receber com pagamentos parciais/finais imutáveis e acesso financeiro por papel.
- Interface conectada às APIs para cadastrar clientes e produtos, consultar saldos, registrar entradas, emitir vendas e registrar recebimentos Pix.
- Histórico de vendas com total em BRL, data/hora de São Paulo e cancelamento de venda não paga com confirmação.
- Painel permite alternar entre empresas e encerrar sessão.
- Cadastro agora exige confirmação por e-mail; foram adicionados reenvio de confirmação e recuperação de senha com token temporário/uso único. SMTP é configurável por ambiente.
- Login bloqueia tentativas repetidas por conta; reenvio de confirmação e redefinição de senha têm intervalo mínimo por conta.
- Novas migrações adicionadas; suíte passou com dezessete testes, `manage.py check`, Ruff e verificação de migrações.
- Endurecimento HTTPS/HSTS definido para configuração de produção; subdomínios e preload permanecem escolha explícita de domínio.
- Auditorias de dependências Python e npm sem vulnerabilidades conhecidas.

## Ambiente
Node 26/npm 11 e Python 3.12 via `uv` disponíveis. API e Vite podem rodar localmente; SQLite fica para desenvolvimento. Docker não está instalado. PostgreSQL/Compose ainda não foram validados.

## Pendências
- Validar integração visual via execução do stack completo.
- Completar convites, 2FA e permissões granulares.
- Configurar limitação por IP/anti-bot no perímetro e proteção de cadastro contra criação automatizada de contas.
- Refinar interface comercial: edição/arquivamento e busca; validação ponta a ponta continua pendente no navegador.
- Completar estorno de pagamentos, contas a pagar, despesas, fornecedores, relatórios e demais fluxos do roadmap.
- Validar migrações e suíte contra PostgreSQL/Compose quando Docker estiver disponível.
- Executar revisão de segurança externa e resolver os avisos de `check --deploy` depois que domínio e topologia HTTPS forem definidos.
- Criar projetos Vercel e configurar PostgreSQL gerenciado e variáveis de ambiente. O deployment comercial aguarda resolução do plano Hobby.
- Configurar SMTP real e origem/domínio definitivos para confirmação e recuperação de conta.
- Implementar planos e cobrança da assinatura SaaS; hoje o app não cobra nem limita planos.
- Revisar segurança e implantação antes de qualquer alegação de prontidão comercial.
