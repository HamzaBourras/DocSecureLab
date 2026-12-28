import { screen, waitFor, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it, vi } from 'vitest'

import {
  installFetchMock,
  jsonResponse,
  makeStats,
  makeUser,
  requestHeader,
  requestJson,
} from '../test/mockApi'
import { renderApp } from '../test/renderApp'

describe('Administration', () => {
  it('refuse la page administration à un utilisateur non ADMIN', async () => {
    const fetchMock = installFetchMock([
      { method: 'GET', path: '/api/auth/me', handler: () => jsonResponse(makeUser()) },
    ])

    renderApp('/admin', { token: 'user-token' })

    expect(
      await screen.findByRole('heading', { level: 1, name: 'Accès refusé' }),
    ).toBeInTheDocument()
    expect(fetchMock).toHaveBeenCalledTimes(1)
  })

  it("affiche statistiques et utilisateurs, protège le compte courant et applique les mises à jour", async () => {
    const user = userEvent.setup()
    const token = 'admin-token'
    const admin = makeUser({ id: 2, username: 'admin', email: 'admin@lab.test', role: 'ADMIN' })
    const target = makeUser({ id: 1, username: 'user_a', email: 'user.a@lab.test', role: 'USER' })
    const promoted = { ...target, role: 'ADMIN' as const }
    const deactivated = { ...promoted, is_active: false }
    let statsCalls = 0
    const confirmSpy = vi.spyOn(window, 'confirm').mockReturnValue(true)

    const fetchMock = installFetchMock([
      { method: 'GET', path: '/api/auth/me', handler: () => jsonResponse(admin) },
      {
        method: 'GET',
        path: '/api/admin/users',
        handler: ({ init }) => {
          expect(requestHeader(init, 'Authorization')).toBe(`Bearer ${token}`)
          return jsonResponse([target, admin])
        },
      },
      {
        method: 'GET',
        path: '/api/admin/stats',
        handler: () => {
          statsCalls += 1
          return jsonResponse(
            makeStats(statsCalls === 1 ? {} : { active_users: 1, admin_users: 2 }),
          )
        },
      },
      {
        method: 'PATCH',
        path: '/api/admin/users/1/role',
        handler: ({ init }) => {
          expect(requestHeader(init, 'Authorization')).toBe(`Bearer ${token}`)
          expect(requestJson(init)).toEqual({ role: 'ADMIN' })
          return jsonResponse(promoted)
        },
      },
      {
        method: 'PATCH',
        path: '/api/admin/users/1/activation',
        handler: ({ init }) => {
          expect(requestJson(init)).toEqual({ is_active: false })
          return jsonResponse(deactivated)
        },
      },
    ])

    renderApp('/admin', { token })

    expect(
      await screen.findByRole('heading', { level: 1, name: 'Tableau de bord' }),
    ).toBeInTheDocument()
    expect(screen.getByRole('heading', { level: 2, name: 'Utilisateurs' })).toBeInTheDocument()
    expect(await screen.findByText('Comptes actifs')).toBeInTheDocument()

    // Le compte courant ne propose pas d'action de rôle ou d'activation.
    const adminRow = screen.getByText('admin@lab.test').closest('tr')
    expect(adminRow).not.toBeNull()
    expect(within(adminRow as HTMLElement).getByText('Protection : compte courant')).toBeInTheDocument()
    expect(
      within(adminRow as HTMLElement).queryByRole('button', { name: 'Passer USER' }),
    ).not.toBeInTheDocument()

    const targetRow = screen.getByText('user.a@lab.test').closest('tr')
    expect(targetRow).not.toBeNull()
    await user.click(within(targetRow as HTMLElement).getByRole('button', { name: 'Passer ADMIN' }))

    expect(await screen.findByText('Rôle de user_a modifié en ADMIN.')).toBeInTheDocument()
    await waitFor(() => {
      expect(
        within(targetRow as HTMLElement).getByRole('button', { name: 'Passer USER' }),
      ).toBeInTheDocument()
    })

    await user.click(within(targetRow as HTMLElement).getByRole('button', { name: 'Désactiver' }))

    expect(await screen.findByText('Compte de user_a désactivé.')).toBeInTheDocument()
    expect(confirmSpy).toHaveBeenCalledTimes(2)
    expect(statsCalls).toBe(3)
    expect(fetchMock).toHaveBeenCalledTimes(7)
    expect(within(targetRow as HTMLElement).getByText('Désactivé')).toBeInTheDocument()
  })
})
