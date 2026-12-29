import { fireEvent, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, describe, expect, it, vi } from 'vitest'

import {
  fileResponse,
  installFetchMock,
  jsonResponse,
  makeDocument,
  makeUser,
  noContentResponse,
  requestHeader,
} from '../test/mockApi'
import { renderApp } from '../test/renderApp'

const originalCreateObjectURL = Object.getOwnPropertyDescriptor(URL, 'createObjectURL')
const originalRevokeObjectURL = Object.getOwnPropertyDescriptor(URL, 'revokeObjectURL')

function restoreUrlMethod(
  name: 'createObjectURL' | 'revokeObjectURL',
  descriptor: PropertyDescriptor | undefined,
): void {
  if (descriptor) {
    Object.defineProperty(URL, name, descriptor)
  } else {
    Reflect.deleteProperty(URL, name)
  }
}

afterEach(() => {
  restoreUrlMethod('createObjectURL', originalCreateObjectURL)
  restoreUrlMethod('revokeObjectURL', originalRevokeObjectURL)
})

function getFormData(fetchMock: ReturnType<typeof installFetchMock>, method: string): FormData {
  const call = fetchMock.mock.calls.find(
    ([, init]) => ((init as RequestInit | undefined)?.method ?? 'GET') === method,
  )
  if (!call) {
    throw new Error(`Aucun appel ${method}`)
  }
  const body = (call[1] as RequestInit).body
  if (!(body instanceof FormData)) {
    throw new Error('Corps FormData attendu')
  }
  return body
}

describe('Documents', () => {
  it("liste les documents et effectue une recherche authentifiée", async () => {
    const user = userEvent.setup()
    const token = 'user-token'
    const ownDocument = makeDocument({ id: 10, title: 'Contrat fictif' })
    const searchDocument = makeDocument({ id: 11, title: 'Contrat alpha' })
    installFetchMock([
      { method: 'GET', path: '/api/auth/me', handler: () => jsonResponse(makeUser()) },
      {
        method: 'GET',
        path: '/api/documents',
        handler: () => jsonResponse([ownDocument]),
      },
      {
        method: 'GET',
        path: '/api/documents/search',
        handler: ({ url, init }) => {
          expect(url.searchParams.get('q')).toBe('contrat')
          expect(requestHeader(init, 'Authorization')).toBe(`Bearer ${token}`)
          return jsonResponse([searchDocument])
        },
      },
    ])

    renderApp('/documents', { token })

    expect(await screen.findByText('Contrat fictif')).toBeInTheDocument()
    await user.type(screen.getByLabelText('Rechercher un document'), 'contrat')
    await user.click(screen.getByRole('button', { name: 'Rechercher' }))

    expect(await screen.findByText('Contrat alpha')).toBeInTheDocument()
    expect(screen.queryByText('Contrat fictif')).not.toBeInTheDocument()
    expect(screen.getByText(/1 résultat\(s\) pour « contrat »/)).toBeInTheDocument()
  })

  it('crée un document avec fichier puis le supprime après confirmation', async () => {
    const user = userEvent.setup()
    const token = 'user-token'
    const created = makeDocument({
      id: 21,
      title: 'Nouveau document',
      description: 'Description du nouveau document',
      filename: 'note.txt',
    })
    const confirmSpy = vi.spyOn(window, 'confirm').mockReturnValue(true)
    let listCalls = 0
    const fetchMock = installFetchMock([
      { method: 'GET', path: '/api/auth/me', handler: () => jsonResponse(makeUser()) },
      {
        method: 'GET',
        path: '/api/documents',
        handler: () => {
          listCalls += 1
          return jsonResponse(listCalls === 1 ? [] : [created])
        },
      },
      {
        method: 'POST',
        path: '/api/documents',
        handler: ({ init }) => {
          expect(requestHeader(init, 'Authorization')).toBe(`Bearer ${token}`)
          return jsonResponse(created, 201)
        },
      },
      {
        method: 'DELETE',
        path: '/api/documents/21',
        handler: () => noContentResponse(),
      },
    ])

    renderApp('/documents', { token })
    expect(await screen.findByText(/Aucun document pour le moment/i)).toBeInTheDocument()

    await user.type(screen.getByLabelText('Titre'), 'Nouveau document')
    await user.type(screen.getByLabelText(/Description/), 'Description du nouveau document')
    const file = new File(['Contenu fictif'], 'note.txt', { type: 'text/plain' })
    await user.upload(screen.getByLabelText('Fichier'), file)
    await user.click(screen.getByRole('button', { name: 'Créer le document' }))

    expect(await screen.findByText('Nouveau document')).toBeInTheDocument()
    const formData = getFormData(fetchMock, 'POST')
    expect(formData.get('title')).toBe('Nouveau document')
    expect(formData.get('description')).toBe('Description du nouveau document')
    const uploaded = formData.get('file')
    expect(uploaded).toBeInstanceOf(File)
    expect((uploaded as File).name).toBe('note.txt')

    await user.click(screen.getByRole('button', { name: 'Supprimer' }))
    expect(confirmSpy).toHaveBeenCalledTimes(1)
    await waitFor(() => {
      expect(screen.queryByText('Nouveau document')).not.toBeInTheDocument()
    })
    expect(screen.getByText('Document supprimé.')).toBeInTheDocument()
  })

  it('refuse côté client un format de fichier non autorisé', async () => {
    const user = userEvent.setup()
    const fetchMock = installFetchMock([
      { method: 'GET', path: '/api/auth/me', handler: () => jsonResponse(makeUser()) },
      { method: 'GET', path: '/api/documents', handler: () => jsonResponse([]) },
    ])

    renderApp('/documents', { token: 'user-token' })
    await screen.findByText(/Aucun document pour le moment/i)

    await user.type(screen.getByLabelText('Titre'), 'Programme')
    const forbidden = new File(['MZ-fake'], 'script.exe', {
      type: 'application/octet-stream',
    })
    fireEvent.change(screen.getByLabelText('Fichier'), { target: { files: [forbidden] } })
    await user.click(screen.getByRole('button', { name: 'Créer le document' }))

    expect(await screen.findByRole('alert')).toHaveTextContent('Format non autorisé')
    expect(fetchMock).toHaveBeenCalledTimes(2)
  })

  it('affiche le détail, remplace le fichier, télécharge et supprime pour le propriétaire', async () => {
    const user = userEvent.setup()
    const token = 'owner-token'
    const original = makeDocument({ id: 10, title: 'Titre initial' })
    const updated = makeDocument({
      id: 10,
      title: 'Titre modifié',
      description: 'Description modifiée',
      filename: 'image.png',
      content_type: 'image/png',
    })
    const fetchMock = installFetchMock([
      { method: 'GET', path: '/api/auth/me', handler: () => jsonResponse(makeUser()) },
      { method: 'GET', path: '/api/documents/10', handler: () => jsonResponse(original) },
      {
        method: 'PUT',
        path: '/api/documents/10',
        handler: ({ init }) => {
          expect(requestHeader(init, 'Authorization')).toBe(`Bearer ${token}`)
          return jsonResponse(updated)
        },
      },
      {
        method: 'GET',
        path: '/api/documents/10/download',
        handler: () =>
          fileResponse('Contenu telechargeable', {
            'Content-Type': 'text/plain',
            'Content-Disposition': 'attachment; filename="contrat.txt"',
          }),
      },
      {
        method: 'DELETE',
        path: '/api/documents/10',
        handler: () => noContentResponse(),
      },
      { method: 'GET', path: '/api/documents', handler: () => jsonResponse([]) },
    ])

    const createObjectUrl = vi.fn(() => 'blob:fake-url')
    const revokeObjectUrl = vi.fn()
    Object.defineProperty(URL, 'createObjectURL', { value: createObjectUrl, configurable: true })
    Object.defineProperty(URL, 'revokeObjectURL', { value: revokeObjectUrl, configurable: true })
    const anchorClick = vi
      .spyOn(HTMLAnchorElement.prototype, 'click')
      .mockImplementation(() => undefined)
    vi.spyOn(window, 'confirm').mockReturnValue(true)

    renderApp('/documents/10', { token })
    expect(
      await screen.findByRole('heading', { level: 1, name: 'Titre initial' }),
    ).toBeInTheDocument()

    const titleInput = screen.getByLabelText('Titre')
    const descriptionInput = screen.getByLabelText('Description')
    await user.clear(titleInput)
    await user.type(titleInput, 'Titre modifié')
    await user.clear(descriptionInput)
    await user.type(descriptionInput, 'Description modifiée')
    const replacement = new File(['\x89PNG\r\n\x1a\nfake'], 'image.png', { type: 'image/png' })
    await user.upload(screen.getByLabelText(/Remplacer le fichier/), replacement)
    await user.click(screen.getByRole('button', { name: 'Enregistrer les modifications' }))

    expect(
      await screen.findByRole('heading', { level: 1, name: 'Titre modifié' }),
    ).toBeInTheDocument()
    expect(screen.getByText('Document mis à jour.')).toBeInTheDocument()
    const formData = getFormData(fetchMock, 'PUT')
    expect(formData.get('title')).toBe('Titre modifié')
    expect(formData.get('description')).toBe('Description modifiée')
    expect((formData.get('file') as File).name).toBe('image.png')

    await user.click(screen.getByRole('button', { name: 'Télécharger le fichier' }))
    await waitFor(() => {
      expect(createObjectUrl).toHaveBeenCalledTimes(1)
    })
    expect(anchorClick).toHaveBeenCalledTimes(1)
    expect(revokeObjectUrl).toHaveBeenCalledWith('blob:fake-url')

    await user.click(screen.getByRole('button', { name: 'Supprimer le document' }))
    expect(
      await screen.findByRole('heading', { level: 1, name: 'Mes documents' }),
    ).toBeInTheDocument()
  })

  it("affiche un document d'autrui en lecture seule pour un ADMIN", async () => {
    const admin = makeUser({ id: 2, username: 'admin', role: 'ADMIN' })
    const foreign = makeDocument({ id: 10, owner_id: 1 })
    installFetchMock([
      { method: 'GET', path: '/api/auth/me', handler: () => jsonResponse(admin) },
      { method: 'GET', path: '/api/documents/10', handler: () => jsonResponse(foreign) },
    ])

    renderApp('/documents/10', { token: 'admin-token' })

    expect(
      await screen.findByRole('heading', { level: 1, name: 'Contrat fictif' }),
    ).toBeInTheDocument()
    expect(screen.getByRole('note')).toHaveTextContent('Lecture seule')
    expect(screen.queryByRole('button', { name: 'Supprimer le document' })).not.toBeInTheDocument()
    expect(screen.queryByLabelText('Titre')).not.toBeInTheDocument()
    expect(screen.getByRole('button', { name: 'Télécharger le fichier' })).toBeInTheDocument()
  })
})
