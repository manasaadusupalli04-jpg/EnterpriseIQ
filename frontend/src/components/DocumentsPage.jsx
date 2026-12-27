
import { useRef, useState } from 'react'
import {
    Upload,
    FileText,
    Trash2,
    Search,
    RefreshCw,
    ShieldCheck,
    FolderOpen,
    AlertCircle,
    CheckCircle2,
    X,
} from 'lucide-react'

import { uploadDocument, deleteDocument } from '../api'

export default function DocumentsPage({
    documents,
    totalDocuments,
    loading,
    error,
    refreshDocuments,
}) {
    const fileInputRef = useRef(null)

    const [search, setSearch] = useState('')
    const [uploading, setUploading] = useState(false)
    const [uploadMessage, setUploadMessage] = useState('')
    const [uploadError, setUploadError] = useState('')
    const [deletingFile, setDeletingFile] = useState('')
    const [dragActive, setDragActive] = useState(false)

    const filteredDocuments = documents.filter((doc) =>
        doc.filename.toLowerCase().includes(search.toLowerCase())
    )

    async function handleUpload(file) {
        if (!file) return

        const allowedExtensions = ['.pdf', '.docx', '.txt']
        const extension = file.name.substring(file.name.lastIndexOf('.')).toLowerCase()

        if (!allowedExtensions.includes(extension)) {
            setUploadError('Only PDF, DOCX and TXT files are supported.')
            return
        }

        if (file.size > 20 * 1024 * 1024) {
            setUploadError('File size must not exceed 20 MB.')
            return
        }

        setUploading(true)
        setUploadError('')
        setUploadMessage('')

        try {
            await uploadDocument(file)
            setUploadMessage(`${file.name} uploaded and indexed successfully.`)
            await refreshDocuments()
        } catch (err) {
            setUploadError(err.message || 'Upload failed.')
        } finally {
            setUploading(false)
            if (fileInputRef.current) {
                fileInputRef.current.value = ''
            }
        }
    }

    async function handleDelete(filename) {
        const confirmed = window.confirm(
            `Are you sure you want to delete ${filename}?`
        )

        if (!confirmed) return

        setDeletingFile(filename)
        setUploadError('')
        setUploadMessage('')

        try {
            await deleteDocument(filename)
            setUploadMessage(`${filename} deleted successfully.`)
            await refreshDocuments()
        } catch (err) {
            setUploadError(err.message || 'Unable to delete document.')
        } finally {
            setDeletingFile('')
        }
    }

    return (
        <div className="documents-page">
            <div className="documents-page-header">
                <div>
                    <div className="eyebrow">
                        <span className="eyebrow-line" />
                        KNOWLEDGE MANAGEMENT
                    </div>

                    <h2>Document <span>library.</span></h2>

                    <p>Upload, organize and manage your enterprise knowledge.</p>
                </div>

                <button
                    className="primary-button"
                    onClick={() => fileInputRef.current?.click()}
                    disabled={uploading}
                >
                    <Upload size={17} />
                    {uploading ? 'Uploading...' : 'Upload document'}
                </button>

                <input
                    ref={fileInputRef}
                    type="file"
                    accept=".pdf,.docx,.txt"
                    hidden
                    onChange={(event) => handleUpload(event.target.files?.[0])}
                />
            </div>

            <div className="documents-summary">
                <div className="documents-summary-icon">
                    <FolderOpen size={22} />
                </div>

                <div>
                    <strong>{totalDocuments} documents</strong>
                    <span>Stored in your local knowledge base</span>
                </div>

                <button
                    className="icon-button"
                    onClick={refreshDocuments}
                    disabled={loading}
                    title="Refresh documents"
                >
                    <RefreshCw size={17} />
                </button>
            </div>

            <div
                className={`upload-zone ${dragActive ? 'drag-active' : ''}`}
                onDragOver={(event) => {
                    event.preventDefault()
                    setDragActive(true)
                }}
                onDragLeave={() => setDragActive(false)}
                onDrop={(event) => {
                    event.preventDefault()
                    setDragActive(false)
                    handleUpload(event.dataTransfer.files?.[0])
                }}
                onClick={() => fileInputRef.current?.click()}
            >
                <div className="upload-zone-icon">
                    <Upload size={24} />
                </div>

                <h3>Drop your documents here</h3>
                <p>or <span>browse files</span> from your computer</p>
                <small>PDF, DOCX or TXT · Maximum file size 20 MB</small>
            </div>

            {uploadMessage && (
                <div className="document-message success-message">
                    <CheckCircle2 size={17} />
                    {uploadMessage}
                    <button onClick={() => setUploadMessage('')}>
                        <X size={15} />
                    </button>
                </div>
            )}

            {(uploadError || error) && (
                <div className="document-message error-message">
                    <AlertCircle size={17} />
                    {uploadError || error}
                    <button onClick={() => setUploadError('')}>
                        <X size={15} />
                    </button>
                </div>
            )}

            <div className="documents-library-panel">
                <div className="documents-library-heading">
                    <div>
                        <div className="section-eyebrow">YOUR FILES</div>
                        <h3>All documents</h3>
                    </div>

                    <div className="document-search">
                        <Search size={17} />
                        <input
                            type="text"
                            placeholder="Search documents..."
                            value={search}
                            onChange={(event) => setSearch(event.target.value)}
                        />
                    </div>
                </div>

                {loading ? (
                    <div className="documents-empty">Loading your documents...</div>
                ) : filteredDocuments.length === 0 ? (
                    <div className="documents-empty">
                        <FolderOpen size={28} />
                        <strong>No documents found</strong>
                        <span>
                            {search
                                ? 'Try a different search term.'
                                : 'Upload your first document to get started.'}
                        </span>
                    </div>
                ) : (
                    <div className="documents-table">
                        {filteredDocuments.map((doc) => (
                            <div className="managed-document-row" key={doc.filename}>
                                <div className="file-icon">
                                    <FileText size={19} />
                                </div>

                                <div className="managed-document-info">
                                    <strong>{doc.filename}</strong>
                                    <span>
                                        {doc.file_type?.replace('.', '').toUpperCase() || 'FILE'}
                                        {' · '}
                                        {(doc.size_bytes / 1024).toFixed(1)} KB
                                    </span>
                                </div>

                                <div className="document-status">
                                    <span className="status-dot" />
                                    Indexed
                                </div>

                                <button
                                    className="row-more"
                                    title="Delete document"
                                    disabled={deletingFile === doc.filename}
                                    onClick={() => handleDelete(doc.filename)}
                                >
                                    {deletingFile === doc.filename
                                        ? <RefreshCw size={17} />
                                        : <Trash2 size={17} />}
                                </button>
                            </div>
                        ))}
                    </div>
                )}
            </div>

            <div className="documents-security-note">
                <ShieldCheck size={17} />
                Your documents are processed and stored locally in your environment.
            </div>
        </div>
    )
}
