import React, { useState, useEffect } from 'react';
import { API_BASE_URL } from '../config';

const GenerateForm = ({ onGenerate }) => {
  const [topic, setTopic] = useState('');
  const [personaId, setPersonaId] = useState('');
  const [personas, setPersonas] = useState([]);
  const [loading, setLoading] = useState(false);
  const [platforms, setPlatforms] = useState({
    blog: true,
    twitter: false,
    linkedin: false,
    product: false,
    newsletter: false
  });

  const [retrievalMode, setRetrievalMode] = useState('auto'); // 'auto' | 'kb' | 'internet'

  useEffect(() => {
    fetch(`${API_BASE_URL}/api/v1/personas`)
      .then(res => res.json())
      .then(data => {
        const list = Array.isArray(data) ? data : [];
        setPersonas(list);
        if (list.length > 0) setPersonaId(list[0].id.toString());
        else setPersonaId('');
      })
      .catch(err => {
        console.error(err);
        setPersonas([]);
      });
  }, []);

  const safePersonas = Array.isArray(personas) ? personas : [];

  const handlePlatformChange = (platform) => {
    setPlatforms(prev => ({
      ...prev,
      [platform]: !prev[platform]
    }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!topic.trim()) return;

    const selectedPlatforms = Object.keys(platforms).filter(key => platforms[key]);
    if (selectedPlatforms.length === 0) {
      alert("Please select at least one target platform.");
      return;
    }

    setLoading(true);
    try {
      await onGenerate(topic, personaId ? parseInt(personaId) : null, selectedPlatforms, retrievalMode);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="bg-white p-8 rounded-2xl shadow-xs border border-stone-200/90 w-full max-w-2xl mx-auto mb-10 transition-all">
      <h2 className="text-2xl font-serif font-extrabold mb-6 text-stone-900 tracking-tight flex items-center gap-2">
        <svg className="w-6 h-6 text-zinc-800" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M13 10V3L4 14h7v7l9-11h-7z" />
        </svg>
        Generate Content
      </h2>

      <form onSubmit={handleSubmit} className="flex flex-col gap-6">
        {/* Topic Input */}
        <div>
          <label htmlFor="topic" className="block text-xs font-bold uppercase tracking-wider text-stone-600 mb-2">
            Topic or Prompt
          </label>
          <textarea
            id="topic"
            value={topic}
            onChange={(e) => setTopic(e.target.value)}
            placeholder="e.g. Write a guide on the impact of RAG in enterprise applications..."
            className="w-full p-4 border border-stone-200 rounded-xl focus:ring-2 focus:ring-zinc-800/20 focus:border-zinc-800 outline-none transition-all resize-none shadow-xs bg-[#faf7f2]/50 text-stone-900 text-sm"
            rows={4}
            required
          />
        </div>

        {/* Source Retrieval Mode Selector */}
        <div>
          <label htmlFor="retrievalMode" className="block text-xs font-bold uppercase tracking-wider text-stone-600 mb-2">
            Source Retrieval Mode
          </label>
          <div className="relative">
            <select
              id="retrievalMode"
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

        {/* Persona Selection */}
        <div>
          <label htmlFor="persona" className="block text-xs font-bold uppercase tracking-wider text-stone-600 mb-2">
            Target Persona
          </label>
          <div className="relative">
            <select
              id="persona"
              value={personaId}
              onChange={(e) => setPersonaId(e.target.value)}
              className="w-full p-3.5 border border-stone-200 rounded-xl focus:ring-2 focus:ring-zinc-800/20 focus:border-zinc-800 outline-none transition-all shadow-xs bg-[#faf7f2]/50 text-stone-900 text-sm appearance-none cursor-pointer pr-10 font-medium"
            >
              {safePersonas.length === 0 ? (
                <option value="">No personas available</option>
              ) : (
                safePersonas.map(p => (
                  <option key={p.id} value={p.id}>
                    {p.name} — {p.expertise_level}, {p.tone} tone (Grade {p.reading_level})
                  </option>
                ))
              )}
            </select>
            <div className="pointer-events-none absolute inset-y-0 right-4 flex items-center">
              <svg className="w-5 h-5 text-stone-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M19 9l-7 7-7-7"/>
              </svg>
            </div>
          </div>
        </div>

        {/* Target Platforms */}
        <div>
          <label className="block text-xs font-bold uppercase tracking-wider text-stone-600 mb-3">
            Target Platforms
          </label>
          <div className="flex flex-wrap gap-2.5">
            {['blog', 'twitter', 'linkedin', 'product', 'newsletter'].map(platform => (
              <label
                key={platform}
                className={`flex items-center gap-2 cursor-pointer px-4 py-2.5 rounded-xl border transition-all text-sm font-semibold ${
                  platforms[platform]
                    ? 'border-zinc-900 bg-stone-100 text-zinc-900 shadow-xs'
                    : 'border-stone-200 hover:border-stone-300 bg-[#faf7f2]/60 text-stone-600'
                }`}
              >
                <input
                  type="checkbox"
                  checked={platforms[platform]}
                  onChange={() => handlePlatformChange(platform)}
                  className="hidden"
                />
                <span className="capitalize">{platform}</span>
                {platforms[platform] && (
                  <svg className="w-4 h-4 text-zinc-900" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="3" d="M5 13l4 4L19 7" />
                  </svg>
                )}
              </label>
            ))}
          </div>
        </div>

        {/* Submit Button */}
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
              Generating PersonaRAG Draft...
            </span>
          ) : (
            'Generate Content'
          )}
        </button>
      </form>
    </div>
  );
};

export default GenerateForm;
