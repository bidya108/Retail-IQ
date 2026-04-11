'use client'

import { useState, useRef, useEffect } from 'react'
import Link from 'next/link'

interface Message {
  role: 'user' | 'assistant'
  content: string
  category?: string
  sql?: string
}

interface Stats {
  total_orders: number
  total_revenue: number
  avg_order_value: number
  states_covered: number
}

export default function Home() {
  const [messages, setMessages] = useState<Message[]>([
    {
      role: 'assistant',
      content: 'Hi! I am RetailIQ — your AI retail analytics assistant. Ask me anything about sales, revenue, customers, or store policies.',
    }
  ])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const [stats, setStats] = useState<Stats | null>(null)
  const [statsLoading, setStatsLoading] = useState(false)
  const messagesEndRef = useRef<HTMLDivElement>(null)

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }

  useEffect(() => {
    scrollToBottom()
  }, [messages, loading])

  const fetchStats = async () => {
    setStatsLoading(true)
    try {
      const res = await fetch('/api/stats')
      const data = await res.json()
      setStats(data)
    } catch {
      alert('Make sure the FastAPI server is running on port 8000')
    }
    setStatsLoading(false)
  }

  const sendMessage = async () => {
    if (!input.trim() || loading) return
    const userMessage: Message = { role: 'user', content: input }
    setMessages(prev => [...prev, userMessage])
    setInput('')
    setLoading(true)
    try {
      const res = await fetch('/api/ask', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ question: input })
      })
      const data = await res.json()
      const assistantMessage: Message = {
        role: 'assistant',
        content: data.answer,
        category: data.category,
        sql: data.sql_used
      }
      setMessages(prev => [...prev, assistantMessage])
    } catch {
      setMessages(prev => [...prev, {
        role: 'assistant',
        content: 'Error connecting to the API. Make sure FastAPI is running on port 8000.'
      }])
    }
    setLoading(false)
  }

  const suggestions = [
    'What are our top 5 states by revenue?',
    'Which product category makes the most money?',
    'What is our return policy for electronics?',
    'How many orders were cancelled?',
    'What is our shipping policy?'
  ]

  return (
    <div className="h-screen bg-gray-950 text-white flex flex-col overflow-hidden">
      <header className="flex-shrink-0 border-b border-gray-800 px-6 py-4 flex items-center justify-between bg-gray-950 z-10">
        <div className="flex items-center gap-3">
          <div className="w-8 h-8 bg-blue-600 rounded-lg flex items-center justify-center font-bold text-sm">R</div>
          <div>
            <h1 className="font-semibold text-white">RetailIQ</h1>
            <p className="text-xs text-gray-400">Smart Retail Intelligence Platform</p>
          </div>
        </div>
        <div className="flex items-center gap-3">
          <Link href="/inventory" className="text-sm text-gray-400 hover:text-white transition px-3 py-2 rounded-lg hover:bg-gray-800">
            Inventory
          </Link>
          <button
            onClick={fetchStats}
            className="text-sm bg-gray-800 hover:bg-gray-700 px-4 py-2 rounded-lg transition"
          >
            {statsLoading ? 'Loading...' : 'View Live Stats'}
          </button>
        </div>
      </header>

      {stats && (
        <div className="flex-shrink-0 grid grid-cols-4 gap-4 px-6 py-4 border-b border-gray-800 bg-gray-900 z-10">
          <div className="text-center">
            <div className="text-2xl font-bold text-blue-400">{stats.total_orders.toLocaleString()}</div>
            <div className="text-xs text-gray-400 mt-1">Total Orders</div>
          </div>
          <div className="text-center">
            <div className="text-2xl font-bold text-green-400">R${stats.total_revenue.toLocaleString()}</div>
            <div className="text-xs text-gray-400 mt-1">Total Revenue</div>
          </div>
          <div className="text-center">
            <div className="text-2xl font-bold text-purple-400">R${stats.avg_order_value}</div>
            <div className="text-xs text-gray-400 mt-1">Avg Order Value</div>
          </div>
          <div className="text-center">
            <div className="text-2xl font-bold text-orange-400">{stats.states_covered}</div>
            <div className="text-xs text-gray-400 mt-1">States Covered</div>
          </div>
        </div>
      )}

      <div className="flex-1 overflow-y-auto px-6 py-6 space-y-6 max-w-4xl mx-auto w-full">
        {messages.map((msg, i) => (
          <div key={i} className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
            <div className={`max-w-2xl ${msg.role === 'user' ? 'order-2' : 'order-1'}`}>
              {msg.role === 'assistant' && (
                <div className="flex items-center gap-2 mb-2">
                  <div className="w-6 h-6 bg-blue-600 rounded-md flex items-center justify-center text-xs font-bold">R</div>
                  <span className="text-xs text-gray-400">RetailIQ</span>
                  {msg.category && (
                    <span className={`text-xs px-2 py-0.5 rounded-full ${
                      msg.category.includes('sql') ? 'bg-blue-900 text-blue-300' :
                      msg.category.includes('policy') ? 'bg-green-900 text-green-300' :
                      'bg-purple-900 text-purple-300'
                    }`}>
                      {msg.category}
                    </span>
                  )}
                </div>
              )}
              <div className={`rounded-2xl px-4 py-3 ${
                msg.role === 'user' ? 'bg-blue-600 text-white' : 'bg-gray-800 text-gray-100'
              }`}>
                <p className="text-sm leading-relaxed whitespace-pre-wrap">{msg.content}</p>
              </div>
              {msg.sql && msg.sql.length > 0 && (
                <details className="mt-2">
                  <summary className="text-xs text-gray-500 cursor-pointer hover:text-gray-300 transition">
                    View generated SQL
                  </summary>
                  <div className="mt-1 bg-gray-900 border border-gray-700 rounded-lg p-3">
                    <code className="text-xs text-green-400 font-mono">{msg.sql}</code>
                  </div>
                </details>
              )}
            </div>
          </div>
        ))}
        {loading && (
          <div className="flex justify-start">
            <div className="bg-gray-800 rounded-2xl px-4 py-3">
              <div className="flex gap-1">
                <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{animationDelay: '0ms'}}></div>
                <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{animationDelay: '150ms'}}></div>
                <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{animationDelay: '300ms'}}></div>
              </div>
            </div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      {messages.length === 1 && (
        <div className="flex-shrink-0 px-6 pb-4 max-w-4xl mx-auto w-full">
          <p className="text-xs text-gray-500 mb-3">Try asking:</p>
          <div className="flex flex-wrap gap-2">
            {suggestions.map((s, i) => (
              <button key={i} onClick={() => setInput(s)}
                className="text-xs bg-gray-800 hover:bg-gray-700 text-gray-300 px-3 py-2 rounded-lg transition border border-gray-700">
                {s}
              </button>
            ))}
          </div>
        </div>
      )}

      <div className="flex-shrink-0 border-t border-gray-800 px-6 py-4 bg-gray-950">
        <div className="max-w-4xl mx-auto flex gap-3">
          <input
            type="text"
            value={input}
            onChange={e => setInput(e.target.value)}
            onKeyDown={e => e.key === 'Enter' && sendMessage()}
            placeholder="Ask anything about your retail data..."
            className="flex-1 bg-gray-800 border border-gray-700 rounded-xl px-4 py-3 text-sm text-white placeholder-gray-500 focus:outline-none focus:border-blue-500 transition"
          />
          <button onClick={sendMessage} disabled={loading || !input.trim()}
            className="bg-blue-600 hover:bg-blue-500 disabled:opacity-50 disabled:cursor-not-allowed px-5 py-3 rounded-xl text-sm font-medium transition">
            Send
          </button>
        </div>
        <p className="text-center text-xs text-gray-600 mt-3">RetailIQ — Powered by Groq LLM + PostgreSQL + dbt</p>
      </div>
    </div>
  )
}
