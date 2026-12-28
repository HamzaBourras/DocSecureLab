export type Role = 'USER' | 'ADMIN'

export interface User {
  id: number
  username: string
  email: string
  role: Role
  is_active: boolean
  created_at: string
  updated_at: string
}

export interface TokenResponse {
  access_token: string
  token_type: 'bearer'
  expires_in: number
}

export interface DocumentItem {
  id: number
  title: string
  description: string
  filename: string
  content_type: string
  file_size: number
  owner_id: number
  created_at: string
  updated_at: string
}

export interface AdminStats {
  total_users: number
  active_users: number
  admin_users: number
  total_documents: number
}

export interface LoginPayload {
  email: string
  password: string
}

export interface RegisterPayload {
  email: string
  username: string
  password: string
}

export interface ProfileUpdatePayload {
  email?: string
  username?: string
}

export interface DocumentCreatePayload {
  title: string
  description: string
  file: File
}

export interface DocumentUpdatePayload {
  title?: string
  description?: string
  file?: File | null
}
