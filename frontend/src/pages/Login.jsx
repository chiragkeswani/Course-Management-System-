import { useState } from 'react';
import { BookOpen, User, Key, ArrowRight, ShieldCheck, Sparkles, GraduationCap } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';
import { api } from '../api';

export default function Login({ onLogin, theme }) {
  const [role, setRole] = useState('student');
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);

    try {
      const { data } = await api.post('/auth/login', { username, password, role });
      if (data.success) {
        onLogin(data.user);
      }
    } catch (err) {
      setError(err.response?.data?.detail || 'Invalid credentials');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex min-h-screen items-center justify-center p-4 relative z-10">
      {/* Immersive mesh gradient specifically for Login */}
      <div className="absolute inset-0 -z-10 overflow-hidden">
        <div className={`absolute top-[-10%] right-[-10%] w-[70%] h-[70%] rounded-full blur-[120px] animate-pulse ${theme === 'dark' ? 'bg-emerald-dark/10' : 'bg-emerald-light/20'}`} />
        <div className={`absolute bottom-[-10%] left-[-10%] w-[60%] h-[60%] rounded-full blur-[100px] ${theme === 'dark' ? 'bg-gold-dark/5' : 'bg-gold-light/10'}`} />
      </div>

      <motion.div 
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.8, ease: "easeOut" }}
        className="w-full max-w-[440px]"
      >
        <div className="text-center mb-10">
          <motion.div 
            initial={{ scale: 0.8, opacity: 0 }}
            animate={{ scale: 1, opacity: 1 }}
            transition={{ delay: 0.2, duration: 0.5 }}
            className={`inline-flex items-center justify-center p-4 rounded-2xl bg-[var(--panel-bg)] backdrop-blur-xl border border-[var(--glass-border)] shadow-2xl mb-6 relative group transition-colors duration-500`}
          >
            <div className="absolute inset-0 bg-gradient-to-r from-emerald to-gold opacity-10 group-hover:opacity-30 rounded-2xl blur-md transition-opacity duration-500" />
            <GraduationCap className="w-10 h-10 text-emerald relative z-10 drop-shadow-[0_0_8px_rgba(110,231,183,0.3)]" />
          </motion.div>
          <motion.h2 
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ delay: 0.4 }}
            className="text-4xl font-black tracking-tight italic"
          >
            Prestige <span className="text-emerald">CMS</span>
          </motion.h2>
          <motion.p 
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ delay: 0.5 }}
            className="mt-3 text-[10px] text-[var(--text-secondary)] font-black tracking-[0.3em] uppercase"
          >
            Academic Enlightenment Portal
          </motion.p>
        </div>

        <div className="glass-card p-8 sm:p-10 relative overflow-hidden border-[var(--glass-border)] transition-colors duration-500">
          {/* Top highlight bar */}
          <div className="absolute top-0 inset-x-0 h-[2px] bg-gradient-to-r from-transparent via-emerald/40 to-transparent" />

          <div className="flex p-1.5 bg-[var(--panel-bg)] backdrop-blur-md rounded-2xl mb-8 border border-[var(--glass-border)] relative transition-colors duration-500">
            <motion.div 
              layoutId="role-bg"
              className={`absolute inset-y-1.5 w-[calc(50%-4px)] bg-emerald/10 border border-emerald/20 rounded-xl shadow-sm ${role === 'student' ? 'left-1' : 'left-[calc(50%+4px)]'}`}
              transition={{ type: "spring", stiffness: 300, damping: 30 }}
            />
            <button
              onClick={() => setRole('student')}
              className={`relative flex-1 py-3 text-sm font-bold rounded-xl z-10 transition-colors duration-300 ${role === 'student' ? 'text-emerald' : 'text-[var(--text-secondary)] hover:text-emerald/50'}`}
            >
              Student
            </button>
            <button
              onClick={() => setRole('admin')}
              className={`relative flex-1 py-3 text-sm font-bold rounded-xl z-10 transition-colors duration-300 ${role === 'admin' ? 'text-emerald' : 'text-[var(--text-secondary)] hover:text-emerald/50'}`}
            >
              Admin
            </button>
          </div>

          <form onSubmit={handleSubmit} className="space-y-6">
            <AnimatePresence mode="wait">
              {error && (
                <motion.div 
                  initial={{ opacity: 0, height: 0 }}
                  animate={{ opacity: 1, height: 'auto' }}
                  exit={{ opacity: 0, height: 0 }}
                  className="p-3 bg-danger/10 border border-danger/20 rounded-xl text-danger text-xs font-bold text-center flex items-center justify-center gap-2"
                >
                  <ShieldCheck className="w-4 h-4" />
                  {error}
                </motion.div>
              )}
            </AnimatePresence>
            
            <div className="space-y-2">
              <label className="text-[10px] font-black uppercase tracking-[0.2em] text-[var(--text-secondary)] ml-1">
                {role === 'admin' ? 'Administrative Identity' : 'Academic Roll Number'}
              </label>
              <div className="relative group">
                <div className="absolute inset-y-0 left-0 pl-4 flex items-center pointer-events-none text-[var(--text-secondary)] group-focus-within:text-emerald transition-colors">
                  <User className="w-5 h-5" />
                </div>
                <input
                  type="text"
                  value={username}
                  onChange={(e) => setUsername(e.target.value)}
                  required
                  className="glass-input w-full pl-11"
                  placeholder={role === 'admin' ? 'Username' : 'e.g. 2021BCS001'}
                />
              </div>
            </div>

            <div className="space-y-2">
              <label className="text-[10px] font-black uppercase tracking-[0.2em] text-[var(--text-secondary)] ml-1">
                Access Credentials
              </label>
              <div className="relative group">
                <div className="absolute inset-y-0 left-0 pl-4 flex items-center pointer-events-none text-[var(--text-secondary)] group-focus-within:text-emerald transition-colors">
                  <Key className="w-5 h-5" />
                </div>
                <input
                  type="password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  required
                  className="glass-input w-full pl-11"
                  placeholder="Password"
                />
              </div>
            </div>

            <motion.button
              whileHover={{ scale: 1.02 }}
              whileTap={{ scale: 0.98 }}
              type="submit"
              disabled={loading || !username || !password}
              className={`w-full ${role === 'admin' ? 'btn-gold' : 'btn-primary'} disabled:opacity-50 flex items-center justify-center gap-2 border-0`}
            >
              {loading ? (
                <Sparkles className="w-5 h-5 animate-spin" />
              ) : (
                <>
                  Connect to Portal <ArrowRight className="w-5 h-5" />
                </>
              )}
            </motion.button>
          </form>
          
          <p className="mt-8 text-center text-[10px] font-bold text-[var(--text-secondary)] uppercase tracking-widest italic opacity-60">
            {role === 'admin' ? 'Restricted Authorization Required' : 'Secure Student Workspace'}
          </p>
        </div>

        {role === 'admin' && (
          <motion.p 
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            className="mt-6 text-center text-xs text-[var(--text-secondary)] font-medium"
          >
            System Recovery: <span className="text-emerald font-bold">admin / admin123</span>
          </motion.p>
        )}
      </motion.div>
    </div>
  );
}
