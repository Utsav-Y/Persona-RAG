import React, { useState, useEffect } from 'react';
import { API_BASE_URL } from '../config';

const CorpusManager = () => {
  const [documents, setDocuments] = useState([]);
  const [loading, setLoading] = useState(true);
  const [uploading, setUploading] = useState(false);
  const [searchQuery, setSearchQuery] = useState('');
  const [searchResults, setSearchResults] = useState(null);
  const [fetchError, setFetchError] = useState(false);

  const fetchDocuments = () => {
    const controller = new AbortController();
    const timeout = setTimeout(() => controller.abort(), 15000);

    fetch(`${API_BASE_URL}/api/v1/corpus/documents`, { signal: controller.signal })
      .then(res => res.json())
      .then(data => {
        setDocuments(Array.isArray(data) ? data : []);
        setLoading(false);
      })
      .catch(err => {
        console.error(err);
        setFetchError(true);
        setLoading(false);
      })
      .finally(() => clearTimeout(timeout));
  };

  useEffect(() => {
    fetchDocuments();
  }, []);

  const handleFileUpload = async (e) => {
    const file = e.target.files[0];
    if (!file) return;

    setUploading(true);
    const formData = new FormData();
    formData.append('file', file);

    try {
      const res = await fetch(`${API_BASE_URL}/api/v1/corpus/documents`, {
        method: 'POST',
        body: formData,
      });
      if (res.ok) {
        fetchDocuments();
      } else {
        const err = await res.json();
        alert(`Upload failed: ${err.detail || 'Unknown error'}`);
      }
    } catch (err) {
      alert(`Upload error: ${err.message}`);
    } finally {
      setUploading(false);
    }
  };

  const handleSearch = async (e) => {
    e.preventDefault();
    if (!searchQuery.trim()) return;

    try {
      const res = await fetch(`${API_BASE_URL}/api/v1/corpus/search`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ query: searchQuery, n_results: 5 }),
      });
      const data = await res.json();
      setSearchResults(data);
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
        <p className="text-stone-500 text-sm mb-4">The server may be waking up (free tier). Please wait 30 seconds and retry.</p>
        <button onClick={() => { setFetchError(false); setLoading(true); fetchDocuments(); }} className="px-6 py-2.5 bg-zinc-900 text-white rounded-xl text-sm font-bold hover:bg-zinc-700 transition cursor-pointer">
          Retry
        </button>
      </div>
    );
  }

  return (
    <div className="max-w-5xl mx-auto">
      <div className="text-center mb-10">
        <span className="inline-block px-3 py-1 bg-[#f5f2eb] text-teal-800 text-xs font-bold uppercase tracking-wider rounded-full mb-3 border border-stone-200">
          Knowledge Base
        </span>
        <h1 className="text-4xl md:text-5xl font-serif font-extrabold text-stone-900 mb-3 tracking-tight">
          Corpus Manager
        </h1>
        <p className="text-base text-stone-600 max-w-xl mx-auto">
          Upload reference documents, inspect vector embeddings, and test retrieval grounding.
        </p>
      </div>

      {/* Upload Section */}
      <div className="bg-white p-8 rounded-2xl shadow-xs border border-stone-200/90 mb-8">
        <h2 className="text-xl font-serif font-bold text-stone-900 mb-4 flex items-center gap-2">
          <svg className="w-5 h-5 text-zinc-800" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-8l-4-4m0 0L8 8m4-4v12" />
          </svg>
          Upload Document
        </h2>
        <div className="flex items-center gap-4">
          <label className="flex-1 cursor-pointer">
            <input
              type="file"
              accept=".txt,.md,.pdf"
              onChange={handleFileUpload}
              className="hidden"
            />
            <div className="border-2 border-dashed border-stone-300 rounded-xl p-8 text-center hover:border-zinc-800 hover:bg-stone-100/50 transition-all bg-[#faf7f2]/40">
              {uploading ? (
                <span className="text-zinc-900 font-bold text-sm">Uploading & Vectorizing Document...</span>
              ) : (
                <span className="text-stone-600 text-sm">
                  Click or drag to upload a <strong className="text-stone-900">.txt</strong>, <strong className="text-stone-900">.md</strong>, or <strong className="text-stone-900">.pdf</strong> file
                </span>
              )}
            </div>
          </label>
        </div>
      </div>

      {/* Search Section */}
      <div className="bg-white p-8 rounded-2xl shadow-xs border border-stone-200/90 mb-8">
        <h2 className="text-xl font-serif font-bold text-stone-900 mb-4 flex items-center gap-2">
          <svg className="w-5 h-5 text-teal-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
          </svg>
          Test Retrieval (Qdrant Vector Search)
        </h2>
        <form onSubmit={handleSearch} className="flex gap-3">
          <input
            type="text"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            placeholder="Enter a test query to search vector store..."
            className="flex-1 p-3.5 border border-stone-200 rounded-xl focus:ring-2 focus:ring-zinc-800/20 focus:border-zinc-800 outline-none transition-all bg-[#faf7f2]/50 text-stone-900 text-sm"
          />
          <button
            type="submit"
            className="px-6 py-3.5 bg-teal-600 hover:bg-teal-700 text-white rounded-xl font-bold text-sm shadow-xs transition-all cursor-pointer"
          >
            Search
          </button>
        </form>

        {searchResults && (
          <div className="mt-6 space-y-3">
            <h3 className="text-xs font-bold text-stone-500 uppercase tracking-wider">Retrieval Results ({searchResults.results?.length || 0})</h3>
            {searchResults.results?.map((r, i) => (
              <div key={i} className="bg-[#faf7f2]/70 rounded-xl p-4 border border-stone-200">
                <p className="text-xs text-stone-800 leading-relaxed">{r.text?.substring(0, 300)}...</p>
                <div className="mt-2 text-[10px] text-stone-500 font-semibold">Similarity Score: {r.score?.toFixed(4)}</div>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Indexed Documents */}
      <div className="bg-white p-8 rounded-2xl shadow-xs border border-stone-200/90">
        <h2 className="text-xl font-serif font-bold text-stone-900 mb-4 flex items-center gap-2">
          <svg className="w-5 h-5 text-stone-700" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M19 11H5m14 0a2 2 0 012 2v6a2 2 0 01-2 2H5a2 2 0 01-2-2v-6a2 2 0 012-2m14 0V9a2 2 0 00-2-2M5 11V9a2 2 0 012-2m0 0V5a2 2 0 012-2h6a2 2 0 012 2v2M7 7h10" />
          </svg>
          Indexed Corpus ({documents.length})
        </h2>
        {documents.length === 0 ? (
          <p className="text-stone-400 text-center py-8 text-sm">No documents ingested yet. Upload your first document above!</p>
        ) : (
          <div className="space-y-3">
            {documents.map((doc, i) => (
              <div key={doc.id || i} className="flex items-center justify-between bg-[#faf7f2]/60 rounded-xl p-4 border border-stone-200/80">
                <div>
                  <div className="font-bold text-stone-900 text-sm">{doc.title}</div>
                  <div className="text-xs text-stone-500 mt-0.5">{doc.source_url_or_filename} · {doc.source_type}</div>
                </div>
                <div className="text-xs text-stone-400">
                  {doc.ingested_at ? new Date(doc.ingested_at).toLocaleDateString() : ''}
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

export default CorpusManager;
