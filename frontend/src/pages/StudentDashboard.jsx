import { useState } from 'react';
import { LogOut, GraduationCap, Calendar, Bell, BookOpen, Clock, Award, Star, Plus } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';

export default function StudentDashboard({ onLogout, user, theme }) {
  const [notificationOpen, setNotificationOpen] = useState(false);

  return (
    <div className="min-h-screen flex flex-col pt-10 px-8 pb-20 max-w-7xl mx-auto text-[var(--text-primary)] relative z-10 transition-colors duration-500">
      
      {/* Top Nav */}
      <motion.header 
        initial={{ opacity: 0, y: -20 }}
        animate={{ opacity: 1, y: 0 }}
        className="glass-card p-6 flex justify-between items-center mb-12 border-[var(--glass-border)] relative overflow-hidden"
      >
        <div className={`absolute top-0 right-0 w-64 h-full ${theme === 'dark' ? 'bg-emerald/5' : 'bg-emerald/10'} -mr-32 blur-3xl pointer-events-none`} />
        <div className="flex items-center gap-6">
          <div className="w-16 h-16 bg-gradient-to-br from-emerald to-emerald-dark border border-emerald/50 rounded-2xl flex items-center justify-center text-white text-3xl font-black shadow-lg shadow-emerald/20 ring-4 ring-emerald/5">
            {user.name.charAt(0).toUpperCase()}
          </div>
          <div>
            <h1 className="text-3xl font-black tracking-tight italic">Excellence <span className="text-emerald">Portal</span></h1>
            <p className="text-sm font-bold text-[var(--text-secondary)] tracking-[0.2em] uppercase mt-1">Student: {user.name} • <span className="text-emerald-light">{user.roll_no}</span></p>
          </div>
        </div>
        <div className="flex items-center gap-4">
           <div className="hidden md:flex flex-col items-end mr-4">
             <span className="text-[10px] font-black uppercase text-[var(--text-secondary)] tracking-widest">Enrollment Status</span>
             <span className="text-xs font-bold text-emerald uppercase flex items-center gap-1"><Star className="w-3 h-3 fill-emerald" /> Premium Member</span>
           </div>
           
           <div className="relative">
              <button 
                onClick={() => setNotificationOpen(!notificationOpen)}
                className="p-3 bg-[var(--panel-bg)] border border-[var(--glass-border)] rounded-2xl hover:bg-emerald/10 transition-colors relative"
              >
                <Bell className="w-5 h-5 text-[var(--text-secondary)]" />
                <span className="absolute top-2.5 right-2.5 w-2 h-2 bg-emerald rounded-full border-2 border-[var(--bg)]" />
              </button>
              <AnimatePresence>
                {notificationOpen && (
                  <motion.div 
                    initial={{ opacity: 0, y: 10, scale: 0.95 }}
                    animate={{ opacity: 1, y: 0, scale: 1 }}
                    exit={{ opacity: 0, y: 10, scale: 0.95 }}
                    className="absolute right-0 mt-4 w-80 glass-card p-6 z-50 border-[var(--glass-border)] shadow-2xl"
                  >
                    <div className="flex items-center justify-between mb-4">
                       <h4 className="text-xs font-black uppercase tracking-[0.2em] text-emerald">Journals</h4>
                       <span className="text-[9px] font-bold text-[var(--text-secondary)]">New Update</span>
                    </div>
                    <div className="p-3 bg-white/5 rounded-xl border border-white/5 hover:border-emerald/30 transition-colors">
                       <p className="text-xs font-bold italic">The library now supports digital module lending for CS101.</p>
                       <p className="text-[9px] text-[var(--text-secondary)] mt-1 uppercase font-bold tracking-widest">10m ago</p>
                    </div>
                  </motion.div>
                )}
              </AnimatePresence>
           </div>

           <button onClick={onLogout} className="btn-secondary flex items-center gap-2 group px-6">
             <LogOut className="w-4 h-4 group-hover:translate-x-1 transition-transform" /> Sign Out
           </button>
        </div>
      </motion.header>

      {/* Main Content */}
      <main className="flex-1 grid grid-cols-1 lg:grid-cols-3 gap-12 transition-colors duration-500">
        
        {/* Left Column */}
        <div className="lg:col-span-2 space-y-12">
          
          <section>
            <div className="flex items-center justify-between mb-8">
              <h2 className="text-2xl font-black tracking-tight flex items-center gap-4">
                 <div className="p-2 bg-emerald/10 rounded-xl border border-emerald/20"><GraduationCap className="text-emerald w-6 h-6" /></div>
                 Journey Progress
              </h2>
            </div>
            
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              {[
                { code: 'CS101', name: 'Intro to Computer Science', desc: 'Fundamental concepts of programming and computational thinking.', credits: 3, progress: 65, color: '#10b981' },
                { code: 'MA202', name: 'Advanced Engineering Math', desc: 'Complex analysis, differential equations and linear algebra foundations.', credits: 4, progress: 40, color: '#f59e0b' }
              ].map((course, i) => (
                <motion.div 
                  key={i}
                  initial={{ opacity: 0, scale: 0.98 }}
                  animate={{ opacity: 1, scale: 1 }}
                  whileHover={{ y: -5 }}
                  className="glass-card p-8 flex flex-col border-[var(--glass-border)] group relative overflow-hidden"
                >
                  <div className="absolute top-0 right-0 p-4 opacity-5 group-hover:opacity-20 transition-opacity">
                     <BookOpen className="w-24 h-24" />
                  </div>
                  <span className="text-[10px] font-black uppercase tracking-[0.2em] text-emerald mb-3">{course.code} • {course.credits} Credits</span>
                  <h3 className="text-xl font-black mb-3 group-hover:text-emerald transition-colors">{course.name}</h3>
                  <p className="text-xs font-medium text-[var(--text-secondary)] mb-8 leading-relaxed italic">{course.desc}</p>
                  
                  <div className="mt-auto space-y-4">
                    <div className="flex justify-between items-end text-[10px] font-black uppercase tracking-widest text-[var(--text-secondary)]">
                      <span>Module Progress</span>
                      <span className="text-[var(--text-primary)]">{course.progress}%</span>
                    </div>
                    <div className="h-1.5 w-full bg-[var(--panel-bg)] rounded-full overflow-hidden border border-[var(--glass-border)]">
                      <motion.div 
                        initial={{ width: 0 }}
                        animate={{ width: `${course.progress}%` }}
                        transition={{ duration: 1.5, ease: "easeOut" }}
                        className="h-full bg-gradient-to-r from-emerald-dark to-emerald shadow-[0_0_8px_#10b981]" 
                      />
                    </div>
                    <button className="w-full py-3 bg-[var(--panel-bg)] border border-[var(--glass-border)] rounded-xl text-[10px] font-bold uppercase tracking-widest text-[var(--text-secondary)] hover:bg-emerald hover:border-emerald hover:text-white transition-all">Launch Workspace</button>
                  </div>
                </motion.div>
              ))}
              
              <motion.div 
                whileHover={{ scale: 1.01 }}
                className="glass-card p-8 border-dashed border-2 border-emerald/20 bg-transparent hover:bg-emerald/5 transition-all flex flex-col items-center justify-center text-center cursor-pointer min-h-[280px] group"
              >
                <div className="w-16 h-16 bg-[var(--panel-bg)] border border-[var(--glass-border)] rounded-2xl flex items-center justify-center mb-4 group-hover:border-emerald/30 group-hover:scale-110 transition-all">
                  <Plus className="w-8 h-8 text-emerald" />
                </div>
                <h3 className="font-black uppercase tracking-tight text-lg italic">Expand Knowledge</h3>
                <p className="text-xs font-bold text-[var(--text-secondary)] mt-2 uppercase tracking-widest">Enroll in modules</p>
              </motion.div>
            </div>
          </section>

          <section>
            <h2 className="text-2xl font-black tracking-tight mb-8 flex items-center gap-4">
               <div className="p-2 bg-gold/10 rounded-xl border border-gold/20"><Calendar className="text-gold w-6 h-6" /></div>
               Upcoming Milestones
            </h2>
            <div className="glass-card p-0 overflow-hidden text-sm border-[var(--glass-border)]">
              {[
                { title: 'CS101 Midterm Examination', detail: 'Main Hall • 10:00 AM', day: '12', month: 'APR', type: 'Exam', color: '#f43f5e' },
                { title: 'Math Assignment 03 Deadline', detail: 'Digital Submission Portal', day: '15', month: 'APR', type: 'Project', color: '#f59e0b' }
              ].map((m, i) => (
                <motion.div 
                  key={i}
                  initial={{ opacity: 0, x: -20 }}
                  animate={{ opacity: 1, x: 0 }}
                  className="p-6 border-b border-[var(--glass-border)] hover:bg-[var(--glass-border)] flex gap-6 items-center transition-all group"
                >
                  <div className="text-center w-16 h-16 bg-[var(--panel-bg)] rounded-2xl border border-[var(--glass-border)] flex flex-col items-center justify-center group-hover:border-emerald/30 transition-all">
                    <span className="block text-[8px] text-[var(--text-secondary)] font-black uppercase tracking-tighter leading-none">{m.month}</span>
                    <span className="block text-2xl font-black mt-1 leading-none">{m.day}</span>
                  </div>
                  <div className="flex-1">
                    <div className="flex items-center gap-2 mb-1">
                      <span className="text-[8px] font-black uppercase py-0.5 px-2 rounded bg-white/5 border border-white/10 text-slate-500 tracking-widest" style={{ color: m.color, borderColor: `${m.color}20`, backgroundColor: `${m.color}10` }}>{m.type}</span>
                    </div>
                    <h4 className="font-bold group-hover:text-emerald transition-colors">{m.title}</h4>
                    <p className="text-[10px] text-[var(--text-secondary)] font-bold uppercase tracking-widest mt-1 italic leading-none">{m.detail}</p>
                  </div>
                </motion.div>
              ))}
            </div>
          </section>

        </div>

        {/* Status Hub */}
        <aside className="space-y-12">
          <section className="glass-card p-8 border-[var(--glass-border)] relative overflow-hidden">
            <h2 className="text-xl font-extrabold mb-6 flex items-center gap-3">
              <Bell className="text-emerald w-5 h-5 animate-bounce" /> Bulletins
            </h2>
            <div className="space-y-6">
              {[
                { tag: 'Sync', msg: 'Your academic workspace has been successfully migrated to the new Enlightenment Portal.', time: '2h ago' }
              ].map((item, i) => (
                <div key={i} className="pb-6 border-b border-[var(--glass-border)] last:border-0 last:pb-0">
                  <div className="flex items-center gap-2 mb-3">
                    <span className="text-[8px] font-black uppercase tracking-widest px-2 py-1 bg-emerald/10 border border-emerald/20 text-emerald rounded-md">{item.tag}</span>
                    <span className="text-[10px] text-[var(--text-secondary)] font-bold uppercase tracking-widest leading-none">{item.time}</span>
                  </div>
                  <p className="text-xs font-medium text-[var(--text-secondary)] leading-relaxed italic">"{item.msg}"</p>
                </div>
              ))}
            </div>
          </section>

          <section className="glass-card p-8 border-[var(--glass-border)] relative overflow-hidden">
             <h2 className="text-xl font-extrabold mb-6 flex items-center gap-3 italic">
               <Clock className="text-gold w-5 h-5" /> Activity
             </h2>
             <div className="space-y-4">
                <div className="flex gap-4 items-center">
                  <div className="w-2 h-2 rounded-full bg-emerald shadow-[0_0_8px_#10b981]" />
                  <div className="flex-1">
                     <p className="text-xs font-bold">Workspace Established</p>
                     <p className="text-[9px] font-bold text-[var(--text-secondary)] uppercase tracking-widest mt-0.5">Today • 10:45 AM</p>
                  </div>
                </div>
             </div>
          </section>
        </aside>

      </main>

    </div>
  );
}
