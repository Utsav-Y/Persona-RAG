import React, { useState, useEffect, useCallback } from 'react';
import AssessmentManager from '../components/AssessmentManager';
import QuestionPaperPreview from '../components/QuestionPaperPreview';
import { API_BASE_URL } from '../config';

const RBT_LEVELS = [
  { key: 'remember',   label: 'Remember',   desc: 'Recall facts & concepts',     color: 'sky',     icon: '🧠' },
  { key: 'understand', label: 'Understand', desc: 'Explain ideas & meanings',    color: 'emerald', icon: '💡' },
  { key: 'apply',      label: 'Apply',      desc: 'Use in new situations',       color: 'amber',   icon: '🔧' },
  { key: 'analyze',    label: 'Analyze',    desc: 'Break apart & find patterns', color: 'stone',   icon: '🔬' },
  { key: 'evaluate',   label: 'Evaluate',   desc: 'Justify & critique',          color: 'rose',    icon: '⚖️' },
  { key: 'create',     label: 'Create',     desc: 'Produce original work',       color: 'violet',  icon: '🎨' },
];

const colorMap = {
  sky:     { active: 'border-sky-500 bg-sky-50/80 text-sky-900',       dot: 'bg-sky-500' },
  emerald: { active: 'border-emerald-500 bg-emerald-50/80 text-emerald-900', dot: 'bg-emerald-500' },
  amber:   { active: 'border-amber-500 bg-amber-50/80 text-amber-900',   dot: 'bg-amber-500' },
  stone:   { active: 'border-zinc-700 bg-stone-100 text-zinc-900',       dot: 'bg-zinc-700' },
  rose:    { active: 'border-rose-500 bg-rose-50/80 text-rose-900',       dot: 'bg-rose-500' },
  violet:  { active: 'border-violet-500 bg-violet-50/80 text-violet-900', dot: 'bg-violet-500' },
};

const QuestionPaperPage = () => {
  const [workspace, setWorkspace] = useState('classroom');
  const [topic, setTopic] = useState('');
  const [selectedLevels, setSelectedLevels] = useState(
    RBT_LEVELS.map(l => l.key)
  );
  const [mcqCount, setMcqCount] = useState(5);
  const [shortCount, setShortCount] = useState(3);
  const [longCount, setLongCount] = useState(2);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);
  const [history, setHistory] = useState([]);
  const [historyLoading, setHistoryLoading] = useState(true);
  const [viewingPaper, setViewingPaper] = useState(null);

  const [retrievalMode, setRetrievalMode] = useState('auto'); // 'auto' | 'kb' | 'internet'
  const [availableDocs, setAvailableDocs] = useState([]);
  const [selectedDocs, setSelectedDocs] = useState([]);
  const totalMarks = (mcqCount * 1) + (shortCount * 3) + (longCount * 5);

  const fetchHistory = useCallback(async () => {
    try {
      const res = await fetch(`${API_BASE_URL}/api/v1/questionpaper/history`);
      const data = await res.json();
      if (!res.ok) throw new Error(typeof data.detail === 'string' ? data.detail : 'Failed to fetch question paper history.');
      setHistory(Array.isArray(data) ? data : []);
    } catch (err) {
      console.error('Failed to fetch history:', err);
    } finally {
      setHistoryLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchHistory();

    // Fetch available documents for reference selection
    fetch(`${API_BASE_URL}/api/v1/corpus/documents`)
      .then(res => res.json())
      .then(data => {
        setAvailableDocs(Array.isArray(data) ? data : []);
      })
      .catch(err => console.error('Failed to fetch corpus documents:', err));
  }, [fetchHistory]);

  const loadPaper = async (paperId) => {
    try {
      const res = await fetch(`${API_BASE_URL}/api/v1/questionpaper/${paperId}`);
      const data = await res.json();
      if (!res.ok) throw new Error(typeof data.detail === 'string' ? data.detail : 'Failed to load question paper.');
      setViewingPaper(data);
    } catch (err) {
      setError(err.message);
    }
  };

  const toggleLevel = (key) => {
    setSelectedLevels(prev =>
      prev.includes(key)
        ? prev.filter(l => l !== key)
        : [...prev, key]
    );
  };

  const selectAllLevels = () => setSelectedLevels(RBT_LEVELS.map(l => l.key));
  const clearAllLevels = () => setSelectedLevels([]);

  const handleGenerate = async (e) => {
    e.preventDefault();
    if (!topic.trim()) return;
    if (mcqCount + shortCount + longCount === 0) {
      setError("Please set at least one question count above 0.");
      return;
    }
    if (selectedLevels.length === 0) {
      setError("Please select at least one Bloom's Taxonomy level.");
      return;
    }

    setLoading(true);
    setError(null);
    setResult(null);

    try {
      const response = await fetch(`${API_BASE_URL}/api/v1/questionpaper`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          topic,
          rbt_levels: selectedLevels,
          mcq_count: mcqCount,
          short_count: shortCount,
          long_count: longCount,
          retrieval_mode: retrievalMode,
          document_ids: selectedDocs.length > 0 ? selectedDocs : null,
        }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(typeof data.detail === 'string' ? data.detail : 'Question paper generation failed. Check your inputs and try again.');
      }

      setResult(data);
      fetchHistory();
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-6xl mx-auto">
      <div className="text-center mb-10">
        <span className="inline-block px-3 py-1 bg-stone-200/80 text-stone-800 text-xs font-bold uppercase tracking-wider rounded-full mb-3 border border-stone-300/60">
          Pedagogical RAG Engine
        </span>
        <h1 className="text-4xl md:text-5xl font-serif font-extrabold text-stone-900 mb-3 tracking-tight">
          Question Paper Generator
        </h1>
        <p className="text-base text-stone-600 max-w-2xl mx-auto">
          Generate structured question papers using <span className="font-semibold text-zinc-900">Revised Bloom's Taxonomy</span>. Questions are grounded in your uploaded documents.
        </p>
      </div>

      <div className="flex gap-3 justify-center mb-8" role="tablist" aria-label="Question paper workspace">
        <button role="tab" aria-selected={workspace === 'classroom'} onClick={() => setWorkspace('classroom')} className={`px-5 py-3 rounded-xl font-bold border ${workspace === 'classroom' ? 'bg-teal-800 text-white' : 'bg-white text-stone-700'}`}>Classroom & assignments</button>
        <button role="tab" aria-selected={workspace === 'generator'} onClick={() => setWorkspace('generator')} className={`px-5 py-3 rounded-xl font-bold border ${workspace === 'generator' ? 'bg-teal-800 text-white' : 'bg-white text-stone-700'}`}>AI paper generator</button>
      </div>
      <div hidden={workspace !== 'classroom'}><AssessmentManager /></div>
      <div hidden={workspace !== 'generator'}>
      {/* Configuration Form */}
      <div className="bg-white p-8 rounded-2xl shadow-xs border border-stone-200/90 w-full max-w-2xl mx-auto mb-10 transition-all">
        <h2 className="text-2xl font-serif font-extrabold mb-6 text-stone-900 tracking-tight flex items-center gap-2">
          <svg className="w-6 h-6 text-zinc-800" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
          </svg>
          Configure Exam Paper
        </h2>

        <form onSubmit={handleGenerate} className="flex flex-col gap-6">
          {/* Topic */}
          <div>
            <label htmlFor="qp-topic" className="block text-xs font-bold uppercase tracking-wider text-stone-600 mb-2">
              Topic
            </label>
            <textarea
              id="qp-topic"
              value={topic}
              onChange={(e) => setTopic(e.target.value)}
              placeholder="e.g. Retrieval Augmented Generation, Machine Learning fundamentals..."
              className="w-full p-4 border border-stone-200 rounded-xl focus:ring-2 focus:ring-zinc-800/20 focus:border-zinc-800 outline-none transition-all resize-none shadow-xs bg-[#faf7f2]/50 text-stone-900 text-sm"
              rows={3}
              required
            />
          </div>

          {/* Source Retrieval Mode Selector */}
          <div>
            <label htmlFor="qp-retrievalMode" className="block text-xs font-bold uppercase tracking-wider text-stone-600 mb-2">
              Source Retrieval Mode
            </label>
            <div className="relative">
              <select
                id="qp-retrievalMode"
                value={retrievalMode}
                onChange={(e) => setRetrievalMode(e.target.value)}
                className="w-full p-3.5 border border-stone-200 rounded-xl focus:ring-2 focus:ring-zinc-800/20 focus:border-zinc-800 outline-none transition-all shadow-xs bg-[#faf7f2]/50 text-stone-900 text-sm appearance-none cursor-pointer pr-10 font-medium"
              >
                <option value="auto">Auto (Knowledge Base + Web fallback)</option>
                <option value="kb">Knowledge Base Only (Uploads)</option>
                <option value="internet">Internet Search Only (Live Web)</option>
              </select>
              <div className="pointer-events-none absolute inset-y-0 right-4 flex items-center">
                <svg className="w-5 h-5 text-stone-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M19 9l-7 7-7-7"/>
                </svg>
              </div>
            </div>
          </div>

          {/* Reference Documents Selector */}
          {(retrievalMode === 'kb' || retrievalMode === 'auto') && availableDocs.length > 0 && (
            <div>
              <label className="block text-xs font-bold uppercase tracking-wider text-stone-600 mb-2 flex items-center justify-between">
                <span>Refer to Specific Documents (Optional)</span>
                {selectedDocs.length > 0 && (
                  <button
                    type="button"
                    onClick={() => setSelectedDocs([])}
                    className="text-[10px] font-bold text-stone-400 hover:text-stone-600 transition cursor-pointer uppercase tracking-wider"
                  >
                    Deselect All
                  </button>
                )}
              </label>
              <div className="flex flex-wrap gap-2 max-h-36 overflow-y-auto p-3 border border-stone-200 bg-[#faf7f2]/30 rounded-xl">
                {availableDocs.map(doc => {
                  const isSelected = selectedDocs.includes(doc.id);
                  return (
                    <button
                      key={doc.id}
                      type="button"
                      onClick={() => {
                        setSelectedDocs(prev =>
                          prev.includes(doc.id)
                            ? prev.filter(id => id !== doc.id)
                            : [...prev, doc.id]
                        );
                      }}
                      className={`px-3 py-1.5 rounded-lg text-xs font-semibold border transition cursor-pointer flex items-center gap-1.5 ${
                        isSelected
                          ? 'bg-teal-50 text-teal-800 border-teal-500 shadow-2xs font-bold'
                          : 'bg-white text-stone-600 border-stone-200 hover:border-stone-300'
                      }`}
                    >
                      {isSelected ? (
                        <svg className="w-3.5 h-3.5 text-teal-600 flex-shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="3" d="M5 13l4 4L19 7"/>
                        </svg>
                      ) : (
                        <svg className="w-3.5 h-3.5 text-stone-400 flex-shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"/>
                        </svg>
                      )}
                      <span className="truncate max-w-[200px]">{doc.title}</span>
                    </button>
                  );
                })}
              </div>
              <p className="text-[10px] text-stone-500 mt-1.5 italic">
                * Leaving this empty searches the entire knowledge base collection.
              </p>
            </div>
          )}

          {/* RBT Levels Selector */}
          <div>
            <div className="flex items-center justify-between mb-3">
              <label className="block text-xs font-bold uppercase tracking-wider text-stone-600">
                Bloom's Taxonomy Levels
              </label>
              <div className="flex gap-2 text-xs">
                <button type="button" onClick={selectAllLevels} className="text-zinc-900 hover:text-stone-700 font-semibold cursor-pointer">
                  Select All
                </button>
                <span className="text-stone-300">|</span>
                <button type="button" onClick={clearAllLevels} className="text-stone-400 hover:text-stone-600 font-semibold cursor-pointer">
                  Clear
                </button>
              </div>
            </div>

            {/* Pyramid visualization */}
            <div className="space-y-2">
              {[...RBT_LEVELS].reverse().map((level, revIdx) => {
                const isSelected = selectedLevels.includes(level.key);
                const colors = colorMap[level.color];
                const widthPercent = 62 + (revIdx * 7.5);
                return (
                  <div key={level.key} className="flex justify-center">
                    <button
                      type="button"
                      onClick={() => toggleLevel(level.key)}
                      style={{ width: `${widthPercent}%` }}
                      className={`flex items-center gap-3 p-2.5 rounded-xl border transition-all cursor-pointer text-left ${
                        isSelected
                          ? `${colors.active} border-2 shadow-xs`
                          : 'border-stone-200 hover:border-stone-300 bg-[#faf7f2]/60 text-stone-500'
                      }`}
                    >
                      <span className="text-base">{level.icon}</span>
                      <div className="flex-1 min-w-0">
                        <span className="font-bold text-xs block">{level.label}</span>
                        <span className="text-[11px] opacity-75 truncate block">{level.desc}</span>
                      </div>
                      {isSelected && (
                        <svg className="w-4 h-4 flex-shrink-0 text-stone-700" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="3" d="M5 13l4 4L19 7" />
                        </svg>
                      )}
                    </button>
                  </div>
                );
              })}
            </div>
            <p className="text-[11px] text-stone-400 mt-2 text-center">
              ▲ Higher-order cognitive levels (Bloom's Taxonomy)
            </p>
          </div>

          {/* Question Counts */}
          <div>
            <label className="block text-xs font-bold uppercase tracking-wider text-stone-600 mb-3">
              Question Distribution
            </label>
            <div className="space-y-3">
              <div className="flex items-center justify-between bg-teal-50/60 rounded-xl p-3.5 border border-teal-100">
                <div>
                  <span className="font-bold text-teal-900 text-sm">MCQs</span>
                  <span className="text-xs text-teal-700 ml-2">(1 mark each)</span>
                </div>
                <div className="flex items-center gap-3">
                  <button type="button" onClick={() => setMcqCount(Math.max(0, mcqCount - 1))} className="w-7 h-7 rounded-lg bg-white border border-teal-200 text-teal-700 font-bold hover:bg-teal-100 transition-all flex items-center justify-center cursor-pointer">−</button>
                  <span className="w-6 text-center font-extrabold text-teal-900 text-base">{mcqCount}</span>
                  <button type="button" onClick={() => setMcqCount(Math.min(20, mcqCount + 1))} className="w-7 h-7 rounded-lg bg-white border border-teal-200 text-teal-700 font-bold hover:bg-teal-100 transition-all flex items-center justify-center cursor-pointer">+</button>
                </div>
              </div>

              <div className="flex items-center justify-between bg-amber-50/60 rounded-xl p-3.5 border border-amber-100">
                <div>
                  <span className="font-bold text-amber-900 text-sm">Short Answer</span>
                  <span className="text-xs text-amber-700 ml-2">(3 marks each)</span>
                </div>
                <div className="flex items-center gap-3">
                  <button type="button" onClick={() => setShortCount(Math.max(0, shortCount - 1))} className="w-7 h-7 rounded-lg bg-white border border-amber-200 text-amber-700 font-bold hover:bg-amber-100 transition-all flex items-center justify-center cursor-pointer">−</button>
                  <span className="w-6 text-center font-extrabold text-amber-900 text-base">{shortCount}</span>
                  <button type="button" onClick={() => setShortCount(Math.min(10, shortCount + 1))} className="w-7 h-7 rounded-lg bg-white border border-amber-200 text-amber-700 font-bold hover:bg-amber-100 transition-all flex items-center justify-center cursor-pointer">+</button>
                </div>
              </div>

              <div className="flex items-center justify-between bg-rose-50/60 rounded-xl p-3.5 border border-rose-100">
                <div>
                  <span className="font-bold text-rose-900 text-sm">Long Answer</span>
                  <span className="text-xs text-rose-700 ml-2">(5 marks each)</span>
                </div>
                <div className="flex items-center gap-3">
                  <button type="button" onClick={() => setLongCount(Math.max(0, longCount - 1))} className="w-7 h-7 rounded-lg bg-white border border-rose-200 text-rose-700 font-bold hover:bg-rose-100 transition-all flex items-center justify-center cursor-pointer">−</button>
                  <span className="w-6 text-center font-extrabold text-rose-900 text-base">{longCount}</span>
                  <button type="button" onClick={() => setLongCount(Math.min(5, longCount + 1))} className="w-7 h-7 rounded-lg bg-white border border-rose-200 text-rose-700 font-bold hover:bg-rose-100 transition-all flex items-center justify-center cursor-pointer">+</button>
                </div>
              </div>
            </div>

            <div className="mt-4 flex items-center justify-between">
              <span className="text-xs text-stone-400">
                {selectedLevels.length} of 6 RBT levels active
              </span>
              <span className="text-sm text-stone-600">
                Total: <span className="font-serif font-extrabold text-zinc-900 text-lg">{totalMarks}</span> marks
              </span>
            </div>
          </div>

          <button
            type="submit"
            disabled={loading}
            className="bg-zinc-900 hover:bg-zinc-800 text-white py-3.5 px-6 rounded-xl font-bold text-base shadow-sm transition-all disabled:opacity-70 disabled:cursor-not-allowed flex justify-center items-center mt-2 cursor-pointer"
          >
            {loading ? (
              <span className="flex items-center gap-3">
                <svg className="animate-spin h-5 w-5 text-white" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                  <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                  <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                </svg>
                Generating Question Paper...
              </span>
            ) : (
              <span className="flex items-center gap-2">
                <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                </svg>
                Generate Question Paper
              </span>
            )}
          </button>
        </form>
      </div>

      {/* Error Display */}
      {error && (
        <div className="bg-rose-50 border border-rose-200 text-rose-800 px-6 py-4 rounded-xl mb-8 text-center max-w-2xl mx-auto shadow-xs">
          <span className="font-semibold block mb-1">Error</span>
          {error}
        </div>
      )}

      {/* Results Preview */}
      <QuestionPaperPreview paper={result} />

      {/* History Section */}
      <div className="max-w-2xl mx-auto mt-16">
        <div className="flex items-center gap-2.5 mb-6">
          <svg className="w-5 h-5 text-stone-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
          </svg>
          <h2 className="text-xl font-serif font-extrabold text-stone-900 tracking-tight">Past Question Papers</h2>
        </div>

        {historyLoading ? (
          <div className="flex justify-center py-12">
            <svg className="animate-spin h-8 w-8 text-teal-600" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
              <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
              <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
            </svg>
          </div>
        ) : history.length === 0 ? (
          <div className="text-center text-stone-400 py-10 bg-white rounded-2xl border border-stone-200/80">
            <svg className="w-10 h-10 mx-auto text-stone-300 mb-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="1.5" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
            </svg>
            <p className="text-sm font-medium text-stone-600">No question papers generated yet</p>
          </div>
        ) : (
          <div className="space-y-3">
            {history.map(paper => (
              <button
                key={paper.id}
                onClick={() => loadPaper(paper.id)}
                className="w-full bg-white rounded-xl border border-stone-200/90 p-4 text-left hover:shadow-xs hover:border-zinc-800 transition-all duration-200 group cursor-pointer"
              >
                <div className="flex justify-between items-start">
                  <div className="flex-1">
                    <h3 className="font-bold text-stone-900 group-hover:text-zinc-900 transition-colors text-sm">{paper.topic}</h3>
                    <div className="flex gap-3 mt-2 flex-wrap items-center">
                      <span className="text-[11px] bg-stone-100 text-zinc-900 border border-stone-300/80 px-2.5 py-0.5 rounded-full font-bold">
                        {paper.total_marks} Marks
                      </span>
                      <span className="text-[11px] bg-stone-100 text-stone-600 px-2 py-0.5 rounded-full font-medium">
                        {paper.difficulty?.split(',').length || 6} RBT Levels
                      </span>
                      <span className="text-[11px] text-stone-400">
                        {paper.created_at ? new Date(paper.created_at).toLocaleString() : ''}
                      </span>
                    </div>
                  </div>
                  <svg className="w-4 h-4 text-stone-300 group-hover:text-zinc-800 transition-colors flex-shrink-0 mt-1" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M9 5l7 7-7 7" />
                  </svg>
                </div>
              </button>
            ))}
          </div>
        )}
      </div>

      {/* View Past Paper Modal */}
      {viewingPaper && (
        <div className="fixed inset-0 bg-stone-900/40 backdrop-blur-xs z-50 flex items-start justify-center p-4 pt-8 overflow-y-auto" onClick={() => setViewingPaper(null)}>
          <div className="max-w-5xl w-full mb-8" onClick={e => e.stopPropagation()}>
            <div className="flex justify-end mb-3">
              <button
                onClick={() => setViewingPaper(null)}
                className="bg-white text-stone-700 hover:text-stone-900 p-2 rounded-xl shadow-md transition-all cursor-pointer"
              >
                <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M6 18L18 6M6 6l12 12" />
                </svg>
              </button>
            </div>
            <QuestionPaperPreview paper={viewingPaper} />
          </div>
        </div>
      )}
      </div>
    </div>
  );
};

export default QuestionPaperPage;
