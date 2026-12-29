import { useState, type FormEvent } from 'react'

import { ApiError } from '../api/client'
import { useAuth } from '../auth/AuthContext'

function formatDate(value: string): string {
  const date = new Date(value)
  return Number.isNaN(date.getTime()) ? value : date.toLocaleString('fr-FR')
}

export function ProfilePage() {
  const { user, updateProfile } = useAuth()
  const [username, setUsername] = useState(user?.username ?? '')
  const [email, setEmail] = useState(user?.email ?? '')
  const [error, setError] = useState<string | null>(null)
  const [success, setSuccess] = useState<string | null>(null)
  const [submitting, setSubmitting] = useState(false)

  if (!user) {
    return null
  }

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setError(null)
    setSuccess(null)
    setSubmitting(true)
    try {
      await updateProfile({ username, email })
      setSuccess('Profil mis à jour.')
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Mise à jour impossible.')
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <div className="page-stack">
      <section className="card" aria-labelledby="profile-title">
        <p className="eyebrow">Compte</p>
        <h1 id="profile-title">Mon profil</h1>

        <dl className="meta-grid">
          <div>
            <dt>Rôle</dt>
            <dd>{user.role}</dd>
          </div>
          <div>
            <dt>Compte actif</dt>
            <dd>{user.is_active ? 'Oui' : 'Non'}</dd>
          </div>
          <div>
            <dt>Créé le</dt>
            <dd>{formatDate(user.created_at)}</dd>
          </div>
          <div>
            <dt>Dernière mise à jour</dt>
            <dd>{formatDate(user.updated_at)}</dd>
          </div>
        </dl>
      </section>

      <section className="card" aria-labelledby="profile-edit-title">
        <h2 id="profile-edit-title">Modifier mes informations</h2>

        {error ? (
          <p role="alert" className="feedback feedback-error">
            {error}
          </p>
        ) : null}
        {success ? (
          <p role="status" className="feedback feedback-success">
            {success}
          </p>
        ) : null}

        <form className="form" onSubmit={handleSubmit}>
          <label className="field">
            <span>Nom d'utilisateur</span>
            <input
              type="text"
              name="username"
              autoComplete="username"
              required
              minLength={3}
              maxLength={50}
              pattern="[A-Za-z0-9_.\-]+"
              value={username}
              onChange={(event) => setUsername(event.target.value)}
            />
          </label>

          <label className="field">
            <span>Email</span>
            <input
              type="email"
              name="email"
              autoComplete="email"
              required
              maxLength={254}
              value={email}
              onChange={(event) => setEmail(event.target.value)}
            />
          </label>

          <button type="submit" className="button button-primary" disabled={submitting}>
            {submitting ? 'Enregistrement…' : 'Enregistrer'}
          </button>
        </form>
      </section>
    </div>
  )
}
