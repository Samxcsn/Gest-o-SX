import { useEffect, useMemo, useState } from 'react'

type Customer = { id: string; name: string; document: string; email: string; phone: string }
type Product = { id: string; name: string; sku: string; sale_price: string; tracks_stock: boolean }
type Balance = { id: string; product: string; product_name: string; sku: string; on_hand: string }
type Receivable = { id: string; sale: string; customer_name: string; amount: string; paid_amount: string; balance: string; status: string }
type Sale = { id: string; customer_name: string; total: string; status: string; created_at: string }
const api = import.meta.env.VITE_API_URL || (import.meta.env.DEV ? 'http://localhost:8001/api' : '/api')
const headers = (tenantId: string, csrf = '') => ({ 'Content-Type': 'application/json', 'X-Tenant-ID': tenantId, ...(csrf ? { 'X-CSRFToken': csrf } : {}) })
const brl = (value: string) => {
  const [whole, cents = '00'] = value.split('.')
  return `R$ ${whole.replace(/\B(?=(\d{3})+(?!\d))/g, '.')},${cents.padEnd(2, '0').slice(0, 2)}`
}

export default function BusinessWorkspace({ tenantId }: { tenantId: string }) {
  const [section, setSection] = useState(location.hash.slice(1) || 'clientes')
  const [customers, setCustomers] = useState<Customer[]>([])
  const [products, setProducts] = useState<Product[]>([])
  const [balances, setBalances] = useState<Balance[]>([])
  const [receivables, setReceivables] = useState<Receivable[]>([])
  const [sales, setSales] = useState<Sale[]>([])
  const [notice, setNotice] = useState('')
  const [busy, setBusy] = useState(false)
  const [customerName, setCustomerName] = useState('')
  const [productName, setProductName] = useState('')
  const [price, setPrice] = useState('')
  const [selectedCustomer, setSelectedCustomer] = useState('')
  const [selectedProduct, setSelectedProduct] = useState('')
  const [quantity, setQuantity] = useState('1')
  const current = useMemo(() => ({
    clientes: 'Clientes', comercial: 'Vendas', estoque: 'Estoque', financeiro: 'Financeiro',
  }[section] || 'Clientes'), [section])

  async function load() {
    const req = async (path: string) => {
      const response = await fetch(`${api}/${path}`, { credentials: 'include', headers: headers(tenantId) })
      if (!response.ok) throw new Error('Não foi possível carregar os dados desta empresa.')
      const data = await response.json()
      return data.results ?? data
    }
    try {
      const [c, p, b, r, s] = await Promise.all([req('customers/'), req('products/'), req('inventory/balances/'), req('finance/receivables/'), req('sales/')])
      setCustomers(c); setProducts(p); setBalances(b); setReceivables(r); setSales(s)
      setSelectedCustomer(c[0]?.id || '')
      setSelectedProduct(p[0]?.id || '')
    } catch (error) { setNotice(error instanceof Error ? error.message : 'Falha ao carregar.') }
  }
  useEffect(() => { void load() }, [tenantId])
  useEffect(() => {
    const update = () => setSection(location.hash.slice(1) || 'clientes')
    window.addEventListener('hashchange', update)
    return () => window.removeEventListener('hashchange', update)
  }, [])

  async function write(path: string, body: unknown) {
    setBusy(true); setNotice('')
    try {
      const csrfResponse = await fetch(`${api}/csrf/`, { credentials: 'include' })
      const { csrfToken } = await csrfResponse.json()
      const response = await fetch(`${api}/${path}`, { method: 'POST', credentials: 'include', headers: headers(tenantId, csrfToken), body: JSON.stringify(body) })
      const payload = await response.json().catch(() => ({}))
      if (!response.ok) throw new Error(payload.detail || 'Não foi possível salvar. Confira os dados e permissões.')
      setNotice('Salvo com sucesso.'); await load(); return payload
    } catch (error) { setNotice(error instanceof Error ? error.message : 'Falha ao salvar.') }
    finally { setBusy(false) }
  }

  const card = (title: string, subtitle: string, children: React.ReactNode) => <section className="business-panel"><div className="section-heading"><div><h2>{title}</h2><p>{subtitle}</p></div></div>{children}</section>
  return <section className="business-workspace">
    <div className="section-heading"><div><h2>{current}</h2><p>Dados da empresa selecionada, protegidos por acesso individual.</p></div></div>
    {section === 'clientes' && <>
      {card('Cadastrar cliente', 'Os dados ficam vinculados a esta empresa.', <form className="business-form" onSubmit={e => { e.preventDefault(); void write('customers/', { name: customerName }).then(r => { if (r) setCustomerName('') }) }}><input aria-label="Nome do cliente" value={customerName} onChange={e => setCustomerName(e.target.value)} placeholder="Nome do cliente" required/><button className="primary" disabled={busy}>Adicionar cliente</button></form>)}
      {card('Clientes cadastrados', `${customers.length} clientes`, <div className="business-list">{customers.map(c => <article key={c.id}><b>{c.name}</b><span>{c.email || c.phone || 'Sem contato cadastrado'}</span></article>)}{!customers.length && <p className="empty-state">Ainda não há clientes cadastrados.</p>}</div>)}
    </>}
    {section === 'estoque' && <>
      {card('Cadastrar produto', 'Preço e estoque são validados pelo backend.', <form className="business-form" onSubmit={e => { e.preventDefault(); void write('products/', { name: productName, sale_price: price, tracks_stock: true }).then(r => { if (r) { setProductName(''); setPrice('') } }) }}><input aria-label="Nome do produto" value={productName} onChange={e => setProductName(e.target.value)} placeholder="Nome do produto" required/><input aria-label="Preço de venda" value={price} onChange={e => setPrice(e.target.value)} type="number" min="0" step="0.01" placeholder="Preço R$" required/><button className="primary" disabled={busy}>Adicionar produto</button></form>)}
      {card('Saldo de estoque', `${balances.length} produtos com controle de estoque`, <div className="business-list">{balances.map(b => <article key={b.id}><b>{b.product_name}</b><span>{b.sku || 'Sem SKU'} · {b.on_hand} em estoque</span><button className="text-button" onClick={() => { const q = window.prompt('Quantidade para entrada no estoque'); if (q && Number(q) > 0) void write('inventory/movements/', { product: b.product, direction: 'in', quantity: q, reason: 'Entrada pelo painel' }) }}>Registrar entrada</button></article>)}{!balances.length && <p className="empty-state">Cadastre produtos para iniciar o controle de estoque.</p>}</div>)}
    </>}
    {section === 'comercial' && <>
      {card('Registrar venda', 'O sistema aplica o preço cadastrado e baixa o estoque automaticamente.', <form className="business-form" onSubmit={e => { e.preventDefault(); if (selectedCustomer && selectedProduct) void write('sales/', { customer: selectedCustomer, items: [{ product: selectedProduct, quantity }] }) }}><select aria-label="Cliente" value={selectedCustomer} onChange={e => setSelectedCustomer(e.target.value)} required><option value="">Selecione o cliente</option>{customers.map(c => <option key={c.id} value={c.id}>{c.name}</option>)}</select><select aria-label="Produto" value={selectedProduct} onChange={e => setSelectedProduct(e.target.value)} required><option value="">Selecione o produto</option>{products.map(p => <option key={p.id} value={p.id}>{p.name} · {brl(p.sale_price)}</option>)}</select><input aria-label="Quantidade" type="number" min="0.001" step="0.001" value={quantity} onChange={e => setQuantity(e.target.value)} required/><button className="primary" disabled={busy || !customers.length || !products.length}>Confirmar venda</button></form>)}
      {!customers.length || !products.length ? <p className="empty-state">Cadastre ao menos um cliente e um produto antes de vender.</p> : null}
      {card('Histórico de vendas', `${sales.length} vendas`, <div className="business-list">{sales.map(s => <article key={s.id}><b>{s.customer_name} · {brl(s.total)}</b><span>{s.status === 'confirmed' ? 'Confirmada' : 'Cancelada'} · {new Intl.DateTimeFormat('pt-BR', { dateStyle: 'short', timeStyle: 'short', timeZone: 'America/Sao_Paulo' }).format(new Date(s.created_at))}</span>{s.status === 'confirmed' && !Number(receivables.find(r => r.sale === s.id)?.paid_amount || 0) && <button className="text-button" disabled={busy} onClick={() => { if (window.confirm('Cancelar esta venda e estornar o estoque?')) void write(`sales/${s.id}/cancel/`, {}) }}>Cancelar venda</button>}</article>)}{!sales.length && <p className="empty-state">As vendas registradas aparecerão aqui.</p>}</div>)}
    </>}
    {section === 'financeiro' && card('Contas a receber', 'Recebíveis criados pelas vendas registradas.', <div className="business-list">{receivables.map(r => <article key={r.id}><b>{r.customer_name} · {brl(r.amount)}</b><span>{r.status} · saldo {brl(r.balance)}</span>{Number(r.balance) > 0 && <button className="text-button" onClick={() => { const amount = window.prompt(`Valor recebido (saldo ${brl(r.balance)})`); if (amount && Number(amount) > 0) void write(`finance/receivables/${r.id}/payments/`, { amount, method: 'pix' }) }}>Registrar recebimento via Pix</button>}</article>)}{!receivables.length && <p className="empty-state">As vendas aparecerão aqui como contas a receber.</p>}</div>)}
    {notice && <p className="notice-text" role="status">{notice}</p>}
  </section>
}
