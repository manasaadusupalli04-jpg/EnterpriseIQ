
const API_BASE_URL = 'http://127.0.0.1:8000'

async function handleResponse(response) {
    const data = await response.json()

    if (!response.ok) {
        throw new Error(
            data.detail || 'Something went wrong with the API request.'
        )
    }

    return data
}

export async function getDocuments() {
    const response = await fetch(
        `${API_BASE_URL}/api/documents/list`
    )

    return handleResponse(response)
}

export async function getSystemStats() {
    const response = await fetch(
        `${API_BASE_URL}/api/system/stats`
    )

    return handleResponse(response)
}

export async function uploadDocument(file) {
    const formData = new FormData()
    formData.append('file', file)

    const response = await fetch(
        `${API_BASE_URL}/api/documents/upload`,
        {
            method: 'POST',
            body: formData,
        }
    )

    return handleResponse(response)
}

export async function deleteDocument(filename) {
    const response = await fetch(
        `${API_BASE_URL}/api/documents/${encodeURIComponent(filename)}`,
        {
            method: 'DELETE',
        }
    )

    return handleResponse(response)
}

export async function sendChatMessage(message) {
    const response = await fetch(
        `${API_BASE_URL}/api/chat`,
        {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ message }),
        }
    )

    return handleResponse(response)
}

export async function checkBackendHealth() {
    const response = await fetch(
        `${API_BASE_URL}/health`
    )

    return handleResponse(response)
}
