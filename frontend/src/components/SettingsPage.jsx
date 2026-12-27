
import { useState } from 'react'
import {
    Settings,
    ShieldCheck,
    Database,
    Cpu,
    HardDrive,
    Info,
    CheckCircle2,
    ChevronRight,
    X,
} from 'lucide-react'

const settingsItems = [
    {
        id: 'storage',
        title: 'Knowledge storage',
        value: 'Local environment',
        icon: Database,
        description: 'Document storage and knowledge files',
        details: [
            ['Storage type', 'Local file storage'],
            ['Purpose', 'Stores uploaded PDF, DOCX and TXT documents'],
            ['Processing', 'Documents are extracted and divided into searchable chunks'],
            ['Access', 'Managed by the EnterpriseIQ backend'],
        ],
        explanation:
            'EnterpriseIQ keeps its uploaded knowledge documents in the project environment. The backend processes these files before indexing their content.',
    },
    {
        id: 'ai',
        title: 'AI engine',
        value: 'Ollama',
        icon: Cpu,
        description: 'Local AI response generation',
        details: [
            ['AI provider', 'Ollama'],
            ['Generation model', 'llama3.2:3b'],
            ['Purpose', 'Generates answers using retrieved document context'],
            ['Execution', 'Local model runtime'],
        ],
        explanation:
            'The AI engine powers the EnterpriseIQ assistant. It uses retrieved document information to generate responses to user questions.',
    },
    {
        id: 'database',
        title: 'Vector database',
        value: 'ChromaDB',
        icon: HardDrive,
        description: 'Semantic document search',
        details: [
            ['Database', 'ChromaDB'],
            ['Purpose', 'Stores document embeddings'],
            ['Search method', 'Semantic similarity search'],
            ['Used by', 'The retrieval component of the RAG pipeline'],
        ],
        explanation:
            'ChromaDB helps EnterpriseIQ find document sections that are semantically related to a question, rather than relying only on exact keyword matches.',
    },
    {
        id: 'security',
        title: 'Data handling',
        value: 'Local processing',
        icon: ShieldCheck,
        description: 'Document processing and privacy',
        details: [
            ['Document processing', 'Local backend'],
            ['AI execution', 'Local Ollama runtime'],
            ['Knowledge indexing', 'Local vector database'],
            ['Data flow', 'Upload → Extraction → Embeddings → Retrieval → Answer'],
        ],
        explanation:
            'The application is designed around local document processing and local AI services. Actual data handling also depends on how the application is configured and deployed.',
    },
]

export default function SettingsPage() {
    const [selectedItem, setSelectedItem] = useState(null)
    const [showArchitecture, setShowArchitecture] = useState(false)

    const openDetails = (item) => {
        setSelectedItem(item)
    }
    const SelectedIcon = selectedItem?.icon
    return (
        <div className="settings-page">
            <div className="settings-page-header">
                <div>
                    <div className="eyebrow">
                        <span className="eyebrow-line" />
                        SYSTEM CONFIGURATION
                    </div>

                    <h2>Application <span>settings.</span></h2>

                    <p>Explore and manage your EnterpriseIQ system information.</p>
                </div>
            </div>

            <div
                className="settings-notice"
                onClick={() => setShowArchitecture(!showArchitecture)}
                role="button"
                tabIndex={0}
            >
                <div>
                    {showArchitecture && (
                        <div className="settings-detail-panel architecture-panel">
                            <div className="settings-detail-header">
                                <div>
                                    <span className="section-eyebrow">SYSTEM ARCHITECTURE</span>
                                    <h3>EnterpriseIQ processing flow</h3>
                                    <p>How your application processes documents and generates answers.</p>
                                </div>
                            </div>

                            <div className="settings-detail-list">
                                {[
                                    ['01 · Document upload', 'PDF, DOCX and TXT files'],
                                    ['02 · Text extraction', 'Extract document content'],
                                    ['03 · Chunking and embeddings', 'Prepare searchable text chunks'],
                                    ['04 · ChromaDB', 'Store and retrieve relevant information'],
                                    ['05 · Ollama', 'Generate answers using llama3.2:3b'],
                                    ['06 · AI Assistant', 'Display the generated response'],
                                ].map(([label, value]) => (
                                    <div className="settings-detail-row" key={label}>
                                        <span>{label}</span>
                                        <strong>{value}</strong>
                                    </div>
                                ))}
                            </div>
                        </div>
                    )}
                    <strong>Configuration center</strong>
                    <p>
                        Explore your AI engine, knowledge storage,
                        vector database and data processing architecture.
                    </p>
                </div>

                <span className="settings-coming-soon">SYSTEM ACTIVE</span>
            </div>

            <div className="settings-section">
                <div className="settings-section-heading">
                    <div>
                        <span className="section-eyebrow">SYSTEM OVERVIEW</span>
                        <h3>Application information</h3>
                    </div>
                </div>

                <div className="settings-grid">
                    {settingsItems.map((item) => {
                        const Icon = item.icon

                        return (
                            <button
                                type="button"
                                key={item.id}
                                className={`settings-card settings-card-button ${selectedItem?.id === item.id ? 'selected' : ''
                                    }`}
                                onClick={() => openDetails(item)}
                            >
                                <div className="settings-card-icon">
                                    <Icon size={20} />
                                </div>

                                <div className="settings-card-content">
                                    <span>{item.title}</span>
                                    <strong>{item.value}</strong>
                                    <small>{item.description}</small>
                                </div>

                                <ChevronRight size={18} className="settings-card-arrow" />
                            </button>
                        )
                    })}
                </div>
            </div>


            {selectedItem && (
                <div className="settings-detail-panel">
                    <div className="settings-detail-header">
                        <div className="settings-detail-title">
                            <div className="settings-card-icon">
                                <SelectedIcon size={21} />
                            </div>

                            <div>
                                <span className="section-eyebrow">
                                    SYSTEM COMPONENT DETAILS
                                </span>
                                <h3>{selectedItem.title}</h3>
                                <p>{selectedItem.description}</p>
                            </div>
                        </div>

                        <button
                            type="button"
                            className="settings-detail-close"
                            onClick={() => setSelectedItem(null)}
                            aria-label="Close details"
                        >
                            <X size={19} />
                        </button>
                    </div>

                    <p className="settings-detail-explanation">
                        {selectedItem.explanation}
                    </p>

                    <div className="settings-detail-list">
                        {selectedItem.details.map(([label, value]) => (
                            <div className="settings-detail-row" key={label}>
                                <span>{label}</span>
                                <strong>{value}</strong>
                            </div>
                        ))}
                    </div>
                </div>
            )}

            <div className="settings-information">
                <Info size={18} />
                <span>
                    Select any system component above to explore its role
                    in the EnterpriseIQ architecture.
                </span>
            </div>

            <div className="settings-footer">
                <CheckCircle2 size={16} />
                EnterpriseIQ · Application settings
            </div>
        </div>
    )
}
