import type {
  AdminStats,
  DocumentCreatePayload,
  DocumentItem,
  DocumentUpdatePayload,
  LoginPayload,
  ProfileUpdatePayload,
  RegisterPayload,
  Role,
  TokenResponse,
  User,
} from '../types/api'

export const TOKEN_STORAGE_KEY = 'docsecure.access_token'
export const MAX_UPLOAD_SIZE_BYTES = 10 * 1024 * 1024
export const ALLOWED_UPLOAD_EXTENSIONS = ['.pdf', '.txt', '.png', '.jpg', '.jpeg']

export class ApiError extends Error {
  readonly status: number

  constructor(status: number, message: string) {
    super(message)
    this.name = 'ApiError'
    this.status = status
  }
}

type UnauthorizedHandler = (() => void) | null
let unauthorizedHandler: UnauthorizedHandler = null

export function setUnauthorizedHandler(handler: UnauthorizedHandler): void {
  unauthorizedHandler = handler
}

export function readStoredToken(): string | null {
  try {
    return window.localStorage.getItem(TOKEN_STORAGE_KEY)
  } catch {
    return null
  }
}

export function storeToken(token: string | null): void {
  try {
    if (token) {
      window.localStorage.setItem(TOKEN_STORAGE_KEY, token)
    } else {
      window.localStorage.removeItem(TOKEN_STORAGE_KEY)
    }
  } catch {
    // Le stockage local peut être indisponible (navigation privée stricte) :
    // la session reste alors limitée à l'onglet courant.
  }
}

function extractDetail(payload: unknown): string | null {
  if (typeof payload === 'string') {
    return payload.trim() || null
  }
  if (Array.isArray(payload)) {
    const messages = payload
      .map((item) => {
        if (item && typeof item === 'object' && 'msg' in item) {
          const value = (item as { msg?: unknown }).msg
          return typeof value === 'string' ? value : null
        }
        return typeof item === 'string' ? item : null
      })
      .filter((message): message is string => Boolean(message))
    return messages.length > 0 ? messages.join(' ; ') : null
  }
  if (payload && typeof payload === 'object' && 'detail' in payload) {
    return extractDetail((payload as { detail?: unknown }).detail)
  }
  return null
}

interface RequestOptions {
  method?: string
  token?: string | null
  body?: BodyInit | null
  isJson?: boolean
  signal?: AbortSignal
}

async function request<T>(path: string, options: RequestOptions = {}): Promise<T> {
  const { method = 'GET', token, body, isJson = false, signal } = options
  const headers = new Headers({ Accept: 'application/json' })
  if (token) {
    headers.set('Authorization', `Bearer ${token}`)
  }
  if (isJson && body !== undefined) {
    headers.set('Content-Type', 'application/json')
  }

  let response: Response
  try {
    response = await fetch(path, {
      method,
      headers,
      body: body ?? null,
      signal,
    })
  } catch {
    throw new ApiError(0, 'Impossible de joindre le serveur. Vérifiez votre connexion.')
  }

  if (response.status === 401 && token) {
    unauthorizedHandler?.()
  }

  if (response.status === 204) {
    return undefined as T
  }

  const contentType = response.headers.get('content-type') ?? ''
  const isJsonResponse = contentType.includes('application/json')
  let payload: unknown = null
  if (isJsonResponse) {
    try {
      payload = await response.json()
    } catch {
      payload = null
    }
  }

  if (!response.ok) {
    const detail = extractDetail(payload)
    const fallback =
      response.status === 403
        ? 'Accès refusé.'
        : response.status === 401
          ? 'Authentification requise ou session expirée.'
          : response.status === 404
            ? 'Ressource introuvable.'
            : response.status === 413
              ? 'Fichier trop volumineux.'
              : response.status >= 500
                ? 'Erreur interne du serveur.'
                : 'La requête a échoué.'
    throw new ApiError(response.status, detail ?? fallback)
  }

  return payload as T
}

function buildDocumentFormData(
  payload: DocumentCreatePayload | DocumentUpdatePayload,
  includeOptionalFields: boolean,
): FormData {
  const formData = new FormData()
  if (payload.title !== undefined) {
    formData.append('title', payload.title)
  } else if (!includeOptionalFields) {
    formData.append('title', '')
  }
  if (payload.description !== undefined) {
    formData.append('description', payload.description)
  }
  if (payload.file) {
    formData.append('file', payload.file)
  }
  return formData
}

export const authApi = {
  register(payload: RegisterPayload): Promise<User> {
    return request<User>('/api/auth/register', {
      method: 'POST',
      isJson: true,
      body: JSON.stringify(payload),
    })
  },

  login(payload: LoginPayload): Promise<TokenResponse> {
    return request<TokenResponse>('/api/auth/login', {
      method: 'POST',
      isJson: true,
      body: JSON.stringify(payload),
    })
  },

  logout(token: string): Promise<void> {
    return request<void>('/api/auth/logout', { method: 'POST', token })
  },

  getMe(token: string): Promise<User> {
    return request<User>('/api/auth/me', { token })
  },

  updateMe(token: string, payload: ProfileUpdatePayload): Promise<User> {
    return request<User>('/api/auth/me', {
      method: 'PATCH',
      token,
      isJson: true,
      body: JSON.stringify(payload),
    })
  },
}

export const documentsApi = {
  list(token: string): Promise<DocumentItem[]> {
    return request<DocumentItem[]>('/api/documents', { token })
  },

  search(token: string, query: string): Promise<DocumentItem[]> {
    const params = new URLSearchParams({ q: query })
    return request<DocumentItem[]>(`/api/documents/search?${params.toString()}`, { token })
  },

  get(token: string, documentId: number): Promise<DocumentItem> {
    return request<DocumentItem>(`/api/documents/${documentId}`, { token })
  },

  create(token: string, payload: DocumentCreatePayload): Promise<DocumentItem> {
    return request<DocumentItem>('/api/documents', {
      method: 'POST',
      token,
      body: buildDocumentFormData(payload, false),
    })
  },

  update(
    token: string,
    documentId: number,
    payload: DocumentUpdatePayload,
  ): Promise<DocumentItem> {
    return request<DocumentItem>(`/api/documents/${documentId}`, {
      method: 'PUT',
      token,
      body: buildDocumentFormData(payload, true),
    })
  },

  remove(token: string, documentId: number): Promise<void> {
    return request<void>(`/api/documents/${documentId}`, {
      method: 'DELETE',
      token,
    })
  },

  async download(
    token: string,
    documentId: number,
    fallbackFilename: string,
  ): Promise<{ blob: Blob; filename: string }> {
    let response: Response
    try {
      response = await fetch(`/api/documents/${documentId}/download`, {
        headers: { Authorization: `Bearer ${token}` },
      })
    } catch {
      throw new ApiError(0, 'Impossible de joindre le serveur. Vérifiez votre connexion.')
    }

    if (response.status === 401) {
      unauthorizedHandler?.()
    }

    if (!response.ok) {
      if (response.status === 403) {
        throw new ApiError(403, 'Accès refusé.')
      }
      if (response.status === 404) {
        throw new ApiError(404, 'Fichier introuvable.')
      }
      throw new ApiError(response.status, 'Téléchargement impossible.')
    }

    const disposition = response.headers.get('content-disposition') ?? ''
    const match = /filename\*?=(?:UTF-8'')?"?([^";]+)"?/i.exec(disposition)
    let filename = fallbackFilename
    if (match?.[1]) {
      try {
        filename = decodeURIComponent(match[1])
      } catch {
        filename = match[1]
      }
    }
    return { blob: await response.blob(), filename }
  },
}

export const adminApi = {
  listUsers(token: string): Promise<User[]> {
    return request<User[]>('/api/admin/users', { token })
  },

  updateRole(token: string, userId: number, role: Role): Promise<User> {
    return request<User>(`/api/admin/users/${userId}/role`, {
      method: 'PATCH',
      token,
      isJson: true,
      body: JSON.stringify({ role }),
    })
  },

  updateActivation(token: string, userId: number, isActive: boolean): Promise<User> {
    return request<User>(`/api/admin/users/${userId}/activation`, {
      method: 'PATCH',
      token,
      isJson: true,
      body: JSON.stringify({ is_active: isActive }),
    })
  },

  getStats(token: string): Promise<AdminStats> {
    return request<AdminStats>('/api/admin/stats', { token })
  },
}
