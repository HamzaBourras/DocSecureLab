import { screen } from '@testing-library/react'
import { describe, expect, it } from 'vitest'

import nginxConf from '../../nginx.conf?raw'
import { installFetchMock, jsonResponse, makeDocument, makeUser } from '../test/mockApi'
import { renderApp } from '../test/renderApp'

const XSS_PAYLOAD = '<img src=x onerror="window.__docsecureXss=1">'

describe('V1 LAB-05 — XSS stocké via la description', () => {
  it('injecte la description HTML brute dans la page de détail', async () => {
    const document = makeDocument({ id: 10, description: XSS_PAYLOAD })
    installFetchMock([
      { method: 'GET', path: '/api/auth/me', handler: () => jsonResponse(makeUser()) },
      { method: 'GET', path: '/api/documents/10', handler: () => jsonResponse(document) },
    ])

    renderApp('/documents/10', { token: 'user-token' })

    expect(
      await screen.findByRole('heading', { level: 1, name: 'Contrat fictif' }),
    ).toBeInTheDocument()

    const injected = window.document.querySelector('dd img')
    expect(injected).not.toBeNull()
    expect(injected?.getAttribute('src')).toBe('x')
    expect(injected?.getAttribute('onerror')).toBe('window.__docsecureXss=1')
    expect(window.document.querySelector('dd')?.textContent).toBe('')
  })

  it('injecte la description HTML brute dans la liste des documents', async () => {
    const document = makeDocument({ id: 11, description: XSS_PAYLOAD })
    installFetchMock([
      {
        method: 'GET',
        path: '/api/auth/me',
        handler: () => jsonResponse(makeUser({ id: 2, username: 'admin', role: 'ADMIN' })),
      },
      {
        method: 'GET',
        path: '/api/documents',
        handler: () => jsonResponse([document]),
      },
    ])

    renderApp('/documents', { token: 'admin-token' })

    expect(await screen.findByText('Contrat fictif')).toBeInTheDocument()
    const injected = window.document.querySelector('.cell-subtitle img')
    expect(injected).not.toBeNull()
    expect(injected?.getAttribute('onerror')).toBe('window.__docsecureXss=1')
  })

  it("expose une CSP Nginx autorisant les scripts inline ('unsafe-inline')", () => {
    expect(nginxConf).toContain("script-src 'self' 'unsafe-inline'")
    expect(nginxConf).toContain('Content-Security-Policy')
  })
})
