import React, { useState } from 'react'

function App() {
  const [tasks, setTasks] = useState([]);
  const [name, setName] = useState('');
  const [duration, setDuration] = useState(60);
  const [priority, setPriority] = useState(3);
  const [schedule, setSchedule] = useState(null);
  const [loading, setLoading] = useState(false);

  const addTask = (e) => {
    e.preventDefault();
    if (!name.trim()) return;
    
    const newTask = {
      id: Math.random().toString(36).slice(2, 11),
      name: name,
      duration_minutes: parseInt(duration),
      priority: parseInt(priority),
      fixed_start: null,
      category: "Work"
    };
    
    setTasks([...tasks, newTask]);
    setName('');
  };

  const generatePlan = async () => {
    setLoading(true);
    try {
      const dayStart = new Date();
      dayStart.setHours(8, 0, 0, 0); // 8:00 AM
      
      const dayEnd = new Date();
      dayEnd.setHours(20, 0, 0, 0); // 8:00 PM

      const response = await fetch('http://localhost:8000/schedule', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          tasks: tasks,
          day_start: dayStart.toISOString(),
          day_end: dayEnd.toISOString(),
          break_between_tasks: 10
        })
      });
      
      const data = await response.json();
      setSchedule(data);
    } catch (error) {
      console.error("Error generating plan:", error);
      alert("Check if backend is running!");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="app-container">
      {/* Sidebar: Task Input */}
      <aside className="sidebar">
        <div>
          <h1 className="section-header">Nowe Zadanie</h1>
          <form onSubmit={addTask} style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
            <div className="form-group">
              <label>Co masz do zrobienia?</label>
              <input 
                type="text" 
                placeholder="np. Analiza raportu" 
                value={name}
                onChange={(e) => setName(e.target.value)}
              />
            </div>
            <div className="form-group">
              <label>Czas trwania (min)</label>
              <input 
                type="number" 
                value={duration}
                onChange={(e) => setDuration(e.target.value)}
              />
            </div>
            <div className="form-group">
              <label>Priorytet (1-5)</label>
              <select value={priority} onChange={(e) => setPriority(e.target.value)}>
                <option value="1">1 - Bardzo niski</option>
                <option value="2">2 - Niski</option>
                <option value="3">3 - Średni</option>
                <option value="4">4 - Wysoki</option>
                <option value="5">5 - Krytyczny</option>
              </select>
            </div>
            <button type="submit">Dodaj do listy</button>
          </form>
        </div>

        <div style={{ marginTop: 'auto' }}>
          <h2 className="section-header">Twoje zadania ({tasks.length})</h2>
          <div style={{ maxHeight: '200px', overflowY: 'auto', marginBottom: '1rem' }}>
            {tasks.map(t => (
              <div key={t.id} style={{ fontSize: '0.9rem', padding: '0.5rem 0', borderBottom: '1px solid #eee' }}>
                {t.name} ({t.duration_minutes}m)
              </div>
            ))}
          </div>
          <button 
            className="secondary" 
            style={{ width: '100%' }}
            onClick={generatePlan}
            disabled={tasks.length === 0 || loading}
          >
            {loading ? 'Układanie...' : 'Ułóż plan dnia ✨'}
          </button>
        </div>
      </aside>

      {/* Main Content: Schedule View */}
      <main className="main-content">
        <header>
          <h1>Inteligentny Plan Dnia</h1>
          <p style={{ color: 'var(--text-secondary)' }}>Twój realistyczny rozkład jazdy na dzisiaj.</p>
        </header>

        {!schedule ? (
          <div className="card" style={{ textAlign: 'center', padding: '4rem', color: 'var(--text-secondary)' }}>
            Dodaj zadania i kliknij "Ułóż plan dnia", aby zobaczyć harmonogram.
          </div>
        ) : (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
            {schedule.scheduled_tasks.map((st, index) => {
              const start = new Date(st.start_time).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
              const end = new Date(st.end_time).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
              const pClass = st.task.priority >= 4 ? 'badge-high' : st.task.priority >= 3 ? 'badge-medium' : 'badge-low';
              
              return (
                <div key={index} className="card" style={{ display: 'flex', alignItems: 'center', gap: '1.5rem' }}>
                  <div style={{ minWidth: '80px', fontWeight: '700', color: 'var(--accent-primary)' }}>
                    {start}
                  </div>
                  <div style={{ flex: 1 }}>
                    <div style={{ fontWeight: '600' }}>{st.task.name}</div>
                    <div style={{ fontSize: '0.8rem', color: 'var(--text-secondary)' }}>
                      Czas trwania: {st.task.duration_minutes} min | Do godz. {end}
                    </div>
                  </div>
                  <span className={`badge ${pClass}`}>Priorytet {st.task.priority}</span>
                </div>
              );
            })}

            {schedule.unscheduled_tasks.length > 0 && (
              <div style={{ marginTop: '2rem' }}>
                <h3 style={{ color: 'var(--priority-high)', marginBottom: '1rem' }}>⚠️ Nie udało się zmieścić:</h3>
                {schedule.unscheduled_tasks.map((ut, index) => (
                  <div key={index} className="card" style={{ opacity: 0.6, marginBottom: '0.5rem' }}>
                    {ut.name} ({ut.duration_minutes} min)
                  </div>
                ))}
              </div>
            )}
          </div>
        )}
      </main>
    </div>
  )
}

export default App
