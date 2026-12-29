import { Link } from 'react-router-dom'

export function NotFoundPage() {
  return (
    <section className="card" aria-labelledby="not-found-title">
      <p className="eyebrow">Erreur 404</p>
      <h1 id="not-found-title">Page introuvable</h1>
      <p className="lead">La page demandée n'existe pas ou a été déplacée.</p>
      <Link className="button button-primary" to="/">
        Retour à l'accueil
      </Link>
    </section>
  )
}
