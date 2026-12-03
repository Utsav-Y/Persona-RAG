import React, { useEffect, useState } from 'react';
import { API_BASE_URL } from '../config';

async function api(path, options = {}) {
  let token;
  try { token = JSON.parse(localStorage.getItem('persona-rag-student') || 'null')?.token; } catch { /* Invalid saved session. */ }
  const response = await fetch(`${API_BASE_URL}/api/v1/students${path}`, {
    ...options,
    headers: { 'Content-Type': 'application/json', ...(token ? { Authorization: `Bearer ${token}` } : {}), ...options.headers },
  });
  const data = await response.json();
  if (!response.ok) {
    const error = new Error(typeof data.detail === 'string' ? data.detail : 'Request failed.');
    error.status = response.status;
    throw error;
  }
  return data;
}

export default function StudentPortal() {
  const [student, setStudent] = useState(() => {
    try { const saved = JSON.parse(localStorage.getItem('persona-rag-student') || 'null'); return saved?.token ? saved : null; } catch { return null; }
  });
  const [mode, setMode] = useState('login');
  const [form, setForm] = useState({ roll_number: '', name: '', password: '' });
  const [tests, setTests] = useState([]);
  const [test, setTest] = useState(null);
  const [answers, setAnswers] = useState({});
  const [error, setError] = useState('');
  const [notice, setNotice] = useState('');
  const [loading, setLoading] = useState(false);

  async function loadTests(currentStudent = student) {
    if (!currentStudent) return;
    try { setTests(await api(`/${currentStudent.id}/tests`)); } catch (err) { setError(err.message); if (err.status === 401) clearSession(); }
  }
  useEffect(() => { loadTests(); }, [student]);

  async function submitAuth(event) {
    event.preventDefault(); setLoading(true); setError(''); setNotice('');
    try {
      const result = await api(mode === 'login' ? '/login' : '/signup', { method: 'POST', body: JSON.stringify(form) });
      localStorage.setItem('persona-rag-student', JSON.stringify(result)); setStudent(result);
      setForm({ roll_number: '', name: '', password: '' });
      setNotice(mode === 'login' ? 'Logged in successfully.' : 'Account created successfully.');
    } catch (err) { setError(err.message); if (err.status === 401) clearSession(); }
    finally { setLoading(false); }
  }

  async function openTest(id) {
    setLoading(true); setError(''); setNotice('');
    try { const data = await api(`/${student.id}/tests/${id}`); setTest(data); setAnswers({}); }
    catch (err) { setError(err.message); if (err.status === 401) clearSession(); }
    finally { setLoading(false); }
  }

  async function submitTest(event) {
    event.preventDefault(); setLoading(true); setError(''); setNotice('');
    try {
      const result = await api(`/${student.id}/tests/${test.id}/submit`, { method: 'POST', body: JSON.stringify({ answers }) });
      setNotice(result.manual_review_required ? 'Test submitted. Your teacher will review the written answers.' : `Test submitted. Score: ${result.score}/${result.total_marks}.`);
      setTest(null); await loadTests();
    } catch (err) { setError(err.message); if (err.status === 401) clearSession(); }
    finally { setLoading(false); }
  }

  async function logout() {
    try { await api('/logout', { method: 'POST' }); }
    catch (err) { if (err.status !== 401) { setError(err.message); return; } }
    clearSession(); setError('');
  }

  function clearSession() { localStorage.removeItem('persona-rag-student'); setStudent(null); setTests([]); setTest(null); setNotice(''); }

  if (!student) return <section className="max-w-xl mx-auto">
    <div className="text-center mb-8"><span className="inline-block px-3 py-1 bg-teal-100 text-teal-800 text-xs font-bold uppercase tracking-wider rounded-full mb-3">Student section</span><h1 className="text-4xl font-serif font-extrabold text-stone-900 mb-3">{mode === 'login' ? 'Student login' : 'Create student account'}</h1><p className="text-stone-600">Use the roll number and name registered by your teacher.</p></div>
    <form onSubmit={submitAuth} className="bg-white p-7 rounded-2xl border border-stone-200 shadow-sm space-y-4">
      <label className="block text-sm font-semibold">Roll number<input required className="mt-2 w-full p-3 border rounded-xl" placeholder="ITA-001" value={form.roll_number} onChange={e => setForm({ ...form, roll_number: e.target.value })} /></label>
      {mode === 'signup' && <label className="block text-sm font-semibold">Full name<input required className="mt-2 w-full p-3 border rounded-xl" placeholder="Student name" value={form.name} onChange={e => setForm({ ...form, name: e.target.value })} /></label>}
      <label className="block text-sm font-semibold">Password<input required minLength="6" type="password" className="mt-2 w-full p-3 border rounded-xl" value={form.password} onChange={e => setForm({ ...form, password: e.target.value })} /></label>
      {error && <p role="alert" className="p-3 rounded-xl bg-rose-50 text-rose-800 text-sm">{error}</p>}
      <button disabled={loading} className="w-full bg-teal-800 text-white rounded-xl p-3 font-bold">{loading ? 'Please wait…' : mode === 'login' ? 'Log in' : 'Sign up'}</button>
      <button type="button" className="w-full text-sm text-teal-800 font-semibold" onClick={() => { setMode(mode === 'login' ? 'signup' : 'login'); setError(''); }}>{mode === 'login' ? 'First time here? Create an account' : 'Already registered? Log in'}</button>
    </form>
  </section>;

  if (test) return <section className="max-w-4xl mx-auto">
    <button className="text-teal-800 font-semibold mb-5" onClick={() => setTest(null)}>← Back to my tests</button>
    <div className="mb-7"><h1 className="text-4xl font-serif font-extrabold text-stone-900">{test.title}</h1><p className="text-stone-600 mt-2">{test.questions.length} questions · {test.total_marks} marks</p></div>
    {test.submitted ? <div className="bg-teal-50 border border-teal-200 rounded-2xl p-6"><h2 className="font-bold text-teal-900">This test has already been submitted.</h2><p className="text-teal-800 mt-2">Your score: {test.score == null ? 'Pending teacher review' : `${test.score}/${test.total_marks}`}</p></div> : <form onSubmit={submitTest} className="space-y-4">
      {test.questions.map((question, index) => <article key={question.id ?? index} className="bg-white border border-stone-200 rounded-2xl p-5"><p className="font-semibold text-stone-900">Q{index + 1}. {question.question}</p><p className="text-xs text-stone-500 mt-2">{question.marks} marks · {question.question_type || 'Question'}</p><textarea required className="mt-4 w-full min-h-24 p-3 border rounded-xl" placeholder="Write your answer" value={answers[String(question.id ?? index)] || ''} onChange={e => setAnswers({ ...answers, [String(question.id ?? index)]: e.target.value })} /></article>)}
      {error && <p role="alert" className="p-3 rounded-xl bg-rose-50 text-rose-800">{error}</p>}<button disabled={loading} className="bg-teal-800 text-white rounded-xl px-6 py-3 font-bold">{loading ? 'Submitting…' : 'Submit test'}</button>
    </form>}
  </section>;

  return <section className="max-w-5xl mx-auto">
    <div className="flex flex-wrap justify-between items-start gap-4 mb-8"><div><span className="text-xs font-bold uppercase tracking-wider text-teal-700">Student dashboard</span><h1 className="text-4xl font-serif font-extrabold text-stone-900 mt-2">Welcome, {student.name}</h1><p className="text-stone-600 mt-1">{student.roll_number} · {student.section}</p></div><button onClick={logout} className="border border-stone-300 rounded-xl px-4 py-2 text-sm font-semibold">Log out</button></div>
    {notice && <p role="status" className="mb-5 p-3 rounded-xl bg-teal-50 text-teal-800">{notice}</p>}{error && <p role="alert" className="mb-5 p-3 rounded-xl bg-rose-50 text-rose-800">{error}</p>}
    <h2 className="text-2xl font-serif font-bold mb-4">My assigned tests</h2>{tests.length === 0 ? <div className="bg-white border border-stone-200 rounded-2xl p-7 text-stone-600">No tests have been assigned to you yet.</div> : <div className="grid gap-4 md:grid-cols-2">{tests.map(item => <article key={item.id} className="bg-white border border-stone-200 rounded-2xl p-5"><h3 className="text-xl font-serif font-bold">{item.title}</h3><p className="text-sm text-stone-600 mt-2">{item.total_marks} marks</p><p className="text-sm mt-3">{item.submitted ? item.score == null ? 'Submitted · awaiting review' : `Score: ${item.score}/${item.total_marks}` : 'Not attempted'}</p><button disabled={loading} onClick={() => openTest(item.id)} className="mt-5 bg-teal-800 disabled:bg-stone-300 text-white rounded-xl px-4 py-2 font-semibold">{item.submitted ? 'View result' : 'Start test'}</button></article>)}</div>}
  </section>;
}
