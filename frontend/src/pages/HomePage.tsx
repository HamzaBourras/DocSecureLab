export function HomePage() {
  return (
    <section className="hero" aria-labelledby="home-title">
      <p className="eyebrow">Phase d'initialisation</p>
      <h1 id="home-title">Gestion sécurisée de documents confidentiels</h1>
      <p className="lead">
        Socle technique de l'application DocSecure Lab : interface React, API REST FastAPI et base
        PostgreSQL. Les fonctionnalités d'inscription, de gestion des documents et d'administration
        seront ajoutées lors des phases suivantes.
      </p>
      <div className="status-grid">
        <article className="status-card">
          <h2>Frontend</h2>
          <p>React, TypeScript et Vite.</p>
        </article>
        <article className="status-card">
          <h2>Backend</h2>
          <p>FastAPI, SQLAlchemy et PostgreSQL.</p>
        </article>
        <article className="status-card">
          <h2>Documentation</h2>
          <p>Contrat OpenAPI disponible sur le backend (/docs).</p>
        </article>
      </div>
    </section>
  )
}
