/* eslint-disable react-refresh/only-export-components */
import { createContext, useContext, useCallback, useState } from 'react'
import api from './api'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [user, setUser] = useState(() => {
    try { return JSON.parse(localStorage.getItem('user') || 'null') } catch { return null }
  })

  async function login(email, password) {
    const { data } = await api.post('/auth/login', { email, password })
    localStorage.setItem('token', data.access_token)
    localStorage.setItem('user', JSON.stringify(data))
    setUser(data)
    return data
  }

  async function register(email, password, full_name = '') {
    const { data } = await api.post('/auth/register', { email, password, full_name })
    localStorage.setItem('token', data.access_token)
    localStorage.setItem('user', JSON.stringify(data))
    setUser(data)
    return data
  }

  function logout() {
    localStorage.removeItem('token')
    localStorage.removeItem('user')
    setUser(null)
  }

  const refreshMe = useCallback(async function refreshMe() {
    const { data } = await api.get('/auth/me')
    const current = JSON.parse(localStorage.getItem('user') || '{}')
    const next = { ...current, ...data }
    localStorage.setItem('user', JSON.stringify(next))
    setUser(next)
    return next
  }, [])

  return <AuthContext.Provider value={{ user, login, register, logout, refreshMe }}>{children}</AuthContext.Provider>
}

export const useAuth = () => useContext(AuthContext)
