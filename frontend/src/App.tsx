import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom'
import { SnackbarProvider } from 'notistack'
import Login from './pages/Login'
import Dashboard from './pages/Dashboard'
import ModelList from './pages/ModelList'
import ModelDetail from './pages/ModelDetail'
import { AuthProvider, useAuth } from './contexts/AuthContext'
import { ThemeProvider } from './contexts/ThemeContext'
import { I18nProvider } from './contexts/I18nContext'
import Layout from './components/Layout'

// Компонент для защищенных маршрутов
const ProtectedRoute = ({ children }: { children: React.ReactNode }) => {
  const { user, loading } = useAuth()

  if (loading) {
    return <div>Загрузка...</div>
  }

  if (!user) {
    return <Navigate to="/login" replace />
  }

  return <>{children}</>
}

function App() {
  return (
    <ThemeProvider>
      <I18nProvider>
        <SnackbarProvider maxSnack={3} anchorOrigin={{ vertical: 'top', horizontal: 'right' }}>
          <AuthProvider>
            <Router>
              <Routes>
                <Route path="/login" element={<Login />} />
                <Route
                  path="/"
                  element={
                    <ProtectedRoute>
                      <Layout />
                    </ProtectedRoute>
                  }
                >
                  <Route index element={<Dashboard />} />
                  <Route path="models/:modelName" element={<ModelList />} />
                  <Route path="models/:modelName/:id" element={<ModelDetail />} />
                </Route>
              </Routes>
            </Router>
          </AuthProvider>
        </SnackbarProvider>
      </I18nProvider>
    </ThemeProvider>
  )
}

export default App
