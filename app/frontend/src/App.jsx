import React, { useState } from 'react'
import { BrowserRouter as Router, Routes, Route, Link, useLocation } from 'react-router-dom'
import Manager from './pages/Manager'
import QuickTracker from './pages/QuickTracker'
import Dashboard from './pages/Dashboard'
import './App.css'

function Navigation() {
  const location = useLocation()
  
  return (
    <nav className="main-nav">
      <Link 
        to="/manager" 
        className={location.pathname === '/manager' ? 'active' : ''}
      >
        Gestionnaire
      </Link>
      <Link 
        to="/tracker" 
        className={location.pathname === '/tracker' ? 'active' : ''}
      >
        Quick Tracker
      </Link>
      <Link 
        to="/dashboard" 
        className={location.pathname === '/dashboard' ? 'active' : ''}
      >
        Dashboard
      </Link>
    </nav>
  )
}

function App() {
  return (
    <Router>
      <div className="app">
        <header className="app-header">
          <h1>SubTracker</h1>
          <p>Suivez le coût réel de vos abonnements</p>
        </header>
        <Navigation />
        <main className="app-main">
          <Routes>
            <Route path="/" element={<Manager />} />
            <Route path="/manager" element={<Manager />} />
            <Route path="/tracker" element={<QuickTracker />} />
            <Route path="/dashboard" element={<Dashboard />} />
          </Routes>
        </main>
      </div>
    </Router>
  )
}

export default App

