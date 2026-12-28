import { Link } from 'react-router-dom'

import { useAuth } from '../auth/AuthContext'

export function HomePage() {
  const { user, isLoading } = useAuth()

  return (
    <section className="hero" aria-labelledby="home-title">
      <p className="eyebrow">Gestion documentaire sécurisée</p>
      <h1 id="home-title">Gestion sécurisée de documents confidentiels</h1>
      <p className="lead">
        DocSecure Lab permet à chaque utilisateur de gérer ses propres documents (PDF, TXT, PNG,
        JPEG) de façon authentifiée. Les administrateurs supervisent les comptes et consultent les
        documents en lecture seule.
      </p>

      <div className="actions-row">
        {!isLoading && user ? (
          <Link className="button button-primary" to="/documents">
            Accéder à mes documents
          </Link>
        ) : null}
        {!isLoading && !user ? (
          <>
            <Link className="button button-primary" to="/login">
              Se connecter
            </Link>
            <Link className="button button-secondary" to="/register">
              Créer un compte
            </Link>
          </>
        ) : null}
      </div>

      <div className="status-grid">
        <article className="status-card">
          <h2>Authentification forte</h2>
          <p>
            Mots de passe hachés en Argon2id, jetons JWT courts (15 min), révocation à la
            déconnexion et limitation des tentatives.
          </p>
        </article>
        <article className="status-card">
          <h2>Documents maîtrisés</h2>
          <p>
            Fichiers stockés hors répertoire public sous un nom interne unique, contrôle du
            propriétaire côté serveur et téléchargement authentifié.
          </p>
        </article>
        <article className="status-card">
          <h2>Rôles contrôlés</h2>
          <p>
            Les utilisateurs gèrent leurs documents ; l'administration gère les comptes, les rôles
            et les statistiques, sans modifier les documents d'autrui.
          </p>
        </article>
      </div>
    </section>
  )
}
