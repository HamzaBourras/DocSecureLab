import { Outlet } from 'react-router-dom'

export function Layout() {
  return (
    <div className="app-shell">
      <header className="site-header">
        <div className="container header-inner">
          <span className="brand" aria-label="DocSecure Lab">
            DocSecure <span className="brand-accent">Lab</span>
          </span>
          <span className="badge">Projet académique ENSET Mohammedia</span>
        </div>
      </header>

      <main className="container main-content">
        <Outlet />
      </main>

      <footer className="site-footer">
        <div className="container">
          <p>
            Sécurité des applications — Audit offensif et sécurisation d'une application Web et de
            ses API REST.
          </p>
        </div>
      </footer>
    </div>
  )
}
