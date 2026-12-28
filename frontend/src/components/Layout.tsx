import { Link, NavLink, Outlet, useNavigate } from 'react-router-dom'

import { useAuth } from '../auth/AuthContext'

export function Layout() {
  const { user, isAdmin, logout } = useAuth()
  const navigate = useNavigate()

  async function handleLogout() {
    await logout()
    navigate('/login', { replace: true })
  }

  return (
    <div className="app-shell">
      <header className="site-header">
        <div className="container header-inner">
          <Link className="brand" to="/" aria-label="DocSecure Lab — accueil">
            DocSecure <span className="brand-accent">Lab</span>
          </Link>

          <nav className="site-nav" aria-label="Navigation principale">
            {user ? (
              <>
                <NavLink to="/documents" className="nav-link">
                  Documents
                </NavLink>
                <NavLink to="/profile" className="nav-link">
                  Profil
                </NavLink>
                {isAdmin ? (
                  <NavLink to="/admin" className="nav-link">
                    Administration
                  </NavLink>
                ) : null}
                <span className="user-chip" title={user.email}>
                  {user.username} · {user.role}
                </span>
                <button type="button" className="button button-ghost" onClick={handleLogout}>
                  Déconnexion
                </button>
              </>
            ) : (
              <>
                <NavLink to="/login" className="nav-link">
                  Connexion
                </NavLink>
                <NavLink to="/register" className="button button-ghost">
                  Inscription
                </NavLink>
              </>
            )}
          </nav>
        </div>
      </header>

      <main className="container main-content">
        <Outlet />
      </main>

      <footer className="site-footer">
        <div className="container">
          <p>
            Projet académique ENSET Mohammedia — données fictives, usage local uniquement.
          </p>
        </div>
      </footer>
    </div>
  )
}
