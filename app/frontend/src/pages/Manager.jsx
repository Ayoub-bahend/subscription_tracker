import React, { useState, useEffect } from 'react'
import { subscriptionsApi } from '../api'
import './Manager.css'

function Manager() {
  const [subscriptions, setSubscriptions] = useState([])
  const [loading, setLoading] = useState(true)
  const [formData, setFormData] = useState({
    name: '',
    price: '',
    billing_cycle: 'Monthly',
    next_billing_date: new Date().toISOString().split('T')[0],
  })

  useEffect(() => {
    loadSubscriptions()
  }, [])

  const loadSubscriptions = async () => {
    try {
      const response = await subscriptionsApi.getAll()
      setSubscriptions(response.data)
    } catch (error) {
      console.error('Erreur lors du chargement des abonnements:', error)
      alert('Erreur lors du chargement des abonnements')
    } finally {
      setLoading(false)
    }
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    try {
      await subscriptionsApi.create(formData)
      setFormData({
        name: '',
        price: '',
        billing_cycle: 'Monthly',
        next_billing_date: new Date().toISOString().split('T')[0],
      })
      loadSubscriptions()
    } catch (error) {
      console.error('Erreur lors de la création:', error)
      alert('Erreur lors de la création de l\'abonnement')
    }
  }

  const handleDelete = async (id) => {
    if (!window.confirm('Êtes-vous sûr de vouloir supprimer cet abonnement ?')) {
      return
    }
    try {
      await subscriptionsApi.delete(id)
      loadSubscriptions()
    } catch (error) {
      console.error('Erreur lors de la suppression:', error)
      alert('Erreur lors de la suppression')
    }
  }

  if (loading) {
    return <div className="manager-container">Chargement...</div>
  }

  return (
    <div className="manager-container">
      <div className="manager-card">
        <h2>Ajouter un Abonnement</h2>
        <form onSubmit={handleSubmit} className="subscription-form">
          <div className="form-group">
            <label>Nom du service</label>
            <input
              type="text"
              value={formData.name}
              onChange={(e) => setFormData({ ...formData, name: e.target.value })}
              required
              placeholder="Ex: Netflix"
            />
          </div>

          <div className="form-group">
            <label>Prix mensuel (€)</label>
            <input
              type="number"
              step="0.01"
              value={formData.price}
              onChange={(e) => setFormData({ ...formData, price: e.target.value })}
              required
              placeholder="Ex: 17.99"
            />
          </div>

          <div className="form-group">
            <label>Périodicité</label>
            <select
              value={formData.billing_cycle}
              onChange={(e) => setFormData({ ...formData, billing_cycle: e.target.value })}
            >
              <option value="Monthly">Mensuel</option>
              <option value="Yearly">Annuel</option>
            </select>
          </div>

          <div className="form-group">
            <label>Date de prochain paiement</label>
            <input
              type="date"
              value={formData.next_billing_date}
              onChange={(e) => setFormData({ ...formData, next_billing_date: e.target.value })}
              required
            />
          </div>

          <button type="submit" className="btn-primary">
            Ajouter l'abonnement
          </button>
        </form>
      </div>

      <div className="manager-card">
        <h2>Liste des Abonnements</h2>
        {subscriptions.length === 0 ? (
          <p className="empty-state">Aucun abonnement enregistré</p>
        ) : (
          <table className="subscriptions-table">
            <thead>
              <tr>
                <th>Nom</th>
                <th>Prix</th>
                <th>Périodicité</th>
                <th>Prochain paiement</th>
                <th>Utilisations</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {subscriptions.map((sub) => (
                <tr key={sub.id}>
                  <td>{sub.name}</td>
                  <td>{sub.price}€</td>
                  <td>{sub.billing_cycle === 'Monthly' ? 'Mensuel' : 'Annuel'}</td>
                  <td>{new Date(sub.next_billing_date).toLocaleDateString('fr-FR')}</td>
                  <td>{sub.usage_count}</td>
                  <td>
                    <button
                      onClick={() => handleDelete(sub.id)}
                      className="btn-delete"
                      title="Supprimer"
                    >
                      🗑️
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  )
}

export default Manager

