import React, { createContext, useContext, useState, useEffect, ReactNode } from 'react'
import axios from 'axios'
import { useNavigate } from 'react-router-dom'

// Создаем отдельный инстанс axios
export const axiosInstance = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000',
});

// Интерцептор для добавления токена к запросам
axiosInstance.interceptors.request.use((config) => {
  const token = localStorage.getItem('token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

// Интерцептор для обработки ошибок авторизации
axiosInstance.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token')
      // Не делаем редирект здесь жестко, чтобы React Router мог обработать это,
      // или делаем, если хотим. Лучше через состояние AuthContext.
      // Но для простоты:
      if (window.location.pathname !== '/login') {
          window.location.href = '/login'
      }
    }
    return Promise.reject(error)
  }
)

// Типы для пользователя и контекста
interface User {
  id: number
  email: string
  username: string
  full_name?: string
  is_active: boolean
  is_superuser: boolean
}

interface AuthContextType {
  user: User | null
  loading: boolean
  login: (email: string, password: string) => Promise<void>
  logout: () => void
  token: string | null
}

const AuthContext = createContext<AuthContextType | undefined>(undefined)

export const AuthProvider = ({ children }: { children: ReactNode }) => {
  const [user, setUser] = useState<User | null>(null)
  const [loading, setLoading] = useState(true)
  const [token, setToken] = useState<string | null>(localStorage.getItem('token'))

  // Загрузка информации о пользователе при монтировании
  useEffect(() => {
    const loadUser = async () => {
      const storedToken = localStorage.getItem('token')
      if (storedToken) {
        try {
          const response = await axiosInstance.get('/api/auth/me')
          setUser(response.data)
          setToken(storedToken)
        } catch (error) {
          localStorage.removeItem('token')
          setToken(null)
        }
      }
      setLoading(false)
    }
    loadUser()
  }, [])

  // Функция входа
  const login = async (email: string, password: string) => {
    const formData = new FormData()
    formData.append('username', email) // OAuth2 использует username для email
    formData.append('password', password)

    const response = await axiosInstance.post('/api/auth/login', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    })

    const { access_token } = response.data
    localStorage.setItem('token', access_token)
    setToken(access_token)

    // Загрузка информации о пользователе
    const userResponse = await axiosInstance.get('/api/auth/me')
    setUser(userResponse.data)
  }

  // Функция выхода
  const logout = () => {
    localStorage.removeItem('token')
    setToken(null)
    setUser(null)
  }

  return (
    <AuthContext.Provider value={{ user, loading, login, logout, token }}>
      {children}
    </AuthContext.Provider>
  )
}

export const useAuth = () => {
  const context = useContext(AuthContext)
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider')
  }
  return context
}
