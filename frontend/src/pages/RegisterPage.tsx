import { useState, type FormEvent } from 'react'
import { Link, Navigate, useNavigate } from 'react-router-dom'

import { ApiError } from '../api/client'
import { useAuth } from '../auth/AuthContext'

const PASSWORD_MIN_LENGTH = 12

export function RegisterPage() {
  const { user, register } = useAuth()
  const navigate = useNavigate()
  const [username, setUsername] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [passwordConfirm, setPasswordConfirm] = useState('')
  const [error, setError] = useState<string | null>(null)
  const [submitting, setSubmitting] = useState(false)

  if (user) {
    return <Navigate to="/documents" replace />
  }

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setError(null)
    if (password.length < PASSWORD_MIN_LENGTH) {
      setError(`Le mot de passe doit contenir au moins ${PASSWORD_MIN_LENGTH} caractères.`)
      return
    }
    if (password !== passwordConfirm) {
      setError('Les mots de passe ne correspondent pas.')
      return
    }
    setSubmitting(true)
    try {
      await register({ username, email, password })
      navigate('/documents', { replace: true })
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Inscription impossible.')
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <section className="card auth-card" aria-labelledby="register-title">
      <p className="eyebrow">Nouveau compte</p>
      <h1 id="register-title">Inscription</h1>
      <p className="muted">
        Les nouveaux comptes reçoivent automatiquement le rôle <strong>USER</strong>. Le rôle ne
        peut pas être choisi depuis le formulaire.
      </p>

      {error ? (
        <p role="alert" className="feedback feedback-error">
          {error}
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
            title="3 à 50 caractères : lettres, chiffres, point, tiret ou underscore."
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

        <label className="field">
          <span>Mot de passe (12 caractères minimum)</span>
          <input
            type="password"
            name="password"
            autoComplete="new-password"
            required
            minLength={PASSWORD_MIN_LENGTH}
            maxLength={128}
            value={password}
            onChange={(event) => setPassword(event.target.value)}
          />
        </label>

        <label className="field">
          <span>Confirmation du mot de passe</span>
          <input
            type="password"
            name="password_confirm"
            autoComplete="new-password"
            required
            minLength={PASSWORD_MIN_LENGTH}
            maxLength={128}
            value={passwordConfirm}
            onChange={(event) => setPasswordConfirm(event.target.value)}
          />
        </label>

        <button type="submit" className="button button-primary" disabled={submitting}>
          {submitting ? 'Création…' : 'Créer mon compte'}
        </button>
      </form>

      <p className="muted form-footer">
        Déjà inscrit ? <Link to="/login">Se connecter</Link>
      </p>
    </section>
  )
}
