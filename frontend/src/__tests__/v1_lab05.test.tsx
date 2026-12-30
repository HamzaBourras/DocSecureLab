import { screen } from '@testing-library/react'
import { describe, expect, it } from 'vitest'

import nginxConf from '../../nginx.conf?raw'
import { installFetchMock, jsonResponse, makeDocument, makeUser } from '../test/mockApi'
import { renderApp } from '../test/renderApp'

const XSS_PAYLOAD = '<img src=x onerror="window.__docsecureXss=1">'

describe('V2 LAB-05 — rendu sûr de la description', () => {
  it('affiche la description comme texte dans la page de détail', async () => {
    const document = makeDocument({ id: 10, description: XSS_PAYLOAD })
    installFetchMock([
      { method: 'GET', path: '/api/auth/me', handler: () => jsonResponse(makeUser()) },
      { method: 'GET', path: '/api/documents/10', handler: () => jsonResponse(document) },
    ])

    renderApp('/documents/10', { token: 'user-token' })

    expect(
      await screen.findByRole('heading', { level: 1, name: 'Contrat fictif' }),
    ).toBeInTheDocument()

    expect(window.document.querySelector('dd img')).toBeNull()
    expect(window.document.querySelector('dd')?.textContent).toBe(XSS_PAYLOAD)
  })

  it('affiche la description comme texte dans la liste des documents', async () => {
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
    expect(window.document.querySelector('.cell-subtitle img')).toBeNull()
    expect(window.document.querySelector('.cell-subtitle')?.textContent).toBe(XSS_PAYLOAD)
  })

  it('expose une CSP Nginx sans scripts inline', () => {
    expect(nginxConf).toContain("script-src 'self'")
    expect(nginxConf).not.toContain("script-src 'self' 'unsafe-inline'")
    expect(nginxConf).toContain('Content-Security-Policy')
  })
})
