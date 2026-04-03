import { useState, useEffect } from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { getAuthUser, setAuthToken } from './api';

// Pages
import Login from './pages/Login';
import AdminDashboard from './pages/AdminDashboard';
import StudentDashboard from './pages/StudentDashboard';
import Particles from './components/Particles';

function App() {
  const [user, setUser] = useState(getAuthUser());
  const [theme, setTheme] = useState(() => localStorage.getItem('cms-theme') || 'dark');

  useEffect(() => {
    localStorage.setItem('cms-theme', theme);
    const root = window.document.documentElement;
    root.classList.remove('light', 'dark');
    root.classList.add(theme);
  }, [theme]);

  const handleLogin = (userData) => {
    setAuthToken(userData);
    setUser(userData);
  };

  const handleLogout = () => {
    setAuthToken(null);
    setUser(null);
  };

  return (
    <div className={`min-h-screen relative overflow-hidden font-sans selection:bg-emerald/30 selection:text-emerald-light transition-colors duration-500`}>
      <Particles theme={theme} />
      {/* Immersive mesh gradient */}
      <div className="absolute inset-0 -z-20 overflow-hidden">
        <div className={`absolute top-[-10%] right-[-10%] w-[60%] h-[60%] rounded-full blur-[120px] animate-pulse ${theme === 'dark' ? 'bg-emerald-dark/10' : 'bg-emerald-light/20'}`} />
        <div className={`absolute bottom-[-10%] left-[-10%] w-[50%] h-[50%] rounded-full blur-[100px] ${theme === 'dark' ? 'bg-gold-dark/5' : 'bg-gold-light/10'}`} />
        <div className={`absolute top-[20%] left-[10%] w-[40%] h-[40%] rounded-full blur-[80px] ${theme === 'dark' ? 'bg-emerald/5' : 'bg-emerald/10'}`} />
      </div>

      <BrowserRouter>
        <Routes>
          <Route 
            path="/" 
            element={
              user ? (
                user.role === 'admin' ? 
                  <Navigate to="/admin" /> : 
                  <Navigate to="/student" />
              ) : (
                <Login onLogin={handleLogin} theme={theme} />
              )
            } 
          />
          <Route 
            path="/admin/*" 
            element={user?.role === 'admin' ? <AdminDashboard onLogout={handleLogout} user={user} theme={theme} setTheme={setTheme} /> : <Navigate to="/" />} 
          />
          <Route 
            path="/student/*" 
            element={user?.role === 'student' ? <StudentDashboard onLogout={handleLogout} user={user} theme={theme} setTheme={setTheme} /> : <Navigate to="/" />} 
          />
        </Routes>
      </BrowserRouter>
    </div>
  );
}

export default App;
