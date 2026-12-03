import React, { useState, useEffect } from 'react';
import { API_BASE_URL } from '../config';

const HistoryPage = () => {
  const [history, setHistory] = useState([]);
  const [selectedContent, setSelectedContent] = useState(null);
  const [loading, setLoading] = useState(true);
  const [fetchError, setFetchError] = useState(false);

  useEffect(() => {
    const controller = new AbortController();
    const timeout = setTimeout(() => controller.abort(), 15000); // 15s timeout

    fetch(`${API_BASE_URL}/api/v1/history`, { signal: controller.signal })
      .then(res => res.json())
      .then(data => {
        setHistory(Array.isArray(data) ? data : []);
        setLoading(false);
      })
      .catch(err => {
        console.error(err);
        setFetchError(true);
        setLoading(false);
      })
      .finally(() => clearTimeout(timeout));
  }, []);

  const loadDetail = async (contentId) => {
    try {
      const res = await fetch(`${API_BASE_URL}/api/v1/history/${contentId}`);
      const data = await res.json();
      setSelectedContent(data);
    } catch (err) {
      console.error(err);
    }
  };

  if (loading) {
    return (
      <div className="flex flex-col justify-center items-center py-24 gap-4">
        <svg className="animate-spin h-8 w-8 text-zinc-700" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
          <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
          <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
        </svg>
        <p className="text-sm text-stone-500 font-medium">Connecting to backend… (may take up to 30s on free tier)</p>
      </div>
    );
  }

  if (fetchError) {
    return (
      <div className="text-center py-24 max-w-md mx-auto">
        <div className="text-4xl mb-4">⚠️</div>
        <h2 className="text-xl font-bold text-stone-800 mb-2">Backend Unreachable</h2>
        <p className="text-stone-500 text-sm mb-4">The server may be waking up. Please wait 30 seconds and refresh.</p>
        <button onClick={() => window.location.reload()} className="px-6 py-2.5 bg-zinc-900 text-white rounded-xl text-sm font-bold hover:bg-zinc-700 transition cursor-pointer">
          Retry
        </button>
      </div>
    );
  }

  return (
    <div className="max-w-5xl mx-auto">
      <div className="text-center mb-10">
        <span className="inline-block px-3 py-1 bg-stone-200/60 text-stone-700 text-xs font-bold uppercase tracking-wider rounded-full mb-3">
          Archive
        </span>
        <h1 className="text-4xl md:text-5xl font-serif font-extrabold text-stone-900 mb-3 tracking-tight">
          Generation History
        </h1>
        <p className="text-base text-stone-600 max-w-xl mx-auto">
          View past generations, hallucination benchmarks, and quality breakdowns.
        </p>
      </div>

      {history.length === 0 ? (
        <div className="text-center text-stone-400 py-16 bg-white rounded-2xl border border-stone-200">
          <p className="text-base font-medium">No generations recorded yet. Generate your first piece!</p>
        </div>
      ) : (
        <div className="grid grid-cols-1 gap-4">
          {history.map(req => (
            <div key={req.id} className="bg-white rounded-2xl border border-stone-200/90 p-6 shadow-xs hover:border-zinc-800 transition-all duration-200">
              <div className="flex justify-between items-start flex-wrap gap-4">
                <div>
                  <h3 className="text-lg font-serif font-bold text-stone-900">{req.topic}</h3>
                  <div className="flex gap-3 text-xs text-stone-500 mt-1.5 flex-wrap items-center">
                    <span className="bg-[#faf7f2] border border-stone-200 px-2.5 py-0.5 rounded-md font-medium text-stone-700">
                      Persona: {req.persona_name}
                    </span>
                    <span className="bg-[#faf7f2] border border-stone-200 px-2.5 py-0.5 rounded-md font-medium text-stone-700">
                      Platforms: {req.platforms?.join(', ')}
                    </span>
                    <span>
                      Status: <span className={`font-bold ${req.status === 'completed' ? 'text-teal-700' : 'text-stone-700'}`}>{req.status}</span>
                    </span>
                  </div>
                  <div className="text-[11px] text-stone-400 mt-2">{req.created_at ? new Date(req.created_at).toLocaleString() : ''}</div>
                </div>

                <div className="flex gap-2">
                  {req.contents?.map(c => (
                    <button
                      key={c.id}
                      onClick={() => loadDetail(c.id)}
                      className="px-3.5 py-1.5 text-xs font-bold bg-stone-100 text-zinc-900 border border-stone-300 rounded-xl hover:bg-stone-200 transition cursor-pointer"
                    >
                      View Breakdown
                    </button>
                  ))}
                </div>
              </div>

              {req.contents?.length > 0 && (
                <div className="mt-4 pt-3 border-t border-stone-100 flex gap-6 text-xs font-semibold">
                  {req.contents.map(c => (
                    <div key={c.id} className="flex gap-4">
                      <span className="text-teal-800">Quality Score: {c.quality_score?.toFixed(1) ?? 'N/A'}</span>
                      <span className="text-stone-700">Hallucination: {c.hallucination_rate ? (c.hallucination_rate * 100).toFixed(1) + '%' : '0%'}</span>
                    </div>
                  ))}
                </div>
              )}
            </div>
          ))}
        </div>
      )}

      {/* Detail Modal */}
      {selectedContent && (
        <div className="fixed inset-0 bg-stone-900/40 backdrop-blur-xs z-50 flex items-center justify-center p-4" onClick={() => setSelectedContent(null)}>
          <div className="bg-white rounded-2xl shadow-xl max-w-3xl w-full max-h-[85vh] overflow-y-auto p-8 border border-stone-200" onClick={e => e.stopPropagation()}>
            <div className="flex justify-between items-start mb-6">
              <div>
                <h2 className="text-2xl font-serif font-extrabold text-stone-900">{selectedContent.topic}</h2>
                <p className="text-xs text-stone-500 mt-1">Persona: {selectedContent.persona_name} | Platform: {selectedContent.platform}</p>
              </div>
              <button onClick={() => setSelectedContent(null)} className="text-stone-400 hover:text-stone-700 transition cursor-pointer">
                <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M6 18L18 6M6 6l12 12" /></svg>
              </button>
            </div>

            <div className="grid grid-cols-3 gap-3 mb-6">
              <div className="bg-teal-50/70 border border-teal-200 rounded-xl p-4 text-center">
                <div className="text-2xl font-serif font-bold text-teal-900">{selectedContent.quality_score?.toFixed(1) ?? 'N/A'}</div>
                <div className="text-[10px] font-bold text-teal-700 uppercase tracking-wider">Quality</div>
              </div>
              <div className="bg-stone-100 border border-stone-200 rounded-xl p-4 text-center">
                <div className="text-2xl font-serif font-bold text-zinc-900">{selectedContent.hallucination_rate ? (selectedContent.hallucination_rate * 100).toFixed(1) + '%' : '0%'}</div>
                <div className="text-[10px] font-bold text-stone-700 uppercase tracking-wider">Hallucination</div>
              </div>
              <div className="bg-stone-50 border border-stone-200 rounded-xl p-4 text-center">
                <div className="text-2xl font-serif font-bold text-stone-900">{selectedContent.citation_coverage?.toFixed(1) ?? '100'}%</div>
                <div className="text-[10px] font-bold text-stone-600 uppercase tracking-wider">Citations</div>
              </div>
            </div>

            <div className="mb-4">
              <h3 className="text-xs font-bold text-stone-600 uppercase tracking-wider mb-2">Final Content</h3>
              <div className="bg-[#faf7f2] rounded-xl p-4 text-xs text-stone-800 whitespace-pre-wrap max-h-60 overflow-y-auto border border-stone-200 leading-relaxed font-sans">
                {selectedContent.final_text || 'No final text available.'}
              </div>
            </div>

            <div>
              <h3 className="text-xs font-bold text-stone-600 uppercase tracking-wider mb-2">Draft Version</h3>
              <div className="bg-[#faf7f2]/60 rounded-xl p-4 text-xs text-stone-600 whitespace-pre-wrap max-h-40 overflow-y-auto border border-stone-200 leading-relaxed">
                {selectedContent.draft_text || 'No draft text available.'}
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default HistoryPage;
