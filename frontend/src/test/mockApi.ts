import { vi, type Mock } from 'vitest'

import type { AdminStats, DocumentItem, User } from '../types/api'

export interface MockContext {
  url: URL
  init: RequestInit
}

export interface MockRoute {
  method: string
  path: string | ((url: URL) => boolean)
  handler: (context: MockContext) => Response | Promise<Response>
}

export function jsonResponse(body: unknown, status = 200): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json' },
  })
}

export function noContentResponse(): Response {
  return new Response(null, { status: 204 })
}

export function fileResponse(
  content: string | ArrayBuffer,
  headers: Record<string, string>,
): Response {
  return new Response(content, { status: 200, headers })
}

export function installFetchMock(routes: MockRoute[]): Mock {
  const fetchMock = vi.fn(async (input: RequestInfo | URL, init: RequestInit = {}) => {
    const rawUrl =
      typeof input === 'string' ? input : input instanceof URL ? input.toString() : input.url
    const url = new URL(rawUrl, 'http://localhost')
    const method = (init.method ?? 'GET').toUpperCase()
    const route = routes.find((candidate) => {
      if (candidate.method !== method) {
        return false
      }
      return typeof candidate.path === 'string'
        ? candidate.path === url.pathname
        : candidate.path(url)
    })
    if (!route) {
      throw new Error(`Requête non simulée : ${method} ${url.pathname}${url.search}`)
    }
    return route.handler({ url, init })
  })
  vi.stubGlobal('fetch', fetchMock)
  return fetchMock
}

export function requestJson(init: RequestInit): Record<string, unknown> {
  if (typeof init.body !== 'string') {
    throw new Error('Corps JSON attendu.')
  }
  return JSON.parse(init.body) as Record<string, unknown>
}

export function requestHeader(init: RequestInit, name: string): string | null {
  if (init.headers instanceof Headers) {
    return init.headers.get(name)
  }
  return null
}

export function makeUser(overrides: Partial<User> = {}): User {
  return {
    id: 1,
    username: 'user_a',
    email: 'user.a@lab.test',
    role: 'USER',
    is_active: true,
    created_at: '2026-12-28T10:00:00Z',
    updated_at: '2026-12-28T10:00:00Z',
    ...overrides,
  }
}

export function makeDocument(overrides: Partial<DocumentItem> = {}): DocumentItem {
  return {
    id: 10,
    title: 'Contrat fictif',
    description: 'Description fictive',
    filename: 'contrat.txt',
    content_type: 'text/plain',
    file_size: 2048,
    owner_id: 1,
    created_at: '2026-12-28T10:00:00Z',
    updated_at: '2026-12-28T10:00:00Z',
    ...overrides,
  }
}

export function makeStats(overrides: Partial<AdminStats> = {}): AdminStats {
  return {
    total_users: 3,
    active_users: 2,
    admin_users: 1,
    total_documents: 4,
    ...overrides,
  }
}
