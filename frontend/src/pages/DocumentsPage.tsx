import { useEffect, useRef, useState, type FormEvent } from 'react'
import { Link } from 'react-router-dom'

import { ApiError, documentsApi } from '../api/client'
import { useAuth } from '../auth/AuthContext'
import type { DocumentItem } from '../types/api'
import { validateUploadFile } from '../utils/files'
import { formatDate, formatFileSize } from '../utils/format'

export function DocumentsPage() {
  const { user, token } = useAuth()
  const [documents, setDocuments] = useState<DocumentItem[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [notice, setNotice] = useState<string | null>(null)

  const [searchInput, setSearchInput] = useState('')
  const [activeQuery, setActiveQuery] = useState<string | null>(null)

  const [title, setTitle] = useState('')
  const [description, setDescription] = useState('')
  const [file, setFile] = useState<File | null>(null)
  const [creating, setCreating] = useState(false)
  const [createError, setCreateError] = useState<string | null>(null)
  const [busyId, setBusyId] = useState<number | null>(null)
  const fileInputRef = useRef<HTMLInputElement>(null)

  useEffect(() => {
    if (!token) {
      return
    }
    let cancelled = false
    documentsApi
      .list(token)
      .then((items) => {
        if (!cancelled) {
          setDocuments(items)
          setLoading(false)
        }
      })
      .catch((err: unknown) => {
        if (!cancelled) {
          setError(err instanceof ApiError ? err.message : 'Chargement des documents impossible.')
          setLoading(false)
        }
      })
    return () => {
      cancelled = true
    }
  }, [token])

  if (!user || !token) {
    return null
  }
  const activeToken = token

  async function handleSearch(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const query = searchInput.trim()
    if (!query) {
      setError('Saisissez un terme à rechercher.')
      return
    }
    setError(null)
    setNotice(null)
    setLoading(true)
    setActiveQuery(query)
    try {
      const items = await documentsApi.search(activeToken, query)
      setDocuments(items)
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Recherche impossible.')
    } finally {
      setLoading(false)
    }
  }

  async function handleResetSearch() {
    setError(null)
    setNotice(null)
    setSearchInput('')
    setActiveQuery(null)
    setLoading(true)
    try {
      const items = await documentsApi.list(activeToken)
      setDocuments(items)
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Chargement des documents impossible.')
    } finally {
      setLoading(false)
    }
  }

  async function handleCreate(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setCreateError(null)
    setNotice(null)
    if (!file) {
      setCreateError('Un fichier est obligatoire pour créer un document.')
      return
    }
    const validationError = validateUploadFile(file)
    if (validationError) {
      setCreateError(validationError)
      return
    }
    setCreating(true)
    try {
      await documentsApi.create(activeToken, { title, description, file })
      setTitle('')
      setDescription('')
      setFile(null)
      if (fileInputRef.current) {
        fileInputRef.current.value = ''
      }
      const items = activeQuery
        ? await documentsApi.search(activeToken, activeQuery)
        : await documentsApi.list(activeToken)
      setDocuments(items)
      setNotice('Document créé avec succès.')
    } catch (err) {
      setCreateError(err instanceof ApiError ? err.message : 'Création du document impossible.')
    } finally {
      setCreating(false)
    }
  }

  async function handleDownload(document: DocumentItem) {
    setError(null)
    setBusyId(document.id)
    try {
      const { blob, filename } = await documentsApi.download(
        activeToken,
        document.id,
        document.filename,
      )
      const url = URL.createObjectURL(blob)
      const anchor = window.document.createElement('a')
      anchor.href = url
      anchor.download = filename
      window.document.body.appendChild(anchor)
      anchor.click()
      anchor.remove()
      URL.revokeObjectURL(url)
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Téléchargement impossible.')
    } finally {
      setBusyId(null)
    }
  }

  async function handleDelete(document: DocumentItem) {
    const confirmed = window.confirm(
      `Supprimer définitivement le document « ${document.title} » et son fichier ?`,
    )
    if (!confirmed) {
      return
    }
    setError(null)
    setNotice(null)
    setBusyId(document.id)
    try {
      await documentsApi.remove(activeToken, document.id)
      setDocuments((current) => current.filter((item) => item.id !== document.id))
      setNotice('Document supprimé.')
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Suppression impossible.')
    } finally {
      setBusyId(null)
    }
  }

  return (
    <div className="page-stack">
      <section className="card" aria-labelledby="documents-title">
        <div className="section-heading">
          <div>
            <p className="eyebrow">Espace documentaire</p>
            <h1 id="documents-title">{user.role === 'ADMIN' ? 'Documents' : 'Mes documents'}</h1>
          </div>
          <form className="search-form" role="search" onSubmit={handleSearch}>
            <label className="sr-only" htmlFor="document-search">
              Rechercher un document
            </label>
            <input
              id="document-search"
              type="search"
              placeholder="Rechercher (titre, description)…"
              maxLength={100}
              value={searchInput}
              onChange={(event) => setSearchInput(event.target.value)}
            />
            <button type="submit" className="button button-secondary">
              Rechercher
            </button>
            {activeQuery ? (
              <button type="button" className="button button-ghost" onClick={handleResetSearch}>
                Effacer
              </button>
            ) : null}
          </form>
        </div>

        {user.role === 'ADMIN' ? (
          <p className="muted">
            En tant qu'administrateur, vous consultez tous les documents en lecture seule. Seul le
            propriétaire peut modifier ou supprimer un document.
          </p>
        ) : null}

        {error ? (
          <p role="alert" className="feedback feedback-error">
            {error}
          </p>
        ) : null}
        {notice ? (
          <p role="status" className="feedback feedback-success">
            {notice}
          </p>
        ) : null}

        {loading ? (
          <p role="status" className="feedback feedback-info">
            Chargement des documents…
          </p>
        ) : documents.length === 0 ? (
          <p className="empty-state">
            {activeQuery
              ? `Aucun document ne correspond à « ${activeQuery} ».`
              : 'Aucun document pour le moment. Ajoutez votre premier fichier ci-dessous.'}
          </p>
        ) : (
          <>
            {activeQuery ? (
              <p className="muted">
                {documents.length} résultat(s) pour « {activeQuery} ».
              </p>
            ) : null}
            <div className="table-wrapper">
              <table className="data-table">
                <thead>
                  <tr>
                    <th scope="col">Titre</th>
                    <th scope="col">Fichier</th>
                    <th scope="col">Taille</th>
                    {user.role === 'ADMIN' ? <th scope="col">Propriétaire</th> : null}
                    <th scope="col">Créé le</th>
                    <th scope="col">Actions</th>
                  </tr>
                </thead>
                <tbody>
                  {documents.map((document) => {
                    const isOwner = document.owner_id === user.id
                    return (
                      <tr key={document.id}>
                        <td>
                          <Link className="table-link" to={`/documents/${document.id}`}>
                            {document.title}
                          </Link>
                          {document.description ? (
                            // V1 LAB-05 : injection HTML volontaire (XSS stocké).
                            <span
                              className="cell-subtitle"
                              dangerouslySetInnerHTML={{ __html: document.description }}
                            />
                          ) : null}
                        </td>
                        <td>
                          {document.filename}
                          <span className="cell-subtitle">{document.content_type}</span>
                        </td>
                        <td>{formatFileSize(document.file_size)}</td>
                        {user.role === 'ADMIN' ? (
                          <td>
                            #{document.owner_id}
                            {isOwner ? <span className="tag">Vous</span> : null}
                          </td>
                        ) : null}
                        <td>{formatDate(document.created_at)}</td>
                        <td>
                          <div className="row-actions">
                            <Link
                              className="button button-secondary button-small"
                              to={`/documents/${document.id}`}
                            >
                              {isOwner ? 'Détail / modifier' : 'Consulter'}
                            </Link>
                            <button
                              type="button"
                              className="button button-ghost button-small"
                              onClick={() => handleDownload(document)}
                              disabled={busyId === document.id}
                            >
                              Télécharger
                            </button>
                            {isOwner ? (
                              <button
                                type="button"
                                className="button button-danger button-small"
                                onClick={() => handleDelete(document)}
                                disabled={busyId === document.id}
                              >
                                Supprimer
                              </button>
                            ) : null}
                          </div>
                        </td>
                      </tr>
                    )
                  })}
                </tbody>
              </table>
            </div>
          </>
        )}
      </section>

      <section className="card" aria-labelledby="create-document-title">
        <h2 id="create-document-title">Ajouter un document</h2>
        <p className="muted">
          Formats acceptés : PDF, TXT, PNG, JPEG — 10 Mo maximum. Le fichier est obligatoire.
        </p>

        {createError ? (
          <p role="alert" className="feedback feedback-error">
            {createError}
          </p>
        ) : null}

        <form className="form form-compact" onSubmit={handleCreate}>
          <label className="field">
            <span>Titre</span>
            <input
              type="text"
              name="title"
              required
              minLength={1}
              maxLength={200}
              value={title}
              onChange={(event) => setTitle(event.target.value)}
            />
          </label>

          <label className="field">
            <span>Description (optionnelle)</span>
            <textarea
              name="description"
              rows={3}
              maxLength={2000}
              value={description}
              onChange={(event) => setDescription(event.target.value)}
            />
          </label>

          <label className="field">
            <span>Fichier</span>
            <input
              ref={fileInputRef}
              type="file"
              name="file"
              accept=".pdf,.txt,.png,.jpg,.jpeg"
              onChange={(event) => setFile(event.target.files?.[0] ?? null)}
            />
          </label>

          <button type="submit" className="button button-primary" disabled={creating}>
            {creating ? 'Envoi…' : 'Créer le document'}
          </button>
        </form>
      </section>
    </div>
  )
}
