import React, { useState, useEffect } from 'react'
import { subscriptionsApi } from '../api'
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  BarElement,
  Title,
  Tooltip,
  Legend,
} from 'chart.js'
import { Bar } from 'react-chartjs-2'
import './Dashboard.css'

ChartJS.register(
  CategoryScale,
  LinearScale,
  BarElement,
  Title,
  Tooltip,
  Legend
)

function Dashboard() {
  const [dashboardData, setDashboardData] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    loadDashboard()
    const interval = setInterval(loadDashboard, 5000)
    return () => clearInterval(interval)
  }, [])

  const loadDashboard = async () => {
    try {
      const response = await subscriptionsApi.getDashboard()
      setDashboardData(response.data)
    } catch (error) {
      console.error('Erreur lors du chargement du dashboard:', error)
    } finally {
      setLoading(false)
    }
  }

  if (loading || !dashboardData) {
    return <div className="dashboard-container">Chargement...</div>
  }

  const chartData = {
    labels: dashboardData.subscriptions.map((s) => s.name),
    datasets: [
      {
        label: 'Coût par Utilisation (€)',
        data: dashboardData.subscriptions.map((s) => {
          const cpu = s.usage_count > 0 ? s.price / s.usage_count : s.price
          return parseFloat(cpu.toFixed(2))
        }),
        backgroundColor: dashboardData.subscriptions.map((s) => {
          const cpu = s.usage_count > 0 ? s.price / s.usage_count : s.price
          return cpu > 5 ? 'rgba(239, 68, 68, 0.8)' : 'rgba(34, 197, 94, 0.8)'
        }),
        borderColor: dashboardData.subscriptions.map((s) => {
          const cpu = s.usage_count > 0 ? s.price / s.usage_count : s.price
          return cpu > 5 ? 'rgba(239, 68, 68, 1)' : 'rgba(34, 197, 94, 1)'
        }),
        borderWidth: 2,
      },
    ],
  }

  const chartOptions = {
    responsive: true,
    plugins: {
      legend: {
        display: false,
      },
      title: {
        display: true,
        text: 'Baromètre de Rentabilité',
        font: {
          size: 18,
          weight: 'bold',
        },
        color: 'white',
      },
      tooltip: {
        callbacks: {
          label: function(context) {
            const subscription = dashboardData.subscriptions[context.dataIndex]
            return `Coût/use: ${context.parsed.y}€ | Prix: ${subscription.price}€ | Utilisations: ${subscription.usage_count}`
          },
        },
      },
    },
    scales: {
      y: {
        beginAtZero: true,
        ticks: {
          color: 'white',
          callback: function(value) {
            return value + '€'
          },
        },
        grid: {
          color: 'rgba(255, 255, 255, 0.1)',
        },
      },
      x: {
        ticks: {
          color: 'white',
        },
        grid: {
          color: 'rgba(255, 255, 255, 0.1)',
        },
      },
    },
  }

  return (
    <div className="dashboard-container">
      <div className="kpis-container">
        <div className="kpi-card">
          <div className="kpi-label">Coût Total Mensuel</div>
          <div className="kpi-value">{dashboardData.total_cost}€</div>
        </div>
        <div className="kpi-card">
          <div className="kpi-label">Utilisations Totales</div>
          <div className="kpi-value">{dashboardData.total_usage}</div>
        </div>
      </div>

      <div className="chart-container">
        <div className="chart-wrapper">
          <Bar data={chartData} options={chartOptions} />
        </div>
      </div>

      <div className="top-flop-container">
        <div className="top-flop-card">
          <h3>🏆 Top 3 - Les Plus Rentables</h3>
          {dashboardData.most_valuable.length === 0 ? (
            <p className="empty-list">Aucune donnée disponible</p>
          ) : (
            <ul className="top-list">
              {dashboardData.most_valuable.map((sub, index) => {
                const cpu = sub.usage_count > 0 ? (sub.price / sub.usage_count).toFixed(2) : sub.price.toFixed(2)
                return (
                  <li key={sub.id} className="top-item">
                    <span className="rank">{index + 1}</span>
                    <span className="name">{sub.name}</span>
                    <span className="stats">
                      {cpu}€/use ({sub.usage_count} utilisations)
                    </span>
                  </li>
                )
              })}
            </ul>
          )}
        </div>

        <div className="top-flop-card flop">
          <h3>⚠️ Top 3 - Gaspillage</h3>
          {dashboardData.least_valuable.length === 0 ? (
            <p className="empty-list">Aucune donnée disponible</p>
          ) : (
            <ul className="top-list">
              {dashboardData.least_valuable.map((sub, index) => {
                const cpu = sub.usage_count > 0 ? (sub.price / sub.usage_count).toFixed(2) : sub.price.toFixed(2)
                return (
                  <li key={sub.id} className="top-item waste">
                    <span className="rank">{index + 1}</span>
                    <span className="name">{sub.name}</span>
                    <span className="stats">
                      {cpu}€/use ({sub.usage_count} utilisations)
                    </span>
                  </li>
                )
              })}
            </ul>
          )}
        </div>
      </div>
    </div>
  )
}

export default Dashboard

