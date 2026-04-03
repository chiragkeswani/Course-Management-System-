import { useState, useEffect } from 'react';
import { api } from '../api';
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell } from 'recharts';
import { Users, BookOpen, GraduationCap, LayoutDashboard, LogOut, Search, Plus, Bell, Settings as SettingsIcon, Sun, Moon, Info, X, CheckCircle, Calendar, ChevronRight, UserCheck } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';

export default function AdminDashboard({ onLogout, user, theme, setTheme }) {
  const [activeTab, setActiveTab] = useState('Overview');
  const [stats, setStats] = useState({ students: 0, courses: 0, enrollments: 0 });
  const [distro, setDistro] = useState([]);
  const [courses, setCourses] = useState([]);
  const [students, setStudents] = useState([]);
  const [search, setSearch] = useState('');
  const [notificationOpen, setNotificationOpen] = useState(false);
  const [modalType, setModalType] = useState(null); // 'course' | 'student'

  // Attendance State
  const [selectedCourse, setSelectedCourse] = useState(null);
  const [selectedDate, setSelectedDate] = useState(new Date().toISOString().split('T')[0]);
  const [attendanceList, setAttendanceList] = useState([]);
  const [savingAttendance, setSavingAttendance] = useState(false);

  const tabs = ['Overview', 'Courses', 'Students', 'Attendance', 'Settings'];

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      const [statsRes, distroRes, coursesRes, studentsRes] = await Promise.all([
        api.get('/dashboard/stats'),
        api.get('/dashboard/distribution'),
        api.get('/courses'),
        api.get('/students')
      ]);
      setStats(statsRes.data);
      setDistro(distroRes.data);
      setCourses(coursesRes.data);
      setStudents(studentsRes.data);
    } catch (e) {
      console.error(e);
    }
  };

  const loadAttendance = async (courseId, date) => {
    try {
      const [studentsRes, attendanceRes] = await Promise.all([
        api.get(`/courses/${courseId}/students`),
        api.get(`/attendance?course_id=${courseId}&date=${date}`)
      ]);
      
      const students = studentsRes.data;
      const statuses = attendanceRes.data;
      
      const list = students.map(s => ({
        ...s,
        status: statuses[s.id] || 'present' // Default to present if no record
      }));
      setAttendanceList(list);
    } catch (e) {
      console.error(e);
    }
  };

  const handleUpdateStatus = (studentId, newStatus) => {
    setAttendanceList(prev => prev.map(item => 
      item.id === studentId ? { ...item, status: newStatus } : item
    ));
  };

  const handleSaveAttendance = async () => {
    if (!selectedCourse) return;
    setSavingAttendance(true);
    try {
      await api.post('/attendance', {
        course_id: selectedCourse.id,
        date: selectedDate,
        records: attendanceList.map(a => ({ student_id: a.id, status: a.status }))
      });
      setSavingAttendance(false);
      // Flash success would be nice here
    } catch (e) {
      console.error(e);
      setSavingAttendance(false);
    }
  };

  const filteredCourses = courses.filter(c => c.name.toLowerCase().includes(search.toLowerCase()) || c.code.toLowerCase().includes(search.toLowerCase()));
  const filteredStudents = students.filter(s => s.name.toLowerCase().includes(search.toLowerCase()) || s.roll_no.toLowerCase().includes(search.toLowerCase()));

  return (
    <div className="min-h-screen flex text-[var(--text-primary)] relative z-10 transition-colors duration-500">
      {/* Sidebar */}
      <aside className="w-72 p-6 flex flex-col h-screen fixed sticky top-0 bg-[var(--panel-bg)] backdrop-blur-3xl border-r border-[var(--glass-border)] transition-colors duration-500">
        <div className="flex items-center gap-4 mb-12 px-2">
          <motion.div 
            whileHover={{ rotate: 10 }}
            className={`w-12 h-12 rounded-2xl flex items-center justify-center shadow-lg border ring-4 ring-emerald/5 transition-all
              ${theme === 'dark' ? 'bg-gradient-to-br from-emerald to-emerald-dark shadow-emerald/20 border-emerald/30' : 'bg-emerald border-emerald-light/30 shadow-emerald/10'}`}
          >
            <LayoutDashboard className="w-7 h-7 text-white" />
          </motion.div>
          <div>
            <h1 className="text-xl font-black tracking-tight uppercase italic leading-none">Prestige</h1>
            <p className="text-[10px] font-bold text-emerald tracking-[0.2em] uppercase mt-1">Admin Panel</p>
          </div>
        </div>
        
        <nav className="flex-1 space-y-3 overflow-y-auto pr-2">
          {tabs.map((tab) => (
            <button
              key={tab}
              onClick={() => setActiveTab(tab)}
              className={`w-full flex items-center justify-between px-5 py-4 rounded-2xl font-bold transition-all relative group overflow-hidden ${
                activeTab === tab ? 'text-emerald-light' : 'text-[var(--text-secondary)] hover:text-[var(--text-primary)]'
              }`}
            >
              <div className="flex items-center gap-4 relative z-10">
                {tab === 'Overview' && <LayoutDashboard className="w-5 h-5" />}
                {tab === 'Courses' && <BookOpen className="w-5 h-5" />}
                {tab === 'Students' && <Users className="w-5 h-5" />}
                {tab === 'Attendance' && <Calendar className="w-5 h-5" />}
                {tab === 'Settings' && <SettingsIcon className="w-5 h-5" />}
                <span className="text-sm tracking-wide">{tab}</span>
              </div>
              {activeTab === tab && (
                <>
                  <motion.div layoutId="nav-glow" className="absolute inset-0 bg-emerald/10 border border-emerald/20 rounded-2xl" />
                  <motion.div layoutId="nav-line" className="absolute left-0 w-1.5 h-6 bg-emerald rounded-r-full" />
                </>
              )}
            </button>
          ))}
        </nav>

        <div className="mt-auto pt-6">
          <div className="glass-card p-5 border-[var(--glass-border)] mb-6">
            <div className="flex items-center gap-4 mb-4">
              <div className="w-10 h-10 bg-gold/10 rounded-full flex items-center justify-center border border-gold/30">
                <span className="text-gold font-black text-sm">{user.name.charAt(0).toUpperCase()}</span>
              </div>
              <div>
                <p className="text-sm font-bold truncate max-w-[120px]">{user.name}</p>
                <p className="text-[10px] text-[var(--text-secondary)] uppercase tracking-widest font-black">Super Admin</p>
              </div>
            </div>
            <button onClick={onLogout} className="w-full flex items-center justify-center gap-2 py-3 text-xs font-bold text-[var(--text-secondary)] hover:text-danger hover:bg-danger/10 border border-[var(--glass-border)] rounded-xl transition-all uppercase tracking-widest">
              <LogOut className="w-4 h-4" />
              Sign Out
            </button>
          </div>
        </div>
      </aside>

      {/* Main Content Area */}
      <main className="flex-1 p-10 max-w-7xl mx-auto w-full transition-colors duration-500">
        <header className="flex justify-between items-center mb-12">
          <div>
            <motion.h2 
              initial={{ opacity: 0, x: -20 }}
              animate={{ opacity: 1, x: 0 }}
              className="text-4xl font-extrabold tracking-tight"
            >
              Academic <span className="text-emerald">Pulse</span>
            </motion.h2>
            <p className="text-[var(--text-secondary)] font-medium mt-1 uppercase tracking-widest text-[10px]">Real-time system insight dashboard</p>
          </div>
          <div className="flex items-center gap-5">
            <div className="relative">
              <Search className="absolute left-4 top-1/2 -translate-y-1/2 w-4 h-4 text-[var(--text-secondary)]" />
              <input 
                type="text" 
                placeholder="Global search system..." 
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                className="bg-[var(--panel-bg)] backdrop-blur-md border border-[var(--glass-border)] rounded-2xl pl-12 pr-6 py-3 text-sm focus:outline-none focus:ring-2 focus:ring-emerald/50 focus:border-transparent transition-all w-64"
              />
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
                       <h4 className="text-xs font-black uppercase tracking-[0.2em] text-emerald">System Bulletins</h4>
                       <span className="text-[9px] font-bold text-[var(--text-secondary)]">2 New</span>
                    </div>
                    <div className="space-y-4">
                       <div className="p-3 bg-white/5 rounded-xl border border-white/5 hover:border-emerald/30 transition-colors">
                          <p className="text-xs font-bold leading-tight italic">"The Attendance Marking Portal is now live and synchronized."</p>
                          <p className="text-[9px] text-[var(--text-secondary)] mt-1 uppercase font-bold tracking-widest">Just now</p>
                       </div>
                    </div>
                  </motion.div>
                )}
              </AnimatePresence>
            </div>
            <button 
              onClick={() => setActiveTab('Settings')}
              className={`p-3 border rounded-2xl transition-all ${activeTab === 'Settings' ? 'bg-emerald/10 border-emerald/30' : 'bg-[var(--panel-bg)] border-[var(--glass-border)] hover:bg-emerald/10'}`}
            >
               <SettingsIcon className={`w-5 h-5 ${activeTab === 'Settings' ? 'text-emerald' : 'text-[var(--text-secondary)]'}`} />
            </button>
          </div>
        </header>

        <AnimatePresence mode="wait">
          {activeTab === 'Overview' && (
            <motion.div 
              key="overview"
              initial={{ opacity: 0, scale: 0.98 }}
              animate={{ opacity: 1, scale: 1 }}
              exit={{ opacity: 0, scale: 0.98 }}
              className="space-y-10"
            >
              {/* Prestige Stats Cards */}
              <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
                {[
                  { label: 'Registered Students', val: stats.students, icon: Users, color: '#10b981' },
                  { label: 'Active Courses', val: stats.courses, icon: BookOpen, color: '#f59e0b' },
                  { label: 'Enrollments', val: stats.enrollments, icon: GraduationCap, color: '#3b82f6' },
                ].map((s, i) => (
                  <motion.div 
                    key={i}
                    initial={{ opacity: 0, y: 20 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ delay: i * 0.1 }}
                    whileHover={{ y: -5 }}
                    className="glass-card p-8 flex flex-col justify-between border-[var(--glass-border)] group relative overflow-hidden"
                  >
                    <div className="absolute top-0 right-0 w-32 h-32 bg-white/5 rounded-full -mr-16 -mt-16 blur-3xl group-hover:bg-emerald/5 transition-colors" />
                    <div className="flex items-center justify-between mb-6">
                      <h3 className="text-[var(--text-secondary)] font-bold uppercase tracking-widest text-[10px]">{s.label}</h3>
                      <div className="p-3 bg-white/5 rounded-2xl border border-white/10 group-hover:border-emerald/30 transition-all">
                        <s.icon className="w-6 h-6" style={{ color: s.color }} />
                      </div>
                    </div>
                    <div>
                      <p className="text-5xl font-black tracking-tighter mb-2">{s.val}</p>
                      <div className="flex items-center gap-2">
                        <span className="text-[10px] py-1 px-2 bg-emerald/10 text-emerald font-black rounded-lg uppercase">System Sync</span>
                        <span className="text-[10px] text-[var(--text-secondary)] font-bold uppercase">Realtime data</span>
                      </div>
                    </div>
                  </motion.div>
                ))}
              </div>

              <div className="glass-card p-10 mt-10 border-[var(--glass-border)] relative overflow-hidden">
                <div className="flex items-center justify-between mb-10">
                  <div>
                    <h3 className="text-2xl font-black tracking-tight">Demand distribution</h3>
                    <p className="text-[var(--text-secondary)] text-xs font-medium uppercase tracking-widest mt-1">Enrollment density by course module</p>
                  </div>
                </div>
                <div className="h-[400px] w-full">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={distro} margin={{ top: 20, right: 30, left: 0, bottom: 0 }}>
                      <defs>
                        <linearGradient id="barGradient" x1="0" y1="0" x2="0" y2="1">
                          <stop offset="0%" stopColor="#10b981" stopOpacity={0.8}/>
                          <stop offset="100%" stopColor="#047857" stopOpacity={0.2}/>
                        </linearGradient>
                      </defs>
                      <XAxis dataKey="name" stroke="#64748b" fontSize={10} fontWeight={700} strokeWidth={0} tickLine={false} dy={10} axisLine={false} />
                      <YAxis stroke="#64748b" fontSize={10} fontWeight={700} strokeWidth={0} axisLine={false} tickLine={false} />
                      <Tooltip 
                        cursor={{ fill: 'rgba(255,255,255,0.02)', radius: 12 }}
                        contentStyle={{ backgroundColor: theme === 'dark' ? '#0f172a' : '#fff', border: '1px solid var(--glass-border)', borderRadius: '16px', color: 'var(--text-primary)' }}
                        itemStyle={{ color: '#10b981', fontWeight: 800, fontSize: '12px' }}
                      />
                      <Bar dataKey="value" fill="url(#barGradient)" radius={[8, 8, 8, 8]} barSize={24} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </div>
            </motion.div>
          )}

          {(activeTab === 'Courses' || activeTab === 'Students') && (
            <motion.div 
              key="table"
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -20 }}
              className="glass-card overflow-hidden border-[var(--glass-border)]"
            >
              <div className="p-8 border-b border-[var(--glass-border)] flex justify-between items-center bg-white/[0.02]">
                <div>
                  <h2 className="text-2xl font-black tracking-tight leading-none">{activeTab} Repository</h2>
                  <p className="text-[10px] text-[var(--text-secondary)] uppercase tracking-widest font-black mt-2">Manage and monitor academic base records</p>
                </div>
                <button 
                  onClick={() => setModalType(activeTab === 'Courses' ? 'course' : 'student')}
                  className={`${activeTab === 'Courses' ? 'btn-primary' : 'btn-gold'} flex items-center gap-2 group`}
                >
                   <Plus className="w-5 h-5 transition-transform group-hover:rotate-90" />
                   Add New {activeTab === 'Courses' ? 'Module' : 'Candidate'}
                </button>
              </div>
              
              <div className="overflow-x-auto">
                <table className="w-full text-left text-sm">
                  <thead className="bg-black/10 text-[var(--text-secondary)]">
                    <tr>
                      {activeTab === 'Courses' ? (
                        <>
                          <th className="px-8 py-5 font-black uppercase tracking-[0.2em] text-[10px]">Reference</th>
                          <th className="px-8 py-5 font-black uppercase tracking-[0.2em] text-[10px]">Module Title</th>
                          <th className="px-8 py-5 font-black uppercase tracking-[0.2em] text-[10px]">Weightage</th>
                        </>
                      ) : (
                        <>
                          <th className="px-8 py-5 font-black uppercase tracking-[0.2em] text-[10px]">Identity</th>
                          <th className="px-8 py-5 font-black uppercase tracking-[0.2em] text-[10px]">Full Name</th>
                          <th className="px-8 py-5 font-black uppercase tracking-[0.2em] text-[10px]">Corporate Email</th>
                        </>
                      )}
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-[var(--glass-border)]">
                    {activeTab === 'Courses' ? filteredCourses.map(c => (
                      <tr key={c.id} className="hover:bg-[var(--glass-border)] transition-all group cursor-pointer" onClick={() => { setSelectedCourse(c); setActiveTab('Attendance'); loadAttendance(c.id, selectedDate); }}>
                        <td className="px-8 py-6 font-black text-emerald tracking-wide">{c.code}</td>
                        <td className="px-8 py-6 font-bold group-hover:text-emerald transition-colors">{c.name}</td>
                        <td className="px-8 py-6">
                           <span className="py-1 px-3 bg-white/5 border border-white/10 rounded-lg font-black text-[10px] text-[var(--text-secondary)] uppercase">{c.credits} Credits</span>
                        </td>
                      </tr>
                    )) : filteredStudents.map(s => (
                      <tr key={s.id} className="hover:bg-[var(--glass-border)] transition-all group">
                        <td className="px-8 py-6 font-bold text-gold tracking-wide">{s.roll_no}</td>
                        <td className="px-8 py-6">
                          <div className="flex items-center gap-4">
                            <div className="w-10 h-10 rounded-2xl bg-gradient-to-br from-white/5 to-white/10 border border-white/10 flex items-center justify-center font-black text-xs ring-1 ring-white/5 group-hover:border-emerald/30 group-hover:from-emerald/10 transition-all font-mono">
                               {s.name.charAt(0).toUpperCase()}
                            </div>
                            <span className="font-bold group-hover:text-emerald transition-colors tracking-tight">{s.name}</span>
                          </div>
                        </td>
                        <td className="px-8 py-6 font-medium text-[var(--text-secondary)] lowercase">{s.email || '-'}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </motion.div>
          )}

          {activeTab === 'Attendance' && (
            <motion.div 
              key="attendance"
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -20 }}
              className="space-y-10"
            >
              <div className="glass-card p-10 border-[var(--glass-border)]">
                <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-8 mb-10">
                  <div>
                    <h3 className="text-2xl font-black tracking-tight italic">Attendance Enlightenment</h3>
                    <p className="text-[var(--text-secondary)] text-[10px] font-black uppercase tracking-[0.2em] mt-2">Module-specific presence verification space</p>
                  </div>
                  <div className="flex gap-4">
                     <div className="space-y-2">
                        <label className="text-[9px] font-black uppercase text-emerald tracking-widest ml-1">Target Date</label>
                        <input 
                          type="date" 
                          value={selectedDate} 
                          onChange={(e) => { setSelectedDate(e.target.value); if(selectedCourse) loadAttendance(selectedCourse.id, e.target.value); }}
                          className="glass-input py-2 text-xs"
                        />
                     </div>
                     <div className="space-y-2">
                        <label className="text-[9px] font-black uppercase text-emerald tracking-widest ml-1">Active Module</label>
                        <select 
                          value={selectedCourse?.id || ''} 
                          onChange={(e) => { 
                            const course = courses.find(c => c.id === parseInt(e.target.value));
                            setSelectedCourse(course);
                            if(course) loadAttendance(course.id, selectedDate);
                          }}
                          className="glass-input py-2 text-xs min-w-[200px]"
                        >
                          <option value="">Select a Course...</option>
                          {courses.map(c => <option key={c.id} value={c.id}>{c.code} - {c.name}</option>)}
                        </select>
                     </div>
                  </div>
                </div>

                {!selectedCourse ? (
                  <div className="py-20 flex flex-col items-center justify-center text-center border-2 border-dashed border-[var(--glass-border)] rounded-3xl">
                     <div className="w-16 h-16 bg-white/5 rounded-full flex items-center justify-center mb-6">
                        <Calendar className="w-8 h-8 text-[var(--text-secondary)] opacity-40" />
                     </div>
                     <h4 className="text-lg font-bold text-[var(--text-secondary)]">Please select an academic module to begin marking</h4>
                     <p className="text-xs text-[var(--text-secondary)] mt-1 uppercase tracking-widest">Attendance records are synchronized per module</p>
                  </div>
                ) : (
                  <div className="space-y-8">
                    <div className="flex justify-between items-center">
                       <button 
                        onClick={() => setAttendanceList(prev => prev.map(a => ({...a, status: 'present'})))}
                        className="text-[10px] font-black uppercase tracking-widest text-emerald hover:underline"
                       >
                         Shortcut: Mark All Present
                       </button>
                       <p className="text-[10px] font-bold text-[var(--text-secondary)] uppercase">Verified records for: <span className="text-emerald">{selectedCourse.code}</span></p>
                    </div>

                    <div className="overflow-hidden rounded-2xl border border-[var(--glass-border)]">
                      <table className="w-full text-left text-sm">
                        <thead className="bg-black/10 text-[var(--text-secondary)]">
                          <tr>
                            <th className="px-8 py-4 font-black uppercase tracking-widest text-[9px]">Identity</th>
                            <th className="px-8 py-4 font-black uppercase tracking-widest text-[9px]">Full Name</th>
                            <th className="px-8 py-4 font-black uppercase tracking-widest text-[9px] text-right">Verification Status</th>
                          </tr>
                        </thead>
                        <tbody className="divide-y divide-[var(--glass-border)] bg-black/5">
                          {attendanceList.length === 0 ? (
                            <tr><td colSpan="3" className="px-8 py-10 text-center text-xs text-[var(--text-secondary)]">No students enrolled in this module yet.</td></tr>
                          ) : attendanceList.map(a => (
                            <tr key={a.id} className="hover:bg-white/[0.02] transition-all group">
                              <td className="px-8 py-4 font-bold text-gold text-xs">{a.roll_no}</td>
                              <td className="px-8 py-4">
                                <span className="font-bold group-hover:text-emerald transition-colors">{a.name}</span>
                              </td>
                              <td className="px-8 py-4">
                                <div className="flex justify-end gap-2">
                                  {['present', 'absent', 'late'].map(status => (
                                    <button
                                      key={status}
                                      onClick={() => handleUpdateStatus(a.id, status)}
                                      className={`px-3 py-1.5 rounded-lg text-[8px] font-black uppercase tracking-widest transition-all border
                                        ${a.status === status 
                                          ? (status === 'present' ? 'bg-emerald text-white border-emerald shadow-[0_0_10px_rgba(16,185,129,0.4)]' : 
                                             status === 'absent' ? 'bg-danger text-white border-danger shadow-[0_0_10px_rgba(244,63,94,0.4)]' : 
                                             'bg-gold text-white border-gold shadow-[0_0_10px_rgba(245,158,11,0.4)]')
                                          : 'bg-transparent border-[var(--glass-border)] text-[var(--text-secondary)] hover:border-emerald/30 hover:text-emerald'}`}
                                    >
                                      {status}
                                    </button>
                                  ))}
                                </div>
                              </td>
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>

                    <div className="pt-6 flex justify-end">
                      <button 
                        onClick={handleSaveAttendance}
                        disabled={savingAttendance || attendanceList.length === 0}
                        className="btn-primary flex items-center gap-3 group min-w-[200px] justify-center"
                      >
                         {savingAttendance ? <Sparkles className="w-5 h-5 animate-spin" /> : <UserCheck className="w-5 h-5 group-hover:scale-110 transition-transform" />}
                         {savingAttendance ? 'Synchronizing...' : 'Sync Portal Attendance'}
                      </button>
                    </div>
                  </div>
                )}
              </div>
            </motion.div>
          )}

          {activeTab === 'Settings' && (
             <motion.div 
               key="settings"
               initial={{ opacity: 0, y: 20 }}
               animate={{ opacity: 1, y: 0 }}
               exit={{ opacity: 0, y: -20 }}
               className="max-w-4xl space-y-10"
             >
                <div className="glass-card p-10 border-[var(--glass-border)]">
                   <h3 className="text-2xl font-black italic mb-2 tracking-tight">Academic Enlightenment</h3>
                   <p className="text-[var(--text-secondary)] text-sm mb-10 font-bold uppercase tracking-widest flex items-center gap-2">
                      <Info className="w-4 h-4" /> Personalize your administrative digital visual space
                   </p>

                   <div className="flex p-2 bg-[var(--panel-bg)] rounded-3xl border border-[var(--glass-border)] max-w-md">
                      <button 
                         onClick={() => setTheme('dark')}
                         className={`flex-1 flex items-center justify-center gap-4 py-4 rounded-2xl transition-all font-black text-xs uppercase italic ${theme === 'dark' ? 'btn-primary' : 'text-[var(--text-secondary)] hover:text-white'}`}
                      >
                         <Moon className="w-5 h-5" /> Dark Space
                      </button>
                      <button 
                         onClick={() => setTheme('light')}
                         className={`flex-1 flex items-center justify-center gap-4 py-4 rounded-2xl transition-all font-black text-xs uppercase italic ${theme === 'light' ? 'btn-gold' : 'text-[var(--text-secondary)] hover:text-white'}`}
                      >
                         <Sun className="w-5 h-5" /> Light Pearl
                      </button>
                   </div>
                </div>
             </motion.div>
          )}
        </AnimatePresence>

        {/* Modal Placeholders */}
        <AnimatePresence>
          {modalType && (
            <div className="fixed inset-0 z-[100] flex items-center justify-center p-4">
              <motion.div 
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                exit={{ opacity: 0 }}
                onClick={() => setModalType(null)}
                className="absolute inset-0 bg-black/60 backdrop-blur-sm"
              />
              <motion.div 
                initial={{ opacity: 0, scale: 0.95, y: 20 }}
                animate={{ opacity: 1, scale: 1, y: 0 }}
                exit={{ opacity: 0, scale: 0.95, y: 20 }}
                className="w-full max-w-[500px] glass-card p-10 relative z-10 border-emerald/20"
              >
                 <button onClick={() => setModalType(null)} className="absolute top-6 right-6 p-2 text-slate-500 hover:text-white transition-colors">
                    <X className="w-6 h-6" />
                 </button>
                 <div className="mb-8">
                   <h3 className="text-2xl font-black tracking-tight italic">Provision {modalType === 'course' ? 'Academic Module' : 'Candidate'}</h3>
                 </div>
                 <div className="space-y-6">
                    <div className="space-y-2">
                       <label className="text-[10px] font-black uppercase text-slate-500 tracking-widest ml-1">Identity Detail</label>
                       <input type="text" className="glass-input w-full" placeholder={modalType === 'course' ? 'Module Code' : 'Candidate Name'} />
                    </div>
                    <button className={`w-full py-4 font-black uppercase tracking-[0.2em] text-xs transition-all ${modalType === 'course' ? 'btn-primary' : 'btn-gold'}`}>Execute Synchronization</button>
                 </div>
              </motion.div>
            </div>
          )}
        </AnimatePresence>
      </main>
    </div>
  );
}
