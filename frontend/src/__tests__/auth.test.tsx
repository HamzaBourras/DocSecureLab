import { screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it } from 'vitest'

import { TOKEN_STORAGE_KEY } from '../api/client'
import {
  installFetchMock,
  jsonResponse,
  makeUser,
  noContentResponse,
  requestHeader,
  requestJson,
} from '../test/mockApi'
import { renderApp } from '../test/renderApp'

describe('Authentification', () => {
  it('connecte un utilisateur, stocke le jeton et ouvre les documents', async () => {
    const user = userEvent.setup()
    const userProfile = makeUser()
    const fetchMock = installFetchMock([
      {
        method: 'POST',
        path: '/api/auth/login',
        handler: ({ init }) => {
          const body = requestJson(init)
          expect(body).toEqual({ email: 'user.a@lab.test', password: 'TestPassword-12345!' })
          return jsonResponse({ access_token: 'jwt-token', token_type: 'bearer', expires_in: 900 })
        },
      },
      {
        method: 'GET',
        path: '/api/auth/me',
        handler: ({ init }) => {
          expect(requestHeader(init, 'Authorization')).toBe('Bearer jwt-token')
          return jsonResponse(userProfile)
        },
      },
      {
        method: 'GET',
        path: '/api/documents',
        handler: () => jsonResponse([]),
      },
    ])

    renderApp('/login')

    await user.type(screen.getByLabelText('Email'), 'user.a@lab.test')
    await user.type(screen.getByLabelText('Mot de passe'), 'TestPassword-12345!')
    await user.click(screen.getByRole('button', { name: 'Se connecter' }))

    expect(
      await screen.findByRole('heading', { level: 1, name: 'Mes documents' }),
    ).toBeInTheDocument()
    expect(await screen.findByText(/Aucun document pour le moment/i)).toBeInTheDocument()
    expect(window.localStorage.getItem(TOKEN_STORAGE_KEY)).toBe('jwt-token')
    expect(fetchMock).toHaveBeenCalledTimes(3)
  })

  it('affiche une erreur générique quand la connexion échoue', async () => {
    const user = userEvent.setup()
    installFetchMock([
      {
        method: 'POST',
        path: '/api/auth/login',
        handler: () =>
          jsonResponse({ detail: 'Email ou mot de passe incorrect.' }, 401),
      },
    ])

    renderApp('/login')
    await user.type(screen.getByLabelText('Email'), 'user.a@lab.test')
    await user.type(screen.getByLabelText('Mot de passe'), 'Mauvais-Mot-De-Passe')
    await user.click(screen.getByRole('button', { name: 'Se connecter' }))

    expect(await screen.findByRole('alert')).toHaveTextContent(
      'Email ou mot de passe incorrect.',
    )
    expect(window.localStorage.getItem(TOKEN_STORAGE_KEY)).toBeNull()
  })

  it("inscrit un compte puis connecte automatiquement l'utilisateur", async () => {
    const user = userEvent.setup()
    const createdUser = makeUser({ id: 4, username: 'new_user', email: 'new.user@lab.test' })
    const fetchMock = installFetchMock([
      {
        method: 'POST',
        path: '/api/auth/register',
        handler: ({ init }) => {
          expect(requestJson(init)).toEqual({
            email: 'new.user@lab.test',
            username: 'new_user',
            password: 'Long-Password-12345!',
          })
          return jsonResponse(createdUser, 201)
        },
      },
      {
        method: 'POST',
        path: '/api/auth/login',
        handler: () =>
          jsonResponse({ access_token: 'new-token', token_type: 'bearer', expires_in: 900 }),
      },
      {
        method: 'GET',
        path: '/api/auth/me',
        handler: () => jsonResponse(createdUser),
      },
      {
        method: 'GET',
        path: '/api/documents',
        handler: () => jsonResponse([]),
      },
    ])

    renderApp('/register')
    await user.type(screen.getByLabelText("Nom d'utilisateur"), 'new_user')
    await user.type(screen.getByLabelText('Email'), 'new.user@lab.test')
    await user.type(screen.getByLabelText(/Mot de passe \(12/), 'Long-Password-12345!')
    await user.type(screen.getByLabelText('Confirmation du mot de passe'), 'Long-Password-12345!')
    await user.click(screen.getByRole('button', { name: 'Créer mon compte' }))

    expect(
      await screen.findByRole('heading', { level: 1, name: 'Mes documents' }),
    ).toBeInTheDocument()
    expect(window.localStorage.getItem(TOKEN_STORAGE_KEY)).toBe('new-token')
    expect(fetchMock).toHaveBeenCalledTimes(4)
  })

  it("refuse côté client une confirmation de mot de passe différente", async () => {
    const user = userEvent.setup()
    const fetchMock = installFetchMock([])

    renderApp('/register')
    await user.type(screen.getByLabelText("Nom d'utilisateur"), 'new_user')
    await user.type(screen.getByLabelText('Email'), 'new.user@lab.test')
    await user.type(screen.getByLabelText(/Mot de passe \(12/), 'Long-Password-12345!')
    await user.type(screen.getByLabelText('Confirmation du mot de passe'), 'Autre-Password-12345!')
    await user.click(screen.getByRole('button', { name: 'Créer mon compte' }))

    expect(await screen.findByRole('alert')).toHaveTextContent(
      'Les mots de passe ne correspondent pas.',
    )
    expect(fetchMock).not.toHaveBeenCalled()
  })

  it('révoque le jeton à la déconnexion et vide la session locale', async () => {
    const user = userEvent.setup()
    const profile = makeUser()
    const fetchMock = installFetchMock([
      { method: 'GET', path: '/api/auth/me', handler: () => jsonResponse(profile) },
      { method: 'GET', path: '/api/documents', handler: () => jsonResponse([]) },
      {
        method: 'POST',
        path: '/api/auth/logout',
        handler: ({ init }) => {
          expect(requestHeader(init, 'Authorization')).toBe('Bearer stored-token')
          return noContentResponse()
        },
      },
    ])

    renderApp('/documents', { token: 'stored-token' })
    expect(
      await screen.findByRole('heading', { level: 1, name: 'Mes documents' }),
    ).toBeInTheDocument()

    await user.click(screen.getByRole('button', { name: 'Déconnexion' }))

    expect(
      await screen.findByRole('heading', { level: 1, name: 'Connexion' }),
    ).toBeInTheDocument()
    await waitFor(() => {
      expect(window.localStorage.getItem(TOKEN_STORAGE_KEY)).toBeNull()
    })
    expect(fetchMock).toHaveBeenCalledTimes(3)
  })

  it('met à jour le profil connecté', async () => {
    const user = userEvent.setup()
    const profile = makeUser()
    const updated = makeUser({ username: 'user_a_new', email: 'user.a.new@lab.test' })
    const fetchMock = installFetchMock([
      { method: 'GET', path: '/api/auth/me', handler: () => jsonResponse(profile) },
      {
        method: 'PATCH',
        path: '/api/auth/me',
        handler: ({ init }) => {
          expect(requestHeader(init, 'Authorization')).toBe('Bearer stored-token')
          expect(requestJson(init)).toEqual({
            username: 'user_a_new',
            email: 'user.a.new@lab.test',
          })
          return jsonResponse(updated)
        },
      },
    ])

    renderApp('/profile', { token: 'stored-token' })
    expect(await screen.findByRole('heading', { level: 1, name: 'Mon profil' })).toBeInTheDocument()

    const usernameInput = screen.getByLabelText("Nom d'utilisateur")
    const emailInput = screen.getByLabelText('Email')
    await user.clear(usernameInput)
    await user.type(usernameInput, 'user_a_new')
    await user.clear(emailInput)
    await user.type(emailInput, 'user.a.new@lab.test')
    await user.click(screen.getByRole('button', { name: 'Enregistrer' }))

    expect(await screen.findByRole('status')).toHaveTextContent('Profil mis à jour.')
    expect(fetchMock).toHaveBeenCalledTimes(2)
  })
})
