import axios from 'axios';

// Fast API via Vite proxy
export const api = axios.create({
  baseURL: '/api',
});

// Helper functions for auth simulation
export const setAuthToken = (user) => {
  if (user) {
    localStorage.setItem('cms_user', JSON.stringify(user));
  } else {
    localStorage.removeItem('cms_user');
  }
};

export const getAuthUser = () => {
  const user = localStorage.getItem('cms_user');
  return user ? JSON.parse(user) : null;
};
