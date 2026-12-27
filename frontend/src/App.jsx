
import { useState, useEffect, useCallback } from 'react'
import {
  LayoutDashboard, Files, MessageSquare, Settings, Search, Bell,
  Plus, ArrowUpRight, FileText, FileCheck, Database, Activity,
  Sparkles, ChevronRight, MoreHorizontal, Command, Menu, X,
  ShieldCheck, RefreshCw,
} from 'lucide-react'

import { useDocuments } from './hooks/useDocuments'
import { getSystemStats } from './api'
import DocumentsPage from './components/DocumentsPage'
import ChatPage from './components/ChatPage'
import SettingsPage from './components/SettingsPage'
import { getCelebrationTheme } from './utils/celebrationTheme'

const navigation = [
  { label: 'Overview', icon: LayoutDashboard },
  { label: 'Documents', icon: Files },
  { label: 'AI Assistant', icon: MessageSquare },
  { label: 'Settings', icon: Settings },
]

function getGreeting() {
  const hour = new Date().getHours()
  if (hour >= 5 && hour < 12) return 'Good morning'
  if (hour >= 12 && hour < 17) return 'Good afternoon'
  if (hour >= 17 && hour < 21) return 'Good evening'
  return 'Good night'
}

function getDocumentName(filename) {
  return filename
    .replace(/\.[^/.]+$/, '')
    .replace(/[_-]/g, ' ')
    .replace(/\b\w/g, letter => letter.toUpperCase())
}

function getCategory(filename) {
  const name = filename.toLowerCase()

  if (name.includes('employee') || name.includes('hr')) return 'Human Resources'
  if (name.includes('security') || name.includes('it')) return 'IT & Security'
  if (name.includes('remote') || name.includes('work')) return 'Operations'
  if (name.includes('customer') || name.includes('support')) return 'Customer Experience'

  return 'General Knowledge'
}

function App() {
  const [activePage, setActivePage] = useState('Overview')
  const [mobileMenu, setMobileMenu] = useState(false)
  const [greeting, setGreeting] = useState(getGreeting)
  const [systemStats, setSystemStats] = useState(null)
  const [statsLoading, setStatsLoading] = useState(true)
  const [statsError, setStatsError] = useState('')
  const [selectedStat, setSelectedStat] = useState(null)
  const [profileMenuOpen, setProfileMenuOpen] = useState(false)
  const [workspaceMenuOpen, setWorkspaceMenuOpen] = useState(false)

  const [celebrationTheme, setCelebrationTheme] = useState(() =>
    getCelebrationTheme()
  )

  useEffect(() => {
    const updateCelebration = () => {
      setCelebrationTheme(getCelebrationTheme())
    }

    const interval = window.setInterval(updateCelebration, 60 * 60 * 1000)

    return () => window.clearInterval(interval)
  }, [])

  const {
    documents,
    totalDocuments,
    loading,
    error,
    refreshDocuments,
  } = useDocuments()

  const refreshSystemStats = useCallback(async () => {
    setStatsLoading(true)

    try {
      const data = await getSystemStats()
      setSystemStats(data)
      setStatsError('')
    } catch (err) {
      setStatsError(err.message || 'Could not retrieve system information.')
    } finally {
      setStatsLoading(false)
    }
  }, [])

  useEffect(() => {
    const interval = window.setInterval(() => {
      setGreeting(getGreeting())
    }, 60000)

    return () => window.clearInterval(interval)
  }, [])

  useEffect(() => {
    refreshSystemStats()

    const interval = window.setInterval(() => {
      refreshSystemStats()
    }, 30000)

    return () => window.clearInterval(interval)
  }, [refreshSystemStats])

  useEffect(() => {
    if (!selectedStat) return

    const handleEscape = event => {
      if (event.key === 'Escape') setSelectedStat(null)
    }

    window.addEventListener('keydown', handleEscape)

    return () => window.removeEventListener('keydown', handleEscape)
  }, [selectedStat])

  const ai = systemStats?.ai
  const backend = systemStats?.backend
  const knowledge = systemStats?.knowledge_base

  const backendOnline = backend?.status === 'online'
  const aiOnline = ai?.status === 'online'
  const modelAvailable = ai?.model_available === true
  const databaseConnected = knowledge?.status === 'Connected'

  const systemOperational =
    backendOnline && aiOnline && modelAvailable && databaseConnected

  const stats = [
    {
      label: 'Documents indexed',
      value: loading ? '...' : String(totalDocuments).padStart(2, '0'),
      change: 'Open document library',
      icon: Files,
      action: () => setActivePage('Documents'),
    },
    {
      label: 'Knowledge chunks',
      value: statsLoading ? '...' : String(knowledge?.total_chunks ?? '—'),
      change: 'View knowledge storage',
      icon: Database,
      action: () => setSelectedStat('chunks'),
    },
    {
      label: 'AI model',
      value: ai?.model || (statsLoading ? 'Checking...' : 'Unavailable'),
      change: aiOnline
        ? modelAvailable ? 'Model available' : 'Model not installed'
        : 'Ollama offline',
      icon: Sparkles,
      action: () => setSelectedStat('ai'),
    },
    {
      label: 'System status',
      value: statsLoading
        ? 'Checking'
        : systemOperational
          ? 'Operational'
          : backendOnline
            ? 'Attention'
            : 'Offline',
      change: statsError ? 'Unable to retrieve status' : 'View service health',
      icon: Activity,
      action: () => setSelectedStat('system'),
    },
  ]

  const detailContent = {
    chunks: {
      title: 'Knowledge storage',
      description: 'Text chunks stored in your ChromaDB collection for semantic retrieval.',
      rows: [
        ['Total chunks', String(knowledge?.total_chunks ?? 'Unavailable')],
        ['Database', knowledge?.database || 'Unknown'],
        ['Collection', knowledge?.collection_name || 'Unknown'],
        ['Connection', knowledge?.status || 'Unknown'],
      ],
    },

    ai: {
      title: 'AI model information',
      description: 'Live connection details returned by your Ollama service.',
      rows: [
        ['Provider', ai?.provider || 'Ollama'],
        ['Model', ai?.model || 'Unavailable'],
        ['Connection', aiOnline ? 'Online' : 'Offline'],
        ['Model installed', modelAvailable ? 'Yes' : 'No'],
        ['Ollama address', ai?.base_url || 'Unavailable'],
      ],
    },

    system: {
      title: 'System health',
      description: 'Live status of the services powering EnterpriseIQ.',
      rows: [
        ['FastAPI backend', backendOnline ? 'Online' : 'Offline'],
        ['Ollama service', aiOnline ? 'Online' : 'Offline'],
        ['AI model', modelAvailable ? 'Available' : 'Unavailable'],
        ['ChromaDB', databaseConnected ? 'Connected' : 'Disconnected'],
        ['Last checked', new Date().toLocaleTimeString()],
      ],
    },
  }

  const selectedDetail = selectedStat
    ? detailContent[selectedStat]
    : null

  const closeDetail = () => setSelectedStat(null)

  const openPage = page => {
    setActivePage(page)
    setSelectedStat(null)
    setMobileMenu(false)
  }

  return (
    <div className={`app-shell celebration-${celebrationTheme.id}`}>

      {mobileMenu && (
        <div
          className="mobile-overlay"
          onClick={() => setMobileMenu(false)}
        />
      )}

      <aside className={`sidebar ${mobileMenu ? 'sidebar-open' : ''}`}>

        <div className="brand">
          <div className="brand-mark">
            <Command size={22} strokeWidth={1.6} />
          </div>

          <div>
            <h1>EnterpriseIQ</h1>
            <span>INTELLIGENCE PLATFORM</span>
          </div>

          <button
            className="mobile-close"
            onClick={() => setMobileMenu(false)}
            aria-label="Close navigation"
          >
            <X size={19} />
          </button>
        </div>

        <div className="workspace-label">WORKSPACE</div>

        <button
          type="button"
          className="workspace-card"
          onClick={() => {
            setWorkspaceMenuOpen(prev => !prev)
            setProfileMenuOpen(false)
          }}
          aria-expanded={workspaceMenuOpen}
          aria-label="Open workspace details"
        >
          <div className="workspace-avatar">E</div>

          <div className="workspace-info">
            <strong>Enterprise Workspace</strong>
            <span>Local environment</span>
          </div>

          <ChevronRight
            size={16}
            style={{
              transform: workspaceMenuOpen ? 'rotate(90deg)' : 'rotate(0deg)',
              transition: 'transform 0.2s ease'
            }}
          />
        </button>
        {workspaceMenuOpen && (
          <div className="workspace-menu">
            <div className="workspace-menu-heading">
              <strong>Workspace Management</strong>
              <span>EnterpriseIQ local workspace</span>
            </div>

            <div className="workspace-menu-details">
              <div>
                <span>Workspace</span>
                <strong>Enterprise Workspace</strong>
              </div>

              <div>
                <span>Environment</span>
                <strong>Local environment</strong>
              </div>

              <div>
                <span>Backend</span>
                <strong>{backendOnline ? 'Online' : 'Offline'}</strong>
              </div>

              <div>
                <span>Knowledge storage</span>
                <strong>{databaseConnected ? 'Connected' : 'Disconnected'}</strong>
              </div>

              <div>
                <span>Indexed documents</span>
                <strong>{totalDocuments}</strong>
              </div>
            </div>

            <button
              type="button"
              className="workspace-menu-action"
              onClick={() => {
                openPage('Settings')
                setWorkspaceMenuOpen(false)
              }}
            >
              <Settings size={16} />
              Workspace settings
              <ArrowUpRight size={14} />
            </button>

            <button
              type="button"
              className="workspace-menu-action"
              onClick={() => {
                openPage('Documents')
                setWorkspaceMenuOpen(false)
              }}
            >
              <Files size={16} />
              Open knowledge library
              <ArrowUpRight size={14} />
            </button>
          </div>
        )}

        <div className="nav-label">PLATFORM</div>

        <nav className="navigation">
          {navigation.map(item => {
            const Icon = item.icon

            return (
              <button
                key={item.label}
                className={`nav-item ${activePage === item.label ? 'active' : ''}`}
                onClick={() => openPage(item.label)}
              >
                <Icon size={18} strokeWidth={1.7} />
                <span>{item.label}</span>

                {item.label === 'Documents' && (
                  <span className="nav-count">{totalDocuments}</span>
                )}
              </button>
            )
          })}
        </nav>

        <div className="sidebar-bottom">
          <div className="security-card">
            <ShieldCheck size={20} />
            <div>
              <strong>Private by design</strong>
              <span>Your AI runs locally.</span>
            </div>
          </div>

          <button
            type="button"
            className="profile"
            onClick={() => setProfileMenuOpen(prev => !prev)}
            aria-expanded={profileMenuOpen}
            aria-label="Open administrator profile menu"
          >
            <div className="profile-avatar">M</div>

            <div className="profile-info">
              <strong>Workspace Admin</strong>
              <span>Administrator</span>
            </div>

            <MoreHorizontal size={19} />
          </button>
          {profileMenuOpen && (
            <div className="profile-menu">
              <div className="profile-menu-heading">
                <strong>Account information</strong>
                <span>Workspace Admin</span>
              </div>

              <div className="profile-menu-details">
                <div>
                  <span>Role</span>
                  <strong>Administrator</strong>
                </div>

                <div>
                  <span>Workspace</span>
                  <strong>Enterprise Workspace</strong>
                </div>

                <div>
                  <span>Environment</span>
                  <strong>Local environment</strong>
                </div>
              </div>

              <button
                type="button"
                className="profile-menu-action"
                onClick={() => {
                  openPage('Settings')
                  setProfileMenuOpen(false)
                }}
              >
                <Settings size={16} />
                Account settings
                <ArrowUpRight size={14} />
              </button>
            </div>
          )}
        </div>

      </aside>

      <main className="main-area">

        <header className="topbar">
          <div className="topbar-left">
            <button
              className="mobile-menu"
              onClick={() => setMobileMenu(true)}
              aria-label="Open navigation"
            >
              <Menu size={21} />
            </button>

            <div className="breadcrumb">
              Workspace
              <ChevronRight size={14} />
              <span>{activePage}</span>
            </div>
          </div>

          <div className="topbar-actions">
            <div className="system-indicator">
              <span className={`status-dot ${aiOnline ? '' : 'status-offline'}`} />
              {aiOnline ? 'LOCAL AI ACTIVE' : 'LOCAL AI OFFLINE'}
            </div>

            <button
              className="icon-button"
              onClick={() => openPage('Documents')}
              aria-label="Open documents"
              title="Open document library"
            >
              <Search size={19} />
            </button>

            <button
              className="icon-button notification-button"
              onClick={() => setSelectedStat('system')}
              aria-label="View system status"
              title="View system status"
            >
              <Bell size={19} />
              <span />
            </button>

            <div className="top-avatar">M</div>
          </div>
        </header>

        {activePage === 'Documents' ? (
          <div className="page-content">
            <DocumentsPage
              documents={documents}
              totalDocuments={totalDocuments}
              loading={loading}
              error={error}
              refreshDocuments={refreshDocuments}
            />
          </div>
        ) : activePage === 'AI Assistant' ? (
          <div className="page-content">
            <ChatPage />
          </div>
        ) : activePage === 'Settings' ? (
          <div className="page-content">
            <SettingsPage />
          </div>
        ) : (
          <div className="page-content">

            <div className="welcome-row">
              <div>
                <div className="eyebrow">
                  <span className="eyebrow-line" />
                  YOUR INTELLIGENCE HUB
                </div>

                <h2>
                  {greeting},
                  <span> welcome back.</span>
                </h2>

                <p>
                  Your enterprise knowledge, organized and ready to explore.
                </p>
              </div>

              <button
                className="primary-button"
                onClick={() => openPage('Documents')}
              >
                <Plus size={17} />
                Add document
              </button>
            </div>

            {statsError && (
              <div className="health-note" role="alert">
                System statistics could not be refreshed: {statsError}
                <button
                  onClick={refreshSystemStats}
                  disabled={statsLoading}
                >
                  Retry
                </button>
              </div>
            )}

            <section className="stats-grid">
              {stats.map(stat => {
                const Icon = stat.icon

                return (
                  <button
                    type="button"
                    className="stat-card stat-card-button"
                    key={stat.label}
                    onClick={stat.action}
                    title={`View ${stat.label} details`}
                  >
                    <div className="stat-top">
                      <span>{stat.label}</span>
                      <div className="stat-icon">
                        <Icon size={18} />
                      </div>
                    </div>

                    <div className="stat-value">{stat.value}</div>

                    <div className="stat-footer">
                      <span className="stat-change">
                        <ArrowUpRight size={14} />
                        {stat.change}
                      </span>
                    </div>
                  </button>
                )
              })}
            </section>

            <section className="content-grid">

              <div className="panel documents-panel">
                <div className="panel-heading">
                  <div>
                    <div className="section-eyebrow">KNOWLEDGE BASE</div>
                    <h3>Recent documents</h3>
                    <p>Your indexed enterprise knowledge.</p>
                  </div>

                  <button
                    className="text-button"
                    onClick={() => openPage('Documents')}
                  >
                    View all
                    <ArrowUpRight size={15} />
                  </button>
                </div>

                <div className="document-list">
                  {loading ? (
                    <p className="health-note">Loading documents from backend...</p>
                  ) : error ? (
                    <p className="health-note">{error}</p>
                  ) : documents.length === 0 ? (
                    <p className="health-note">No documents uploaded yet.</p>
                  ) : (
                    documents.map(doc => (
                      <div className="document-row" key={doc.filename}>
                        <div className="file-icon">
                          <FileText size={19} />
                        </div>

                        <div className="document-info">
                          <strong>{getDocumentName(doc.filename)}</strong>
                          <span>{doc.filename}</span>
                        </div>

                        <div className="document-category">
                          {getCategory(doc.filename)}
                        </div>

                        <div className="document-status">
                          <span className="status-dot" />
                          Indexed
                        </div>

                        <button
                          className="row-more"
                          onClick={() => openPage('Documents')}
                          aria-label={`Open ${doc.filename}`}
                        >
                          <MoreHorizontal size={19} />
                        </button>
                      </div>
                    ))
                  )}
                </div>

                <div className="panel-footer">
                  <FileCheck size={15} />
                  {loading
                    ? 'Checking your knowledge base...'
                    : `${totalDocuments} documents found in your backend.`}
                </div>
              </div>

              <div className="right-column">

                <div className="ai-card">
                  <div className="ai-card-top">
                    <div className="ai-icon">
                      <Sparkles size={21} />
                    </div>
                    <span className="ai-label">INTELLIGENCE ENGINE</span>
                  </div>

                  <h3>
                    Knowledge at
                    <span> your command.</span>
                  </h3>

                  <p>
                    Ask questions across your enterprise documents.
                    Get contextual answers with source references.
                  </p>

                  <div className="ai-model">
                    <span className={`status-dot ${aiOnline && modelAvailable ? '' : 'status-offline'}`} />
                    {ai?.model || 'Ollama model unavailable'}
                    <span className="model-tag">
                      {modelAvailable ? 'LOCAL' : 'OFFLINE'}
                    </span>
                  </div>

                  <button
                    className="ai-button"
                    onClick={() => openPage('AI Assistant')}
                  >
                    Open AI assistant
                    <ArrowUpRight size={17} />
                  </button>

                  <div className="ai-decoration">IQ</div>
                </div>

                <div className="panel activity-panel">
                  <div className="section-eyebrow">SYSTEM OVERVIEW</div>
                  <h3>Platform health</h3>

                  <div className="health-row">
                    <div className="health-icon">
                      <Activity size={17} />
                    </div>
                    <div>
                      <strong>API server</strong>
                      <span>FastAPI backend</span>
                    </div>
                    <span className="health-status">
                      {statsLoading ? 'Checking' : backendOnline ? 'Online' : 'Offline'}
                    </span>
                  </div>

                  <div className="health-row">
                    <div className="health-icon">
                      <Database size={17} />
                    </div>
                    <div>
                      <strong>Vector database</strong>
                      <span>ChromaDB</span>
                    </div>
                    <span className="health-status">
                      {statsLoading ? 'Checking' : databaseConnected ? 'Connected' : 'Disconnected'}
                    </span>
                  </div>

                  <div className="health-row">
                    <div className="health-icon">
                      <Sparkles size={17} />
                    </div>
                    <div>
                      <strong>Language model</strong>
                      <span>
                        {ai?.provider || 'Ollama'} · {ai?.model || 'Unknown model'}
                      </span>
                    </div>
                    <span className="health-status">
                      {statsLoading ? 'Checking' : modelAvailable ? 'Available' : 'Unavailable'}
                    </span>
                  </div>

                  <button
                    type="button"
                    className="text-button"
                    onClick={() => setSelectedStat('system')}
                  >
                    View full system status
                    <ArrowUpRight size={15} />
                  </button>
                </div>

              </div>
            </section>

            <footer className="page-footer">
              <span>ENTERPRISEIQ</span>
              <span>PRIVATE KNOWLEDGE. INTELLIGENT ANSWERS.</span>
              <span>VERSION 1.0.0</span>
            </footer>

          </div>
        )}

        {/* SYSTEM DETAILS MODAL */}
        {selectedDetail && (
          <div
            onClick={closeDetail}
            style={{
              position: 'fixed',
              inset: 0,
              zIndex: 99999,
              background: 'rgba(0, 0, 0, 0.78)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              padding: '20px',
              backdropFilter: 'blur(6px)',
            }}
          >
            <section
              role="dialog"
              aria-modal="true"
              aria-labelledby="system-detail-title"
              onClick={event => event.stopPropagation()}
              style={{
                width: '100%',
                maxWidth: '540px',
                maxHeight: '85vh',
                overflowY: 'auto',
                boxSizing: 'border-box',
                background: '#351C29',
                color: '#F5F0EB',
                border: '1px solid #B88955',
                borderRadius: '16px',
                padding: '28px',
                boxShadow: '0 25px 80px rgba(0,0,0,0.55)',
              }}
            >
              <div style={{
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
                gap: '16px',
              }}>
                <div>
                  <div className="section-eyebrow">
                    ENTERPRISEIQ DETAILS
                  </div>
                  <h3
                    id="system-detail-title"
                    style={{ margin: '10px 0 0', color: '#E9D4B5' }}
                  >
                    {selectedDetail.title}
                  </h3>
                </div>

                <button
                  className="icon-button"
                  onClick={closeDetail}
                  aria-label="Close details"
                >
                  <X size={19} />
                </button>
              </div>

              <p style={{
                color: '#B9A6AC',
                lineHeight: 1.7,
                margin: '20px 0',
              }}>
                {selectedDetail.description}
              </p>

              <div>
                {selectedDetail.rows.map(([label, value]) => (
                  <div
                    key={label}
                    style={{
                      display: 'grid',
                      gridTemplateColumns: 'minmax(120px, 1fr) minmax(0, 1.2fr)',
                      gap: '16px',
                      alignItems: 'center',
                      padding: '15px 0',
                      borderBottom: '1px solid rgba(233,212,181,0.15)',
                    }}
                  >
                    <span style={{ color: '#B9A6AC' }}>{label}</span>
                    <strong style={{
                      color: '#F5F0EB',
                      textAlign: 'right',
                      overflowWrap: 'anywhere',
                    }}>
                      {value}
                    </strong>
                  </div>
                ))}
              </div>

              {statsError && (
                <p style={{ color: '#F0A5A5', marginTop: '16px' }}>
                  {statsError}
                </p>
              )}

              <div style={{
                display: 'flex',
                justifyContent: 'flex-end',
                flexWrap: 'wrap',
                gap: '12px',
                marginTop: '25px',
              }}>
                {selectedStat === 'chunks' && (
                  <button
                    className="primary-button"
                    onClick={() => openPage('Settings')}
                  >
                    Open settings
                    <ArrowUpRight size={16} />
                  </button>
                )}

                {selectedStat === 'ai' && (
                  <button
                    className="primary-button"
                    onClick={() => openPage('AI Assistant')}
                  >
                    Open AI assistant
                    <ArrowUpRight size={16} />
                  </button>
                )}

                {selectedStat === 'system' && (
                  <button
                    className="primary-button"
                    onClick={refreshSystemStats}
                    disabled={statsLoading}
                  >
                    <RefreshCw
                      size={16}
                      className={statsLoading ? 'refresh-spinning' : ''}
                    />
                    {statsLoading ? 'Refreshing...' : 'Refresh status'}
                  </button>
                )}
              </div>
            </section>
          </div>
        )}

      </main>
    </div>
  )
}

export default App
