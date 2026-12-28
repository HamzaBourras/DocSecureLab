import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useState,
  type ReactNode,
} from 'react'

import {
  ApiError,
  authApi,
  readStoredToken,
  setUnauthorizedHandler,
  storeToken,
} from '../api/client'
import type { LoginPayload, ProfileUpdatePayload, RegisterPayload, User } from '../types/api'

interface AuthContextValue {
  user: User | null
  token: string | null
  isLoading: boolean
  isAdmin: boolean
  login: (payload: LoginPayload) => Promise<void>
  register: (payload: RegisterPayload) => Promise<void>
  logout: () => Promise<void>
  updateProfile: (payload: ProfileUpdatePayload) => Promise<User>
}

const AuthContext = createContext<AuthContextValue | null>(null)

export function AuthProvider({ children }: { children: ReactNode }) {
  const [token, setToken] = useState<string | null>(() => readStoredToken())
  const [user, setUser] = useState<User | null>(null)

  const clearSession = useCallback(() => {
    storeToken(null)
    setToken(null)
    setUser(null)
  }, [])

  useEffect(() => {
    setUnauthorizedHandler(clearSession)
    return () => setUnauthorizedHandler(null)
  }, [clearSession])

  useEffect(() => {
    if (!token) {
      return
    }
    let cancelled = false
    authApi
      .getMe(token)
      .then((profile) => {
        if (!cancelled) {
          setUser(profile)
        }
      })
      .catch(() => {
        if (!cancelled) {
          clearSession()
        }
      })
    return () => {
      cancelled = true
    }
  }, [token, clearSession])

  const login = useCallback(async (payload: LoginPayload) => {
    const result = await authApi.login(payload)
    setUser(null)
    storeToken(result.access_token)
    setToken(result.access_token)
  }, [])

  const register = useCallback(
    async (payload: RegisterPayload) => {
      await authApi.register(payload)
      await login({ email: payload.email, password: payload.password })
    },
    [login],
  )

  const logout = useCallback(async () => {
    if (token) {
      try {
        await authApi.logout(token)
      } catch (error) {
        if (!(error instanceof ApiError)) {
          throw error
        }
      }
    }
    clearSession()
  }, [token, clearSession])

  const updateProfile = useCallback(
    async (payload: ProfileUpdatePayload) => {
      if (!token) {
        throw new ApiError(401, 'Authentification requise.')
      }
      const updated = await authApi.updateMe(token, payload)
      setUser(updated)
      return updated
    },
    [token],
  )

  const value = useMemo<AuthContextValue>(
    () => ({
      user,
      token,
      isLoading: Boolean(token) && user === null,
      isAdmin: user?.role === 'ADMIN',
      login,
      register,
      logout,
      updateProfile,
    }),
    [user, token, login, register, logout, updateProfile],
  )

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}

// eslint-disable-next-line react-refresh/only-export-components
export function useAuth(): AuthContextValue {
  const context = useContext(AuthContext)
  if (!context) {
    throw new Error('useAuth doit être utilisé dans un AuthProvider.')
  }
  return context
}
