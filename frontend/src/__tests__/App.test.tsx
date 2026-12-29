import { screen } from '@testing-library/react'
import { describe, expect, it } from 'vitest'

import { renderApp } from '../test/renderApp'

describe('App', () => {
  it("affiche le titre de la page d'accueil", () => {
    renderApp('/')

    expect(
      screen.getByRole('heading', {
        level: 1,
        name: /gestion sécurisée de documents confidentiels/i,
      }),
    ).toBeInTheDocument()
    expect(screen.getByRole('link', { name: 'Se connecter' })).toHaveAttribute('href', '/login')
  })

  it('redirige un visiteur non authentifié vers la page de connexion', async () => {
    renderApp('/documents')

    expect(
      await screen.findByRole('heading', { level: 1, name: 'Connexion' }),
    ).toBeInTheDocument()
  })

  it("affiche une page 404 pour une route inconnue", () => {
    renderApp('/inconnue')

    expect(screen.getByRole('heading', { level: 1, name: 'Page introuvable' })).toBeInTheDocument()
  })
})
