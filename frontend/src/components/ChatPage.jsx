import { useState, useRef, useEffect } from 'react'
import {
    Sparkles,
    Send,
    User,
    Bot,
    FileText,
    Plus,
    MessageSquare,
    LoaderCircle,
    AlertCircle,
    ShieldCheck,
} from 'lucide-react'

import { sendChatMessage } from '../api'

function ChatPage() {
    const [messages, setMessages] = useState([])
    const [input, setInput] = useState('')
    const [loading, setLoading] = useState(false)
    const [error, setError] = useState('')

    const messagesEndRef = useRef(null)

    useEffect(() => {
        messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
    }, [messages, loading])

    async function handleSend(text = input) {
        const question = text.trim()

        if (!question || loading) return

        setInput('')
        setError('')
        setMessages(previous => [
            ...previous,
            { role: 'user', content: question },
        ])

        setLoading(true)

        try {
            const result = await sendChatMessage(question)

            setMessages(previous => [
                ...previous,
                {
                    role: 'assistant',
                    content: result.response || 'No response received.',
                    sources: result.sources || [],
                    model: result.model || 'Local AI',
                },
            ])
        } catch (err) {
            setError(err.message || 'Unable to connect to the AI assistant.')
        } finally {
            setLoading(false)
        }
    }

    function handleNewChat() {
        setMessages([])
        setInput('')
        setError('')
    }

    const suggestions = [
        'What is the company remote work policy?',
        'Summarize the employee handbook.',
        'What are the IT security guidelines?',
        'Explain the customer support policy.',
    ]

    return (
        <div className="chat-page">
            <div className="chat-heading">
                <div>
                    <div className="eyebrow">
                        <span className="eyebrow-line" />
                        INTELLIGENCE ENGINE
                    </div>
                    <h2>AI Assistant<span>.</span></h2>
                    <p>Ask questions. Discover knowledge. Get answers from your documents.</p>
                </div>

                <button className="text-button" onClick={handleNewChat}>
                    <Plus size={16} />
                    New conversation
                </button>
            </div>

            <div className="chat-workspace">
                <div className="chat-toolbar">
                    <div className="chat-toolbar-title">
                        <div className="ai-icon"><Sparkles size={18} /></div>
                        <div>
                            <strong>EnterpriseIQ Assistant</strong>
                            <span><i className="status-dot" /> Llama 3.2 · Running locally</span>
                        </div>
                    </div>
                    <span className="model-tag">PRIVATE AI</span>
                </div>

                <div className="chat-messages">
                    {messages.length === 0 ? (
                        <div className="chat-welcome">
                            <div className="chat-welcome-icon">
                                <Sparkles size={28} />
                            </div>
                            <h3>Your knowledge, <span>one question away.</span></h3>
                            <p>
                                I'm connected to your enterprise knowledge base.
                                Ask me anything about your uploaded documents.
                            </p>

                            <div className="suggestion-grid">
                                {suggestions.map((suggestion, index) => (
                                    <button
                                        key={index}
                                        className="suggestion-card"
                                        onClick={() => handleSend(suggestion)}
                                        disabled={loading}
                                    >
                                        <MessageSquare size={16} />
                                        <span>{suggestion}</span>
                                    </button>
                                ))}
                            </div>
                        </div>
                    ) : (
                        <div className="message-list">
                            {messages.map((message, index) => (
                                <div className={`chat-message ${message.role}`} key={index}>
                                    <div className="message-avatar">
                                        {message.role === 'user'
                                            ? <User size={17} />
                                            : <Bot size={18} />}
                                    </div>

                                    <div className="message-body">
                                        <div className="message-author">
                                            {message.role === 'user' ? 'You' : 'EnterpriseIQ Assistant'}
                                        </div>

                                        <div className="message-content">
                                            {message.content}
                                        </div>

                                        {message.sources?.length > 0 && (
                                            <div className="message-sources">
                                                <div className="sources-heading">
                                                    <FileText size={14} />
                                                    SOURCES
                                                </div>

                                                {message.sources.map((source, sourceIndex) => (
                                                    <div className="source-item" key={sourceIndex}>
                                                        <FileText size={14} />
                                                        {source}
                                                    </div>
                                                ))}
                                            </div>
                                        )}
                                    </div>
                                </div>
                            ))}
                        </div>
                    )}

                    {loading && (
                        <div className="chat-message assistant">
                            <div className="message-avatar"><Bot size={18} /></div>
                            <div className="message-body">
                                <div className="message-author">EnterpriseIQ Assistant</div>
                                <div className="typing-indicator">
                                    <LoaderCircle size={16} />
                                    Searching your knowledge base...
                                </div>
                            </div>
                        </div>
                    )}

                    {error && (
                        <div className="chat-error">
                            <AlertCircle size={17} />
                            {error}
                        </div>
                    )}

                    <div ref={messagesEndRef} />
                </div>

                <div className="chat-input-area">
                    <form
                        className="chat-input-form"
                        onSubmit={event => {
                            event.preventDefault()
                            handleSend()
                        }}
                    >
                        <textarea
                            value={input}
                            onChange={event => setInput(event.target.value)}
                            onKeyDown={event => {
                                if (event.key === 'Enter' && !event.shiftKey) {
                                    event.preventDefault()
                                    handleSend()
                                }
                            }}
                            placeholder="Ask anything about your enterprise documents..."
                            rows={2}
                            disabled={loading}
                        />

                        <button
                            type="submit"
                            className="chat-send-button"
                            disabled={!input.trim() || loading}
                        >
                            {loading
                                ? <LoaderCircle size={18} />
                                : <Send size={18} />}
                        </button>
                    </form>

                    <div className="chat-input-footer">
                        <span><ShieldCheck size={13} /> Your conversations stay local.</span>
                        <span>ENTERPRISEIQ · POWERED BY OLLAMA</span>
                    </div>
                </div>
            </div>
        </div>
    )
}

export default ChatPage
