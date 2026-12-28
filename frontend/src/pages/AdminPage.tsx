import { useEffect, useState } from 'react'

import { ApiError, adminApi } from '../api/client'
import { useAuth } from '../auth/AuthContext'
import type { AdminStats, Role, User } from '../types/api'

export function AdminPage() {
  const { user, token } = useAuth()
  const [users, setUsers] = useState<User[]>([])
  const [stats, setStats] = useState<AdminStats | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [notice, setNotice] = useState<string | null>(null)
  const [busyUserId, setBusyUserId] = useState<number | null>(null)

  useEffect(() => {
    if (!token) {
      return
    }
    let cancelled = false
    Promise.all([adminApi.listUsers(token), adminApi.getStats(token)])
      .then(([userList, adminStats]) => {
        if (!cancelled) {
          setUsers(userList)
          setStats(adminStats)
          setLoading(false)
        }
      })
      .catch((err: unknown) => {
        if (!cancelled) {
          setError(err instanceof ApiError ? err.message : "Chargement de l'administration impossible.")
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

  async function handleRoleChange(target: User) {
    if (!token) {
      return
    }
    const newRole: Role = target.role === 'ADMIN' ? 'USER' : 'ADMIN'
    const confirmed = window.confirm(
      `Changer le rôle de ${target.username} de ${target.role} vers ${newRole} ?`,
    )
    if (!confirmed) {
      return
    }
    setError(null)
    setNotice(null)
    setBusyUserId(target.id)
    try {
      const updated = await adminApi.updateRole(token, target.id, newRole)
      setUsers((current) => current.map((item) => (item.id === updated.id ? updated : item)))
      setStats(await adminApi.getStats(token))
      setNotice(`Rôle de ${updated.username} modifié en ${updated.role}.`)
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Modification du rôle impossible.')
    } finally {
      setBusyUserId(null)
    }
  }

  async function handleActivationChange(target: User) {
    if (!token) {
      return
    }
    const nextActive = !target.is_active
    if (!nextActive) {
      const confirmed = window.confirm(`Désactiver le compte de ${target.username} ?`)
      if (!confirmed) {
        return
      }
    }
    setError(null)
    setNotice(null)
    setBusyUserId(target.id)
    try {
      const updated = await adminApi.updateActivation(token, target.id, nextActive)
      setUsers((current) => current.map((item) => (item.id === updated.id ? updated : item)))
      setStats(await adminApi.getStats(token))
      setNotice(
        updated.is_active
          ? `Compte de ${updated.username} réactivé.`
          : `Compte de ${updated.username} désactivé.`,
      )
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Modification de l'activation impossible.")
    } finally {
      setBusyUserId(null)
    }
  }

  return (
    <div className="page-stack">
      <section className="card" aria-labelledby="admin-title">
        <p className="eyebrow">Administration</p>
        <h1 id="admin-title">Tableau de bord</h1>
        <p className="muted">
          Gestion des comptes, des rôles et de l'activation. Les règles sensibles (pas
          d'auto-rétrogradation ni d'auto-désactivation) sont appliquées par le serveur.
        </p>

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
            Chargement des données d'administration…
          </p>
        ) : stats ? (
          <div className="stats-grid" aria-label="Statistiques globales">
            <article className="stat-card">
              <span className="stat-value">{stats.total_users}</span>
              <span className="stat-label">Utilisateurs</span>
            </article>
            <article className="stat-card">
              <span className="stat-value">{stats.active_users}</span>
              <span className="stat-label">Comptes actifs</span>
            </article>
            <article className="stat-card">
              <span className="stat-value">{stats.admin_users}</span>
              <span className="stat-label">Administrateurs</span>
            </article>
            <article className="stat-card">
              <span className="stat-value">{stats.total_documents}</span>
              <span className="stat-label">Documents</span>
            </article>
          </div>
        ) : null}
      </section>

      <section className="card" aria-labelledby="admin-users-title">
        <h2 id="admin-users-title">Utilisateurs</h2>
        {!loading && users.length === 0 ? (
          <p className="empty-state">Aucun utilisateur.</p>
        ) : null}
        {users.length > 0 ? (
          <div className="table-wrapper">
            <table className="data-table">
              <thead>
                <tr>
                  <th scope="col">ID</th>
                  <th scope="col">Utilisateur</th>
                  <th scope="col">Rôle</th>
                  <th scope="col">Statut</th>
                  <th scope="col">Actions</th>
                </tr>
              </thead>
              <tbody>
                {users.map((item) => {
                  const isSelf = item.id === user.id
                  const busy = busyUserId === item.id
                  return (
                    <tr key={item.id}>
                      <td>{item.id}</td>
                      <td>
                        {item.username}
                        {isSelf ? <span className="tag">Vous</span> : null}
                        <span className="cell-subtitle">{item.email}</span>
                      </td>
                      <td>
                        <span className={item.role === 'ADMIN' ? 'tag tag-admin' : 'tag'}>
                          {item.role}
                        </span>
                      </td>
                      <td>
                        <span className={item.is_active ? 'tag tag-active' : 'tag tag-inactive'}>
                          {item.is_active ? 'Actif' : 'Désactivé'}
                        </span>
                      </td>
                      <td>
                        {isSelf ? (
                          <span className="muted">Protection : compte courant</span>
                        ) : (
                          <div className="row-actions">
                            <button
                              type="button"
                              className="button button-secondary button-small"
                              onClick={() => handleRoleChange(item)}
                              disabled={busy}
                            >
                              {item.role === 'ADMIN' ? 'Passer USER' : 'Passer ADMIN'}
                            </button>
                            <button
                              type="button"
                              className={
                                item.is_active
                                  ? 'button button-danger button-small'
                                  : 'button button-secondary button-small'
                              }
                              onClick={() => handleActivationChange(item)}
                              disabled={busy}
                            >
                              {item.is_active ? 'Désactiver' : 'Réactiver'}
                            </button>
                          </div>
                        )}
                      </td>
                    </tr>
                  )
                })}
              </tbody>
            </table>
          </div>
        ) : null}
      </section>
    </div>
  )
}
