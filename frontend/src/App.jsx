import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import { AuthProvider, useAuth } from './AuthContext'
import Landing from './pages/Landing'
import Login from './pages/Login'
import Register from './pages/Register'
import Layout from './components/Layout'
import Dashboard from './pages/Dashboard'
import Outbound from './pages/Outbound'
import Generate from './pages/Generate'
import Leads from './pages/Leads'
import Campaigns from './pages/Campaigns'
import Schedule from './pages/Schedule'
import Pricing from './pages/Pricing'
import Settings from './pages/Settings'

function PrivateRoute({ children }) {
  const { user } = useAuth()
  return user ? children : <Navigate to="/login" replace />
}

function PublicOnly({ children }) {
  const { user } = useAuth()
  return user ? <Navigate to="/dashboard" replace /> : children
}

function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/" element={<Landing />} />
          <Route path="/login" element={<PublicOnly><Login /></PublicOnly>} />
          <Route path="/register" element={<PublicOnly><Register /></PublicOnly>} />
          <Route path="/pricing" element={<Pricing />} />

          <Route path="/dashboard" element={
            <PrivateRoute><Layout><Dashboard /></Layout></PrivateRoute>
          } />
          <Route path="/outbound" element={
            <PrivateRoute><Layout><Outbound /></Layout></PrivateRoute>
          } />
          <Route path="/generate" element={
            <PrivateRoute><Layout><Generate /></Layout></PrivateRoute>
          } />
          <Route path="/leads" element={
            <PrivateRoute><Layout><Leads /></Layout></PrivateRoute>
          } />
          <Route path="/campaigns" element={
            <PrivateRoute><Layout><Campaigns /></Layout></PrivateRoute>
          } />
          <Route path="/schedule" element={
            <PrivateRoute><Layout><Schedule /></Layout></PrivateRoute>
          } />
          <Route path="/settings" element={
            <PrivateRoute><Layout><Settings /></Layout></PrivateRoute>
          } />

          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  )
}

export default App
