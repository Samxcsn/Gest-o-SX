import { useEffect, useState } from 'react'
import { ArrowRight, Building2, ChartNoAxesCombined, CircleHelp, Command, CreditCard, LayoutDashboard, LockKeyhole, Moon, Package, Search, ShieldCheck, Sun, Users } from 'lucide-react'
import BusinessWorkspace from './BusinessWorkspace'

type Tenant = { id: string; legal_name: string; trade_name: string; segment: string }
const API = import.meta.env.VITE_API_URL || (import.meta.env.DEV ? 'http://localhost:8001/api' : '/api')

export default function App() {
  const [tenants, setTenants] = useState<Tenant[]>([])
  const [selectedTenantId, setSelectedTenantId] = useState('')
  const [notice, setNotice] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [company, setCompany] = useState('')
  const [busy, setBusy] = useState(false)
  const [authenticated, setAuthenticated] = useState(false)
  const [registering, setRegistering] = useState(false)
  const [recovering, setRecovering] = useState(false)
  const [resetLink, setResetLink] = useState(() => { const query = new URLSearchParams(location.search); return { uid: query.get('reset_uid') || '', token: query.get('reset_token') || '' } })
  const [theme, setTheme] = useState<'light' | 'dark'>(() => localStorage.getItem('sx-theme') === 'dark' ? 'dark' : 'light')
  const today = new Intl.DateTimeFormat('pt-BR', { weekday: 'long', day: '2-digit', month: 'long', timeZone: 'America/Sao_Paulo' }).format(new Date()).toLocaleUpperCase('pt-BR')

  useEffect(() => { localStorage.setItem('sx-theme', theme) }, [theme])

  useEffect(() => {
    const query = new URLSearchParams(location.search)
    const uid = query.get('verify_uid'); const token = query.get('verify_token')
    if (uid && token) {
      fetch(`${API}/auth/verify-email/?${new URLSearchParams({ uid, token })}`).then(response => {
        setNotice(response.ok ? 'E-mail confirmado. Agora você pode entrar.' : 'O link de confirmação é inválido ou expirou.')
        history.replaceState({}, '', `${location.pathname}${location.hash}`)
      }).catch(() => setNotice('Não foi possível confirmar o e-mail. Tente novamente.'))
    } else if (query.get('verified')) {
      setNotice('E-mail confirmado. Agora você pode entrar.')
      history.replaceState({}, '', `${location.pathname}${location.hash}`)
    }
  }, [])

  async function loadTenants() {
    setBusy(true); setNotice('')
    try {
      const response = await fetch(`${API}/tenants/`, { credentials: 'include' })
      if (response.status === 403 || response.status === 401) { setAuthenticated(false); setTenants([]); setNotice('Entre na sua conta para acessar suas empresas.'); return }
      if (!response.ok) throw new Error('Não foi possível carregar as empresas.')
      const payload = await response.json(); const data: Tenant[] = payload.results ?? payload; setTenants(data); setSelectedTenantId(current => data.some(item => item.id === current) ? current : data[0]?.id || ''); setAuthenticated(true)
    } catch { setNotice('API indisponível. Inicie o backend para continuar.') }
    finally { setBusy(false) }
  }
  useEffect(() => { void loadTenants() }, [])

  async function signIn(event: React.FormEvent) {
    event.preventDefault(); setBusy(true); setNotice('')
    try {
      const csrfResponse = await fetch(`${API}/csrf/`, { credentials: 'include' })
      const { csrfToken } = await csrfResponse.json()
      const response = await fetch(`${API}/auth/${registering ? 'register' : 'login'}/`, { method: 'POST', credentials: 'include', headers: { 'Content-Type': 'application/json', 'X-CSRFToken': csrfToken }, body: JSON.stringify({ email, password }) })
      const payload = await response.json()
      if (!response.ok) throw new Error(payload.detail || 'Confira seu e-mail e senha e tente novamente.')
      if (registering) { setRegistering(false); setPassword(''); setNotice(payload.detail); return }
      setAuthenticated(true); setNotice('Sessão iniciada.'); await loadTenants()
    } catch (error) { setNotice(error instanceof Error ? error.message : 'Falha ao entrar.') }
    finally { setBusy(false) }
  }

  async function requestPasswordReset(event: React.FormEvent) {
    event.preventDefault(); setBusy(true)
    try {
      const csrfResponse = await fetch(`${API}/csrf/`, { credentials: 'include' }); const { csrfToken } = await csrfResponse.json()
      const response = await fetch(`${API}/auth/password-reset/`, { method: 'POST', credentials: 'include', headers: { 'Content-Type': 'application/json', 'X-CSRFToken': csrfToken }, body: JSON.stringify({ email }) })
      const payload = await response.json(); if (!response.ok) throw new Error(payload.detail || 'Não foi possível processar o pedido.')
      setRecovering(false); setNotice(payload.detail)
    } catch (error) { setNotice(error instanceof Error ? error.message : 'Falha ao solicitar recuperação.') }
    finally { setBusy(false) }
  }

  async function completePasswordReset(event: React.FormEvent) {
    event.preventDefault(); setBusy(true)
    try {
      const csrfResponse = await fetch(`${API}/csrf/`, { credentials: 'include' }); const { csrfToken } = await csrfResponse.json()
      const response = await fetch(`${API}/auth/password-reset/confirm/`, { method: 'POST', credentials: 'include', headers: { 'Content-Type': 'application/json', 'X-CSRFToken': csrfToken }, body: JSON.stringify({ ...resetLink, password }) })
      const payload = await response.json(); if (!response.ok) throw new Error(Array.isArray(payload.detail) ? payload.detail.join(' ') : payload.detail || 'Link inválido ou expirado.')
      setResetLink({ uid: '', token: '' }); setPassword(''); setNotice(payload.detail); history.replaceState({}, '', `${location.pathname}${location.hash}`)
    } catch (error) { setNotice(error instanceof Error ? error.message : 'Falha ao redefinir senha.') }
    finally { setBusy(false) }
  }

  async function resendVerification() {
    setBusy(true)
    try {
      const csrfResponse = await fetch(`${API}/csrf/`, { credentials: 'include' }); const { csrfToken } = await csrfResponse.json()
      const response = await fetch(`${API}/auth/verify-email/resend/`, { method: 'POST', credentials: 'include', headers: { 'Content-Type': 'application/json', 'X-CSRFToken': csrfToken }, body: JSON.stringify({ email }) })
      const payload = await response.json(); setNotice(payload.detail)
    } catch { setNotice('Não foi possível solicitar o reenvio agora.') }
    finally { setBusy(false) }
  }

  async function createCompany(event: React.FormEvent) {
    event.preventDefault(); setBusy(true); setNotice('')
    try {
      const csrfResponse = await fetch(`${API}/csrf/`, { credentials: 'include' })
      const { csrfToken } = await csrfResponse.json()
      const response = await fetch(`${API}/tenants/`, { method: 'POST', credentials: 'include', headers: { 'Content-Type': 'application/json', 'X-CSRFToken': csrfToken }, body: JSON.stringify({ legal_name: company, segment: 'outro' }) })
      if (!response.ok) throw new Error('Não foi possível cadastrar. Entre na conta e confira os dados.')
      setCompany(''); setNotice('Empresa cadastrada.'); await loadTenants()
    } catch (error) { setNotice(error instanceof Error ? error.message : 'Falha ao cadastrar empresa.') }
    finally { setBusy(false) }
  }

  async function signOut() {
    try {
      const csrfResponse = await fetch(`${API}/csrf/`, { credentials: 'include' })
      const { csrfToken } = await csrfResponse.json()
      await fetch(`${API}/auth/logout/`, { method: 'POST', credentials: 'include', headers: { 'X-CSRFToken': csrfToken } })
    } finally { setAuthenticated(false); setTenants([]); setSelectedTenantId(''); setNotice('Sessão encerrada.') }
  }

  return <div className={`shell ${theme === 'dark' ? 'dark-theme' : ''}`}>
    <aside className="sidebar">
      <a className="brand" href="#inicio"><span className="brand-mark">SX</span><span><b>gestão sx</b><small>by Zentrix Tech</small></span></a>
      <label className="workspace"><span className="workspace-icon"><Building2 size={17}/></span><span><b>Espaço de trabalho</b><select aria-label="Empresa ativa" value={selectedTenantId} onChange={event => setSelectedTenantId(event.target.value)}><option value="">Nenhuma empresa</option>{tenants.map(item => <option key={item.id} value={item.id}>{item.trade_name || item.legal_name}</option>)}</select></span><span className="chevron">⌄</span></label>
      <div className="nav-label">ESPAÇO DE TRABALHO</div>
      <nav><a className="active" href="#inicio"><LayoutDashboard/>Visão geral</a><a href="#comercial"><ChartNoAxesCombined/>Comercial</a><a href="#financeiro"><CreditCard/>Financeiro</a><a href="#estoque"><Package/>Estoque</a><a href="#clientes"><Users/>Clientes</a></nav>
      <div className="nav-label lower">GESTÃO</div><nav><a href="#seguranca"><ShieldCheck/>Acessos e segurança</a><a href="#ajuda"><CircleHelp/>Central de ajuda</a></nav>
      <div className="sidebar-bottom"><div className="help-card"><span className="help-icon"><CircleHelp size={16}/></span><b>Precisa de ajuda?</b><p>Acesse nossa central e encontre respostas.</p><a href="#ajuda">Abrir central <ArrowRight size={14}/></a></div><div className="user-chip"><div className="avatar">SX</div><span><b>{email || 'Sua conta'}</b><small>{authenticated ? 'Conectado' : 'Acesso à plataforma'}</small></span>{authenticated && <button className="signout" onClick={() => void signOut()}>Sair</button>}</div></div>
    </aside>
    <main className="main" id="inicio">
      <header className="topbar"><div className="crumb">Gestão <span>/</span> <b>Visão geral</b></div><div className="top-actions"><button className="search" aria-label="Pesquisar"><Search size={16}/>Buscar em tudo <kbd><Command size={11}/> K</kbd></button><button className="icon-button" aria-label="Segurança"><LockKeyhole size={17}/></button><button className="icon-button theme-toggle" aria-label={theme === 'dark' ? 'Ativar modo claro' : 'Ativar modo escuro'} title={theme === 'dark' ? 'Modo claro' : 'Modo escuro'} onClick={() => setTheme(theme === 'dark' ? 'light' : 'dark')}>{theme === 'dark' ? <Sun size={17}/> : <Moon size={17}/>}</button><div className="avatar mini">SX</div></div></header>
        <div className="content"><div className="welcome"><div><div className="eyebrow">{today}</div><h1>Sua empresa sob controle<span>.</span></h1><p>Uma visão clara do que está acontecendo no seu negócio.</p></div><button className="primary" onClick={() => document.getElementById('company-name')?.focus()}><Building2 size={16}/> Adicionar empresa <span>＋</span></button></div>
        <section className="notice"><div className="notice-symbol"><ChartNoAxesCombined size={19}/></div><div><b>Comece configurando seu espaço de trabalho</b><p>Cadastre sua empresa para preparar o ambiente de gestão.</p></div><ArrowRight size={17}/></section>
        <div className="section-heading"><div><h2>Seu espaço de trabalho</h2><p>Empresas vinculadas à sua conta.</p></div><span className="badge">{tenants.length} {tenants.length === 1 ? 'empresa' : 'empresas'}</span></div>
        <section className="company-grid">{tenants.map(item => <article className="company-card" key={item.id}><div className="company-symbol"><Building2 size={19}/></div><div className="company-info"><b>{item.trade_name || item.legal_name}</b><span>{item.segment || 'Empresa'}</span></div><ArrowRight size={16}/></article>)}
          <form className="add-card" onSubmit={createCompany}><div className="add-symbol">＋</div><div><b>Adicionar empresa</b><p>Configure um novo espaço para o seu negócio.</p><label htmlFor="company-name" className="sr-only">Razão social</label><input id="company-name" value={company} onChange={e => setCompany(e.target.value)} placeholder="Razão social" required minLength={2}/><button className="text-button" disabled={busy}>Criar empresa <ArrowRight size={14}/></button></div></form>
        </section>
        {authenticated && selectedTenantId && <BusinessWorkspace tenantId={selectedTenantId}/>}
        {!authenticated && <section className="auth-panel"><div><div className="auth-mark"><LockKeyhole size={18}/></div><div><h2>{resetLink.uid ? 'Redefina sua senha' : recovering ? 'Recuperar acesso' : registering ? 'Crie sua conta' : 'Acesse sua conta'}</h2><p>{resetLink.uid ? 'Escolha uma senha nova e exclusiva.' : recovering ? 'Enviaremos instruções se a conta existir.' : registering ? 'Confirme seu e-mail para proteger sua conta.' : 'Entre para carregar ou criar empresas.'}</p></div></div><form onSubmit={resetLink.uid ? completePasswordReset : recovering ? requestPasswordReset : signIn}>{!resetLink.uid && <label>E-mail<input type="email" value={email} onChange={e=>setEmail(e.target.value)} placeholder="voce@empresa.com" required/></label>}{(!recovering || resetLink.uid) && <label>{resetLink.uid ? 'Nova senha' : 'Senha'}<input type="password" value={password} onChange={e=>setPassword(e.target.value)} placeholder="Mínimo de 12 caracteres" minLength={!resetLink.uid && !registering ? undefined : 12} required/></label>}<button className="primary" disabled={busy}>{busy ? 'Aguarde…' : resetLink.uid ? 'Redefinir senha' : recovering ? 'Enviar instruções' : registering ? 'Criar conta' : 'Entrar'} <ArrowRight size={15}/></button>{!recovering && !resetLink.uid && <button className="text-button" type="button" onClick={() => { setRegistering(!registering); setNotice('') }}>{registering ? 'Já tenho uma conta' : 'Criar nova conta'}</button>}{!registering && !resetLink.uid && <button className="text-button" type="button" onClick={() => { setRecovering(!recovering); setNotice('') }}>{recovering ? 'Voltar para entrar' : 'Esqueci minha senha'}</button>}{!registering && !recovering && !resetLink.uid && <button className="text-button" type="button" disabled={busy} onClick={() => void resendVerification()}>Reenviar confirmação de e-mail</button>}</form></section>}
        {notice && <div className="notice-text" role="status">{notice}</div>}
        <section className="quick-row"><div><div className="quick-icon blue"><ChartNoAxesCombined size={17}/></div><b>Indicadores em um só lugar</b><p>Acompanhe a saúde do seu negócio.</p></div><div><div className="quick-icon green"><ShieldCheck size={17}/></div><b>Seus dados protegidos</b><p>Acesso organizado por empresa e equipe.</p></div><div><div className="quick-icon purple"><Package size={17}/></div><b>Feito para crescer junto</b><p>Ative módulos conforme sua operação.</p></div></section>
        <footer><span>© 2026 Zentrix Tech</span><span>Gestão SX <i>•</i> Sua empresa sob controle.</span><a href="#ajuda">Central de ajuda</a></footer>
      </div>
    </main>
  </div>
}
