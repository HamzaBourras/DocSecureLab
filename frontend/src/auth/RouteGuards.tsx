import { Link, Navigate, Outlet, useLocation } from 'react-router-dom'

import { useAuth } from './AuthContext'

export function RequireAuth() {
  const { user, isLoading } = useAuth()
  const location = useLocation()

  if (isLoading) {
    return (
      <p role="status" className="feedback feedback-info">
        Vérification de votre session…
      </p>
    )
  }

  if (!user) {
    return <Navigate to="/login" replace state={{ from: location.pathname }} />
  }

  return <Outlet />
}

export function RequireAdmin() {
  const { user, isLoading, isAdmin } = useAuth()

  if (isLoading) {
    return (
      <p role="status" className="feedback feedback-info">
        Vérification de vos droits…
      </p>
    )
  }

  if (!user) {
    return <Navigate to="/login" replace />
  }

  if (!isAdmin) {
    return (
      <section className="card" aria-labelledby="forbidden-title">
        <p className="eyebrow">Erreur 403</p>
        <h1 id="forbidden-title">Accès refusé</h1>
        <p className="lead">
          Cette section est réservée aux administrateurs. Vos droits sont contrôlés par l'API.
        </p>
        <Link className="button button-secondary" to="/documents">
          Retour à mes documents
        </Link>
      </section>
    )
  }

  return <Outlet />
}
