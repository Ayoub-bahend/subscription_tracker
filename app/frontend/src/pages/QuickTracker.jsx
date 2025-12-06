import React, { useState, useEffect } from 'react'
import { subscriptionsApi } from '../api'
import './QuickTracker.css'

function QuickTracker() {
  const [subscriptions, setSubscriptions] = useState([])
  const [loading, setLoading] = useState(true)
  const [clickedIds, setClickedIds] = useState(new Set())

  useEffect(() => {
    loadSubscriptions()
    // Recharger toutes les 2 secondes pour voir les mises à jour
    const interval = setInterval(loadSubscriptions, 2000)
    return () => clearInterval(interval)
  }, [])

  const loadSubscriptions = async () => {
    try {
      const response = await subscriptionsApi.getAll()
      setSubscriptions(response.data)
    } catch (error) {
      console.error('Erreur lors du chargement:', error)
    } finally {
      setLoading(false)
    }
  }

  const handleClick = async (id) => {
    // Animation visuelle
    setClickedIds((prev) => new Set(prev).add(id))
    setTimeout(() => {
      setClickedIds((prev) => {
        const newSet = new Set(prev)
        newSet.delete(id)
        return newSet
      })
    }, 300)

    try {
      await subscriptionsApi.increment(id)
      loadSubscriptions()
    } catch (error) {
      console.error('Erreur lors de l\'incrémentation:', error)
      alert('Erreur lors de l\'enregistrement de l\'utilisation')
    }
  }

  const getServiceIcon = (name) => {
    // Retourner la première lettre ou un emoji selon le nom
    const icons = {
      'netflix': '🎬',
      'spotify': '🎵',
      'disney': '🦁',
      'amazon': '📦',
      'adobe': '🎨',
      'gym': '💪',
      'chatgpt': '🤖',
    }
    const lowerName = name.toLowerCase()
    for (const [key, icon] of Object.entries(icons)) {
      if (lowerName.includes(key)) {
        return icon
      }
    }
    return name.charAt(0).toUpperCase()
  }

  const getCostPerUse = (subscription) => {
    if (subscription.usage_count === 0) {
      return subscription.price.toFixed(2)
    }
    return (subscription.price / subscription.usage_count).toFixed(2)
  }

  if (loading) {
    return <div className="tracker-container">Chargement...</div>
  }

  return (
    <div className="tracker-container">
      <h2 className="tracker-title">Quick Tracker</h2>
      <p className="tracker-subtitle">Cliquez sur un service pour enregistrer une utilisation</p>
      
      {subscriptions.length === 0 ? (
        <div className="empty-tracker">
          <p>Aucun abonnement enregistré</p>
          <p className="empty-hint">Ajoutez des abonnements dans l'onglet "Gestionnaire"</p>
        </div>
      ) : (
        <div className="tracker-grid">
          {subscriptions.map((subscription) => {
            const isClicked = clickedIds.has(subscription.id)
            const costPerUse = getCostPerUse(subscription)
            const isExpensive = parseFloat(costPerUse) > 5

            return (
              <div
                key={subscription.id}
                className={`tracker-card ${isClicked ? 'clicked' : ''} ${isExpensive ? 'expensive' : ''}`}
                onClick={() => handleClick(subscription.id)}
              >
                <div className="card-icon">{getServiceIcon(subscription.name)}</div>
                <div className="card-name">{subscription.name.toUpperCase()}</div>
                <div className="card-usage">{subscription.usage_count}</div>
                <div className="card-cost">
                  {costPerUse}€/use
                </div>
              </div>
            )
          })}
        </div>
      )}
    </div>
  )
}

export default QuickTracker

