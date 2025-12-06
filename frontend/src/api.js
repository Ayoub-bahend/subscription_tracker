import axios from 'axios'

// Utiliser la variable d'environnement ou fallback sur localhost pour le dev
// En production Docker, VITE_API_URL sera vide et les requêtes passeront par le proxy nginx
const API_BASE_URL = import.meta.env.VITE_API_URL || (import.meta.env.PROD ? '' : 'http://localhost:8000')

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

export const subscriptionsApi = {
  getAll: () => api.get('/subscriptions'),
  create: (data) => api.post('/subscriptions', data),
  delete: (id) => api.delete(`/subscriptions/${id}`),
  increment: (id) => api.post(`/subscriptions/${id}/increment`),
  getDashboard: () => api.get('/dashboard'),
}

export default api

