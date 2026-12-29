import { useEffect, useRef, useState, type FormEvent } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'

import { ApiError, documentsApi } from '../api/client'
import { useAuth } from '../auth/AuthContext'
import type { DocumentItem } from '../types/api'
import { validateUploadFile } from '../utils/files'
import { formatDate, formatFileSize } from '../utils/format'

export function DocumentDetailPage() {
  const { id } = useParams()
  const navigate = useNavigate()
  const { user, token } = useAuth()
  const documentId = Number(id)
  const hasValidId = Number.isInteger(documentId) && documentId > 0

  const [document, setDocument] = useState<DocumentItem | null>(null)
  const [loading, setLoading] = useState(hasValidId)
  const [error, setError] = useState<string | null>(null)
  const [notice, setNotice] = useState<string | null>(null)

  const [title, setTitle] = useState('')
  const [description, setDescription] = useState('')
  const [replacementFile, setReplacementFile] = useState<File | null>(null)
  const [saving, setSaving] = useState(false)
  const [deleting, setDeleting] = useState(false)
  const [downloading, setDownloading] = useState(false)
  const fileInputRef = useRef<HTMLInputElement>(null)

  useEffect(() => {
    if (!token || !hasValidId) {
      return
    }
    let cancelled = false
    documentsApi
      .get(token, documentId)
      .then((item) => {
        if (!cancelled) {
          setDocument(item)
          setTitle(item.title)
          setDescription(item.description)
          setLoading(false)
        }
      })
      .catch((err: unknown) => {
        if (!cancelled) {
          setError(err instanceof ApiError ? err.message : 'Chargement du document impossible.')
          setLoading(false)
        }
      })
    return () => {
      cancelled = true
    }
  }, [token, documentId, hasValidId])

  if (!user || !token) {
    return null
  }

  if (!hasValidId) {
    return (
      <section className="card">
        <h1>Document introuvable</h1>
        <p className="muted">L'identifiant fourni n'est pas valide.</p>
        <Link className="button button-secondary" to="/documents">
          Retour aux documents
        </Link>
      </section>
    )
  }

  if (loading) {
    return (
      <p role="status" className="feedback feedback-info">
        Chargement du document…
      </p>
    )
  }

  if (!document) {
    return (
      <section className="card" aria-labelledby="document-error-title">
        <h1 id="document-error-title">Document indisponible</h1>
        <p role="alert" className="feedback feedback-error">
          {error ?? 'Document introuvable.'}
        </p>
        <Link className="button button-secondary" to="/documents">
          Retour aux documents
        </Link>
      </section>
    )
  }

  const isOwner = document.owner_id === user.id

  async function handleDownload() {
    if (!token || !document) {
      return
    }
    setError(null)
    setDownloading(true)
    try {
      const { blob, filename } = await documentsApi.download(token, document.id, document.filename)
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
      setDownloading(false)
    }
  }

  async function handleSave(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    if (!token || !document) {
      return
    }
    setError(null)
    setNotice(null)
    if (replacementFile) {
      const validationError = validateUploadFile(replacementFile)
      if (validationError) {
        setError(validationError)
        return
      }
    }
    setSaving(true)
    try {
      const updated = await documentsApi.update(token, document.id, {
        title,
        description,
        file: replacementFile,
      })
      setDocument(updated)
      setTitle(updated.title)
      setDescription(updated.description)
      setReplacementFile(null)
      if (fileInputRef.current) {
        fileInputRef.current.value = ''
      }
      setNotice('Document mis à jour.')
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Mise à jour impossible.')
    } finally {
      setSaving(false)
    }
  }

  async function handleDelete() {
    if (!token || !document) {
      return
    }
    const confirmed = window.confirm(
      `Supprimer définitivement le document « ${document.title} » et son fichier ?`,
    )
    if (!confirmed) {
      return
    }
    setError(null)
    setDeleting(true)
    try {
      await documentsApi.remove(token, document.id)
      navigate('/documents', { replace: true })
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Suppression impossible.')
      setDeleting(false)
    }
  }

  return (
    <div className="page-stack">
      <section className="card" aria-labelledby="document-title">
        <div className="section-heading">
          <div>
            <p className="eyebrow">Document #{document.id}</p>
            <h1 id="document-title">{document.title}</h1>
          </div>
          <Link className="button button-ghost" to="/documents">
            ← Retour
          </Link>
        </div>

        {!isOwner ? (
          <p className="feedback feedback-info" role="note">
            Lecture seule : ce document appartient à un autre utilisateur. Seul son propriétaire
            peut le modifier ou le supprimer.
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

        <dl className="meta-grid">
          <div>
            <dt>Description</dt>
            <dd>
              {document.description ? (
                // V1 LAB-05 : injection HTML volontaire (XSS stocké).
                <span dangerouslySetInnerHTML={{ __html: document.description }} />
              ) : (
                '—'
              )}
            </dd>
          </div>
          <div>
            <dt>Fichier</dt>
            <dd>{document.filename}</dd>
          </div>
          <div>
            <dt>Type MIME</dt>
            <dd>{document.content_type}</dd>
          </div>
          <div>
            <dt>Taille</dt>
            <dd>{formatFileSize(document.file_size)}</dd>
          </div>
          <div>
            <dt>Propriétaire</dt>
            <dd>
              #{document.owner_id}
              {isOwner ? ' (vous)' : ''}
            </dd>
          </div>
          <div>
            <dt>Créé le</dt>
            <dd>{formatDate(document.created_at)}</dd>
          </div>
          <div>
            <dt>Mis à jour le</dt>
            <dd>{formatDate(document.updated_at)}</dd>
          </div>
        </dl>

        <div className="actions-row">
          <button
            type="button"
            className="button button-secondary"
            onClick={handleDownload}
            disabled={downloading}
          >
            {downloading ? 'Téléchargement…' : 'Télécharger le fichier'}
          </button>
          {isOwner ? (
            <button
              type="button"
              className="button button-danger"
              onClick={handleDelete}
              disabled={deleting}
            >
              {deleting ? 'Suppression…' : 'Supprimer le document'}
            </button>
          ) : null}
        </div>
      </section>

      {isOwner ? (
        <section className="card" aria-labelledby="document-edit-title">
          <h2 id="document-edit-title">Modifier le document</h2>
          <form className="form form-compact" onSubmit={handleSave}>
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
              <span>Description</span>
              <textarea
                name="description"
                rows={3}
                maxLength={2000}
                value={description}
                onChange={(event) => setDescription(event.target.value)}
              />
            </label>

            <label className="field">
              <span>Remplacer le fichier (optionnel)</span>
              <input
                ref={fileInputRef}
                type="file"
                name="file"
                accept=".pdf,.txt,.png,.jpg,.jpeg"
                onChange={(event) => setReplacementFile(event.target.files?.[0] ?? null)}
              />
              <small className="muted">
                Laisser vide pour conserver le fichier actuel ({document.filename}).
              </small>
            </label>

            <button type="submit" className="button button-primary" disabled={saving}>
              {saving ? 'Enregistrement…' : 'Enregistrer les modifications'}
            </button>
          </form>
        </section>
      ) : null}
    </div>
  )
}
