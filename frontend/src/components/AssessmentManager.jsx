import React, { useEffect, useState } from 'react';
import { API_BASE_URL } from '../config';
import './AssessmentManager.css';

const sections = ['ITA', 'ITB', 'ITC'];
async function api(path = '', options = {}) {
  const response = await fetch(`${API_BASE_URL}/api/v1/assessments${path}`, {
    ...options, headers: { 'Content-Type': 'application/json', ...options.headers },
  });
  const data = await response.json();
  if (!response.ok) throw new Error(typeof data.detail === 'string' ? data.detail : 'Please check the entered values and try again.');
  return data;
}
const toggle = (values, value) => values.includes(value) ? values.filter(v => v !== value) : [...values, value];
const percent = value => value == null ? '—' : `${value}%`;

function ScoreRow({ student, questions, total, assessmentId, refresh, reportError }) {
  const [value, setValue] = useState(student.score ?? '');
  const [saving, setSaving] = useState(false);
  useEffect(() => { setValue(student.score ?? ''); }, [student.score, assessmentId]);
  async function save(event) {
    event.preventDefault();
    setSaving(true);
    try {
      await api(`/${assessmentId}/scores/${student.student_id}`, { method: 'PUT', body: JSON.stringify({ score: value === '' ? null : Number(value) }) });
      await refresh();
    } catch (err) { reportError(err.message); }
    finally { setSaving(false); }
  }
  return <tr>
    <td><strong>{student.name}</strong><small>{student.roll_number}</small></td><td>{student.section}</td>
    <td>{student.submitted ? <details><summary>Review answers</summary>{questions.map((question, index) => <div key={question.id ?? index} className="assigned-question"><strong>Q{index + 1}. {question.question}</strong><p style={{ whiteSpace: 'pre-wrap', overflowWrap: 'anywhere' }}>{student.answers[String(question.id ?? index)] || 'No answer'}</p><small>Answer key: {question.answer}</small></div>)}</details> : 'Not submitted'}</td>
    <td><form onSubmit={save} className="score-form"><input aria-label={`Score for ${student.name}`} type="number" min="0" max={total} step="0.01" value={value} onChange={e => setValue(e.target.value)} placeholder="Ungraded" /><span>/ {total}</span><button disabled={saving}>{saving ? 'Saving…' : 'Save'}</button></form></td>
    <td>{percent(student.percentage)}</td><td><span className={`score-status ${student.status.toLowerCase()}`}>{student.status}</span></td>
  </tr>;
}

export default function AssessmentManager() {
  const [students, setStudents] = useState([]);
  const [questions, setQuestions] = useState([]);
  const [papers, setPapers] = useState([]);
  const [selectedQuestions, setSelectedQuestions] = useState([]);
  const [selectedStudents, setSelectedStudents] = useState([]);
  const [selectedSections, setSelectedSections] = useState([]);
  const [allStudents, setAllStudents] = useState(false);
  const [title, setTitle] = useState('');
  const [subject, setSubject] = useState('All subjects');
  const [section, setSection] = useState('ITA');
  const [search, setSearch] = useState('');
  const [resultSection, setResultSection] = useState('All sections');
  const [active, setActive] = useState(null);
  const [detail, setDetail] = useState(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState('');
  const [notice, setNotice] = useState('');
  const [view, setView] = useState('assign');

  async function load() {
    setLoading(true); setError('');
    try {
      const [s, q, p] = await Promise.all([api('/students'), api('/questions'), api()]);
      setStudents(s); setQuestions(q); setPapers(p);
    } catch (err) { setError(err.message); }
    finally { setLoading(false); }
  }
  useEffect(() => { load(); }, []);
  useEffect(() => {
    if (!active) { setDetail(null); return; }
    let cancelled = false;
    setDetail(null); setError('');
    api(`/${active}`).then(data => { if (!cancelled) setDetail(data); }).catch(err => { if (!cancelled) setError(err.message); });
    return () => { cancelled = true; };
  }, [active]);
  const recipients = students.filter(s => allStudents || selectedSections.includes(s.section) || selectedStudents.includes(s.id));
  const selected = questions.filter(q => selectedQuestions.includes(q.id));
  const marks = selected.reduce((total, q) => total + q.marks, 0);
  const visibleStudents = students.filter(s => s.section === section && `${s.name} ${s.roll_number}`.toLowerCase().includes(search.toLowerCase()));
  async function assign(event) {
    event.preventDefault(); setSaving(true); setError(''); setNotice('');
    try {
      const paper = await api('', { method: 'POST', body: JSON.stringify({ title, question_ids: selectedQuestions, student_ids: selectedStudents, sections: selectedSections, all_students: allStudents }) });
      setPapers(await api()); setActive(paper.id); setView('results');
      setNotice(`“${paper.title}” assigned to ${paper.assigned} students. Scores are pending until entered.`);
      setSelectedQuestions([]); setSelectedStudents([]); setSelectedSections([]); setAllStudents(false); setTitle('');
    } catch (err) { setError(err.message); }
    finally { setSaving(false); }
  }
  const summary = detail && (resultSection === 'All sections' ? detail.metrics : detail.sections[resultSection]);

  return <div className="assessment-manager">
    <header className="assessment-heading"><div><span className="assessment-eyebrow">CLASSROOM ASSESSMENTS</span><h2>Set questions. Assign students. Track progress.</h2><p>ITA, ITB and ITC · 60 students in each section · Pass mark: 40%</p></div></header>
    <div className="class-cards">{sections.map(s => <button key={s} onClick={() => { setSection(s); setView('assign'); }} className={section === s ? 'selected' : ''}><span>{s}</span><strong>{students.filter(st => st.section === s).length}</strong><small>students</small></button>)}</div>
    <div className="assessment-tabs"><button className={view === 'assign' ? 'active' : ''} onClick={() => setView('assign')}>Create & assign</button><button className={view === 'results' ? 'active' : ''} onClick={() => setView('results')}>Scores & analysis <span>{papers.length}</span></button></div>
    {error && <div role="alert" className="assessment-error">{error} <button onClick={load}>Reload data</button></div>}
    {notice && <div role="status" className="assessment-notice">{notice}</div>}
    {loading ? <p role="status">Loading classroom data…</p> : view === 'assign' ? <form onSubmit={assign}>
      <div className="assessment-panel"><label className="field-label" htmlFor="assessment-title">Assessment title</label><input id="assessment-title" required maxLength={160} value={title} onChange={e => setTitle(e.target.value)} placeholder="e.g. IT fundamentals — Unit test 1" /></div>
      <div className="assignment-grid"><section className="assessment-panel"><div className="panel-heading"><h3>1. Select questions</h3><span>{selected.length} selected · {marks} marks</span></div><p className="muted">Curated sample question bank. Expand a question to review its answer key.</p><label className="field-label" htmlFor="subject-filter">Subject</label><select id="subject-filter" value={subject} onChange={e => setSubject(e.target.value)}>{['All subjects', ...new Set(questions.map(q => q.subject))].map(s => <option key={s}>{s}</option>)}</select>
        <div className="question-bank">{questions.filter(q => subject === 'All subjects' || q.subject === subject).map(q => <article className={`bank-question ${selectedQuestions.includes(q.id) ? 'chosen' : ''}`} key={q.id}><label><input type="checkbox" checked={selectedQuestions.includes(q.id)} onChange={() => setSelectedQuestions(toggle(selectedQuestions, q.id))} /><span><small>{q.subject} · {q.question_type} · {q.marks} {q.marks === 1 ? 'mark' : 'marks'}</small><strong>{q.question}</strong></span></label><details><summary>Answer key · {q.rbt_level}</summary><p>{q.answer}</p></details></article>)}</div>
      </section><section className="assessment-panel"><div className="panel-heading"><h3>2. Choose recipients</h3><span>{recipients.length} / 180 students</span></div><label className="recipient-option"><input type="checkbox" checked={allStudents} onChange={e => setAllStudents(e.target.checked)} />All students across ITA, ITB and ITC</label><div className="section-toggles">{sections.map(s => <label key={s}><input type="checkbox" disabled={allStudents} checked={allStudents || selectedSections.includes(s)} onChange={() => setSelectedSections(toggle(selectedSections, s))} />{s} (60)</label>)}</div><p className="muted">Or select individual students below. Section selections include every student in that section.</p><div className="student-filters"><select aria-label="Student section" value={section} onChange={e => setSection(e.target.value)}>{sections.map(s => <option key={s}>{s}</option>)}</select><input aria-label="Search students" placeholder="Search name or roll number" value={search} onChange={e => setSearch(e.target.value)} /></div><div className="student-list">{visibleStudents.map(s => <label key={s.id}><input type="checkbox" disabled={allStudents || selectedSections.includes(s.section)} checked={allStudents || selectedSections.includes(s.section) || selectedStudents.includes(s.id)} onChange={() => setSelectedStudents(toggle(selectedStudents, s.id))} /><span><strong>{s.name}</strong><small>{s.roll_number}</small></span></label>)}{visibleStudents.length === 0 && <p>No matching students.</p>}</div><button type="button" className="text-button" onClick={() => { setAllStudents(false); setSelectedSections([]); setSelectedStudents([]); }}>Clear recipient selection</button></section></div>
      <div className="assignment-footer"><div><strong>{selected.length} questions · {marks} marks · {recipients.length} recipients</strong><p>Students start as ungraded. Enter scores after the assessment.</p></div><button className="primary-button" disabled={saving || !title.trim() || !selected.length || !recipients.length}>{saving ? 'Assigning…' : 'Assign question paper'}</button></div>
    </form> : <section>
      <div className="assessment-panel"><label className="field-label" htmlFor="assessment-select">Assigned question paper</label><select id="assessment-select" value={active || ''} onChange={e => setActive(e.target.value ? Number(e.target.value) : null)}><option value="">Select an assessment</option>{papers.map(p => <option value={p.id} key={p.id}>{p.title} · {p.total_marks} marks</option>)}</select>{!papers.length && <p className="muted">No assessments yet. Create a paper and assign it to students to get started.</p>}</div>
      {active && !detail && !error && <p role="status">Loading assessment…</p>}
      {detail && <><div className="panel-heading results-heading"><div><h3>{detail.title}</h3><p className="muted">Pass ≥ 40% · averages and pass rate use graded students only.</p></div><select aria-label="Results section" value={resultSection} onChange={e => setResultSection(e.target.value)}>{['All sections', ...sections].map(s => <option key={s}>{s}</option>)}</select></div>
        <div className="metric-grid">{[['Assigned', summary.assigned], ['Graded', summary.graded], ['Pending', summary.pending], ['Passed', summary.passed], ['Failed', summary.failed], ['Pass rate', percent(summary.pass_rate)], ['Average', percent(summary.average_percentage)], ['Median', percent(summary.median_percentage)], ['Highest', percent(summary.highest_percentage)], ['Lowest', percent(summary.lowest_percentage)]].map(([label, value]) => <div key={label}><small>{label}</small><strong>{value}</strong></div>)}</div>
        <div className="assessment-panel"><h3>Section comparison</h3><div className="table-scroll"><table><thead><tr>{['Section', 'Assigned', 'Graded', 'Pending', 'Pass', 'Fail', 'Average', 'Pass rate'].map(t => <th key={t}>{t}</th>)}</tr></thead><tbody>{sections.map(s => <tr key={s}><td><strong>{s}</strong></td>{['assigned', 'graded', 'pending', 'passed', 'failed'].map(k => <td key={k}>{detail.sections[s][k]}</td>)}<td>{percent(detail.sections[s].average_percentage)}</td><td><div className="pass-rate"><progress max="100" value={detail.sections[s].pass_rate || 0} aria-label={`${s} pass rate`} />{percent(detail.sections[s].pass_rate)}</div></td></tr>)}</tbody></table></div></div>
        <div className="assessment-panel"><h3>Student scores</h3><p className="muted">Enter marks from 0 to {detail.total_marks}. Save an empty field to return a student to ungraded.</p><div className="table-scroll"><table><thead><tr>{['Student', 'Section', 'Submission', 'Marks', 'Percentage', 'Result'].map(t => <th key={t}>{t}</th>)}</tr></thead><tbody>{detail.students.filter(s => resultSection === 'All sections' || s.section === resultSection).map(s => <ScoreRow key={`${detail.id}-${s.student_id}`} student={s} questions={detail.questions} total={detail.total_marks} assessmentId={detail.id} refresh={async () => { setDetail(await api(`/${detail.id}`)); setNotice('Score saved. Analysis has been updated.'); setError(''); }} reportError={setError} />)}</tbody></table></div>{summary.assigned === 0 && <p>No students from this section were assigned.</p>}</div>
        <details className="assessment-panel"><summary>Assigned questions & answer key ({detail.questions.length})</summary>{detail.questions.map((q, i) => <div className="assigned-question" key={q.id}><strong>{i + 1}. {q.question} ({q.marks} marks)</strong><p>{q.answer}</p></div>)}</details>
      </>}
    </section>}
  </div>;
}
