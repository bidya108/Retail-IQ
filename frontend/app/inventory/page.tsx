'use client'

import { useState, useEffect } from 'react'
import Link from 'next/link'

interface InventoryItem {
  id: number
  product_name: string
  category: string
  sku: string
  quantity: number
  unit_price: number
  reorder_level: number
  supplier: string
  last_updated: string
  stock_status: string
}

interface Summary {
  total_products: number
  total_units: number
  total_value: number
  out_of_stock: number
  low_stock: number
  in_stock: number
}

export default function InventoryPage() {
  const [items, setItems] = useState<InventoryItem[]>([])
  const [summary, setSummary] = useState<Summary | null>(null)
  const [loading, setLoading] = useState(true)
  const [search, setSearch] = useState('')
  const [categoryFilter, setCategoryFilter] = useState('All')
  const [statusFilter, setStatusFilter] = useState('All')
  const [showAddForm, setShowAddForm] = useState(false)
  const [editItem, setEditItem] = useState<InventoryItem | null>(null)
  const [newQty, setNewQty] = useState('')
  const [toast, setToast] = useState('')
  const [form, setForm] = useState({
    product_name: '', category: '', sku: '',
    quantity: '', unit_price: '', reorder_level: '10', supplier: ''
  })

  const showToast = (msg: string) => {
    setToast(msg)
    setTimeout(() => setToast(''), 3000)
  }

  const fetchAll = async () => {
    setLoading(true)
    try {
      const [inv, sum] = await Promise.all([
        fetch('/api/inventory').then(r => r.json()),
        fetch('/api/inventory/stats/summary').then(r => r.json())
      ])
      setItems(inv)
      setSummary(sum)
    } catch {
      showToast('Error connecting to API')
    }
    setLoading(false)
  }

  useEffect(() => { fetchAll() }, [])

  const addProduct = async () => {
    try {
      const res = await fetch('/api/inventory', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          ...form,
          quantity: parseInt(form.quantity),
          unit_price: parseFloat(form.unit_price),
          reorder_level: parseInt(form.reorder_level)
        })
      })
      const data = await res.json()
      showToast(data.message)
      setShowAddForm(false)
      setForm({ product_name: '', category: '', sku: '', quantity: '', unit_price: '', reorder_level: '10', supplier: '' })
      fetchAll()
    } catch {
      showToast('Error adding product')
    }
  }

  const updateStock = async (sku: string) => {
    try {
      const res = await fetch('/api/inventory/' + sku, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ quantity: parseInt(newQty) })
      })
      const data = await res.json()
      showToast(data.message)
      setEditItem(null)
      setNewQty('')
      fetchAll()
    } catch {
      showToast('Error updating stock')
    }
  }

  const deleteProduct = async (sku: string, name: string) => {
    if (!confirm('Delete ' + name + '?')) return
    try {
      await fetch('/api/inventory/' + sku, { method: 'DELETE' })
      showToast(name + ' deleted')
      fetchAll()
    } catch {
      showToast('Error deleting product')
    }
  }

  const categories = ['All', ...Array.from(new Set(items.map(i => i.category)))]

  const filtered = items.filter(item => {
    const matchSearch = item.product_name.toLowerCase().includes(search.toLowerCase()) ||
      item.sku.toLowerCase().includes(search.toLowerCase()) ||
      item.supplier.toLowerCase().includes(search.toLowerCase())
    const matchCat = categoryFilter === 'All' || item.category === categoryFilter
    const matchStatus = statusFilter === 'All' || item.stock_status === statusFilter
    return matchSearch && matchCat && matchStatus
  })

  const statusColor = (status: string) => {
    if (status === 'in_stock') return 'bg-green-900 text-green-300'
    if (status === 'low_stock') return 'bg-yellow-900 text-yellow-300'
    return 'bg-red-900 text-red-300'
  }

  const statusLabel = (status: string) => {
    if (status === 'in_stock') return 'In Stock'
    if (status === 'low_stock') return 'Low Stock'
    return 'Out of Stock'
  }

  return (
    <div className="min-h-screen bg-gray-950 text-white">

      {toast && (
        <div className="fixed top-4 right-4 bg-green-600 text-white px-4 py-3 rounded-lg z-50">
          {toast}
        </div>
      )}

      <header className="border-b border-gray-800 px-6 py-4 flex items-center justify-between bg-gray-950 sticky top-0 z-10">
        <div className="flex items-center gap-4">
          <Link href="/" className="flex items-center gap-2">
            <div className="w-8 h-8 bg-blue-600 rounded-lg flex items-center justify-center font-bold text-sm">R</div>
            <span className="font-semibold">RetailIQ</span>
          </Link>
          <span className="text-gray-600">/</span>
          <span className="text-gray-400 text-sm">Inventory Management</span>
        </div>
        <div className="flex items-center gap-3">
          <Link href="/" className="text-sm text-gray-400 hover:text-white transition px-3 py-2 rounded-lg hover:bg-gray-800">
            AI Analytics
          </Link>
          <button onClick={() => setShowAddForm(true)} className="text-sm bg-blue-600 hover:bg-blue-500 px-4 py-2 rounded-lg transition font-medium">
            + Add Product
          </button>
        </div>
      </header>

      <div className="px-6 py-6 max-w-7xl mx-auto">

        {summary && (
          <div className="grid grid-cols-2 md:grid-cols-6 gap-4 mb-8">
            {[
              { label: 'Total Products', value: summary.total_products, color: 'text-blue-400' },
              { label: 'Total Units', value: summary.total_units.toLocaleString(), color: 'text-purple-400' },
              { label: 'Total Value', value: '$' + summary.total_value.toLocaleString(), color: 'text-green-400' },
              { label: 'In Stock', value: summary.in_stock, color: 'text-green-400' },
              { label: 'Low Stock', value: summary.low_stock, color: 'text-yellow-400' },
              { label: 'Out of Stock', value: summary.out_of_stock, color: 'text-red-400' },
            ].map((card, i) => (
              <div key={i} className="bg-gray-900 rounded-xl p-4 border border-gray-800">
                <div className={'text-2xl font-bold ' + card.color}>{card.value}</div>
                <div className="text-xs text-gray-500 mt-1">{card.label}</div>
              </div>
            ))}
          </div>
        )}

        <div className="flex flex-wrap gap-3 mb-6">
          <input type="text" placeholder="Search products, SKU, supplier..." value={search}
            onChange={e => setSearch(e.target.value)}
            className="bg-gray-800 border border-gray-700 rounded-lg px-4 py-2 text-sm text-white placeholder-gray-500 focus:outline-none focus:border-blue-500 w-72" />
          <select value={categoryFilter} onChange={e => setCategoryFilter(e.target.value)}
            className="bg-gray-800 border border-gray-700 rounded-lg px-4 py-2 text-sm text-white focus:outline-none">
            {categories.map(c => <option key={c}>{c}</option>)}
          </select>
          <select value={statusFilter} onChange={e => setStatusFilter(e.target.value)}
            className="bg-gray-800 border border-gray-700 rounded-lg px-4 py-2 text-sm text-white focus:outline-none">
            <option value="All">All Status</option>
            <option value="in_stock">In Stock</option>
            <option value="low_stock">Low Stock</option>
            <option value="out_of_stock">Out of Stock</option>
          </select>
          <span className="text-sm text-gray-500 self-center">{filtered.length} products</span>
        </div>

        <div className="bg-gray-900 rounded-xl border border-gray-800 overflow-hidden">
          <table className="w-full">
            <thead>
              <tr className="border-b border-gray-800 bg-gray-950">
                <th className="text-left px-4 py-3 text-xs text-gray-400 font-medium">Product</th>
                <th className="text-left px-4 py-3 text-xs text-gray-400 font-medium">SKU</th>
                <th className="text-left px-4 py-3 text-xs text-gray-400 font-medium">Category</th>
                <th className="text-left px-4 py-3 text-xs text-gray-400 font-medium">Stock</th>
                <th className="text-left px-4 py-3 text-xs text-gray-400 font-medium">Price</th>
                <th className="text-left px-4 py-3 text-xs text-gray-400 font-medium">Value</th>
                <th className="text-left px-4 py-3 text-xs text-gray-400 font-medium">Supplier</th>
                <th className="text-left px-4 py-3 text-xs text-gray-400 font-medium">Status</th>
                <th className="text-left px-4 py-3 text-xs text-gray-400 font-medium">Actions</th>
              </tr>
            </thead>
            <tbody>
              {loading ? (
                <tr><td colSpan={9} className="text-center py-12 text-gray-500">Loading inventory...</td></tr>
              ) : filtered.length === 0 ? (
                <tr><td colSpan={9} className="text-center py-12 text-gray-500">No products found</td></tr>
              ) : filtered.map((item, i) => (
                <tr key={item.id} className={'border-b border-gray-800 hover:bg-gray-800 transition ' + (i % 2 === 0 ? '' : 'bg-gray-900')}>
                  <td className="px-4 py-3 font-medium text-sm text-white">{item.product_name}</td>
                  <td className="px-4 py-3 text-xs text-gray-400 font-mono">{item.sku}</td>
                  <td className="px-4 py-3"><span className="text-xs bg-gray-800 text-gray-300 px-2 py-1 rounded-full">{item.category}</span></td>
                  <td className="px-4 py-3">
                    {editItem?.id === item.id ? (
                      <div className="flex items-center gap-2">
                        <input type="number" value={newQty} onChange={e => setNewQty(e.target.value)}
                          className="w-20 bg-gray-700 border border-gray-600 rounded px-2 py-1 text-sm text-white focus:outline-none"
                          placeholder={String(item.quantity)} />
                        <button onClick={() => updateStock(item.sku)} className="text-xs bg-green-600 hover:bg-green-500 px-2 py-1 rounded transition">Save</button>
                        <button onClick={() => setEditItem(null)} className="text-xs bg-gray-700 hover:bg-gray-600 px-2 py-1 rounded transition">Cancel</button>
                      </div>
                    ) : (
                      <div className="flex items-center gap-2">
                        <span className={'font-bold text-sm ' + (item.quantity === 0 ? 'text-red-400' : item.quantity <= item.reorder_level ? 'text-yellow-400' : 'text-white')}>
                          {item.quantity}
                        </span>
                        <span className="text-xs text-gray-600">/ {item.reorder_level} min</span>
                      </div>
                    )}
                  </td>
                  <td className="px-4 py-3 text-sm text-gray-300">${item.unit_price}</td>
                  <td className="px-4 py-3 text-sm text-green-400 font-medium">${(item.quantity * item.unit_price).toFixed(2)}</td>
                  <td className="px-4 py-3 text-xs text-gray-400">{item.supplier}</td>
                  <td className="px-4 py-3">
                    <span className={'text-xs px-2 py-1 rounded-full font-medium ' + statusColor(item.stock_status)}>
                      {statusLabel(item.stock_status)}
                    </span>
                  </td>
                  <td className="px-4 py-3">
                    <div className="flex gap-2">
                      <button onClick={() => { setEditItem(item); setNewQty(String(item.quantity)) }}
                        className="text-xs bg-blue-900 hover:bg-blue-800 text-blue-300 px-2 py-1 rounded transition">Update</button>
                      <button onClick={() => deleteProduct(item.sku, item.product_name)}
                        className="text-xs bg-red-900 hover:bg-red-800 text-red-300 px-2 py-1 rounded transition">Delete</button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        {summary && summary.low_stock > 0 && (
          <div className="mt-4 bg-yellow-900 border border-yellow-700 rounded-xl p-4 flex items-center gap-3">
            <div className="w-2 h-2 bg-yellow-400 rounded-full animate-pulse"></div>
            <p className="text-sm text-yellow-300">
              <span className="font-medium">{summary.low_stock} product{summary.low_stock > 1 ? 's' : ''} running low on stock</span> — consider reordering soon.
            </p>
          </div>
        )}
      </div>

      {showAddForm && (
        <div className="fixed inset-0 bg-black bg-opacity-70 flex items-center justify-center z-50 p-4">
          <div className="bg-gray-900 rounded-2xl border border-gray-700 p-6 w-full max-w-lg">
            <h2 className="text-lg font-semibold mb-4">Add New Product</h2>
            <div className="grid grid-cols-2 gap-4">
              {[
                { label: 'Product Name', key: 'product_name', placeholder: 'iPhone 15 Pro', full: true },
                { label: 'Category', key: 'category', placeholder: 'Electronics', full: false },
                { label: 'SKU', key: 'sku', placeholder: 'ELEC-011', full: false },
                { label: 'Supplier', key: 'supplier', placeholder: 'Apple Inc', full: false },
                { label: 'Quantity', key: 'quantity', placeholder: '100', full: false },
                { label: 'Unit Price ($)', key: 'unit_price', placeholder: '999.99', full: false },
                { label: 'Reorder Level', key: 'reorder_level', placeholder: '10', full: false },
              ].map(field => (
                <div key={field.key} className={field.full ? 'col-span-2' : ''}>
                  <label className="text-xs text-gray-400 mb-1 block">{field.label}</label>
                  <input type="text" placeholder={field.placeholder}
                    value={form[field.key as keyof typeof form]}
                    onChange={e => setForm(prev => ({ ...prev, [field.key]: e.target.value }))}
                    className="w-full bg-gray-800 border border-gray-700 rounded-lg px-3 py-2 text-sm text-white focus:outline-none focus:border-blue-500" />
                </div>
              ))}
            </div>
            <div className="flex gap-3 mt-6">
              <button onClick={addProduct} className="flex-1 bg-blue-600 hover:bg-blue-500 py-2 rounded-lg text-sm font-medium transition">Add Product</button>
              <button onClick={() => setShowAddForm(false)} className="flex-1 bg-gray-800 hover:bg-gray-700 py-2 rounded-lg text-sm transition">Cancel</button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
