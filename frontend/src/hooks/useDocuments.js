
import { useState, useEffect, useCallback } from 'react'
import { getDocuments } from '../api'

export function useDocuments() {
    const [documents, setDocuments] = useState([])
    const [totalDocuments, setTotalDocuments] = useState(0)
    const [loading, setLoading] = useState(true)
    const [error, setError] = useState('')

    const refreshDocuments = useCallback(async () => {
        try {
            setError('')
            const data = await getDocuments()
            setDocuments(data.documents || [])
            setTotalDocuments(data.total_documents || 0)
        } catch (err) {
            setError(err.message || 'Unable to load documents.')
        } finally {
            setLoading(false)
        }
    }, [])

    useEffect(() => {
        refreshDocuments()
    }, [refreshDocuments])

    return {
        documents,
        totalDocuments,
        loading,
        error,
        refreshDocuments,
    }
}
