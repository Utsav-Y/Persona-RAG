import React, { useState } from 'react';
import CitationPanel from './CitationPanel';
import HallucinationFlags from './HallucinationFlags';
import QualityScore from './QualityScore';

// Simple inline markdown renderer — no external deps, avoids ESM issues
const SimpleMarkdown = ({ children }) => {
  if (!children) return null;
  const paragraphs = String(children).split(/\n\n+/);
  return (
    <div>
      {paragraphs.map((para, i) => {
        if (para.startsWith('# ')) return <h1 key={i} className="text-2xl font-bold mb-3 mt-4">{para.slice(2)}</h1>;
        if (para.startsWith('## ')) return <h2 key={i} className="text-xl font-bold mb-2 mt-3">{para.slice(3)}</h2>;
        if (para.startsWith('### ')) return <h3 key={i} className="text-lg font-semibold mb-2 mt-3">{para.slice(4)}</h3>;
        if (para.startsWith('- ') || para.startsWith('* ')) {
          const items = para.split('\n').filter(l => l.startsWith('- ') || l.startsWith('* '));
          return <ul key={i} className="list-disc pl-5 mb-3 space-y-1">{items.map((item, j) => <li key={j}>{item.slice(2)}</li>)}</ul>;
        }
        return <p key={i} className="mb-3 leading-relaxed">{para}</p>;
      })}
    </div>
  );
};

const ContentPreview = ({ result }) => {
  const [activeTab, setActiveTab] = useState('blog');

  if (!result) return null;

  const { topic, retrieved_chunks, platforms, hallucination_stats, quality_metrics, citations } = result;
  
  const availablePlatforms = Object.keys(platforms || {});
  const currentTab = availablePlatforms.includes(activeTab) ? activeTab : availablePlatforms[0];
  const activeContent = platforms?.[currentTab];

  return (
    <div className="print-card bg-white p-8 rounded-2xl shadow-xs border border-stone-200/90 w-full max-w-5xl mx-auto transition-all">
      {/* Header Info */}
      <div className="border-b border-stone-200/80 pb-5 mb-8 flex flex-col justify-between gap-4">
        <div className="flex justify-between items-start w-full flex-wrap gap-4">
          <div>
            <span className="text-xs font-bold uppercase tracking-wider text-zinc-700 mb-1 block">Generated Article</span>
            <h2 className="text-3xl font-serif font-extrabold text-stone-900 tracking-tight">Generated Result</h2>
          </div>
          <button
            onClick={() => window.print()}
            className="no-print bg-[#faf7f2] border border-stone-300 hover:border-stone-400 hover:bg-stone-50 text-stone-700 hover:text-stone-900 px-4 py-2.5 rounded-xl text-xs font-bold flex items-center gap-2 transition cursor-pointer shadow-xs"
          >
            <svg className="w-4 h-4 text-zinc-700" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M12 10v6m0 0l-3-3m3 3l3-3m2 8H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
            </svg>
            Download PDF
          </button>
        </div>
        <div className="flex flex-wrap gap-4 text-xs text-stone-600 mt-2 font-medium">
          <span className="flex items-center gap-1.5 bg-[#faf7f2] px-3 py-1 rounded-full border border-stone-200">
            <svg className="w-3.5 h-3.5 text-zinc-700" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M7 8h10M7 12h4m1 8l-4-4H5a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v8a2 2 0 01-2 2h-3l-4 4z" />
            </svg>
            {topic}
          </span>
          <span className="flex items-center gap-1.5 bg-[#faf7f2] px-3 py-1 rounded-full border border-stone-200">
            <svg className="w-3.5 h-3.5 text-teal-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M19 11H5m14 0a2 2 0 012 2v6a2 2 0 01-2 2H5a2 2 0 01-2-2v-6a2 2 0 012-2m14 0V9a2 2 0 00-2-2M5 11V9a2 2 0 012-2m0 0V5a2 2 0 012-2h6a2 2 0 012 2v2M7 7h10" />
            </svg>
            {retrieved_chunks} Chunks
          </span>
          <span className="flex items-center gap-1.5 bg-[#faf7f2] px-3 py-1 rounded-full border border-stone-200">
            <svg className="w-3.5 h-3.5 text-stone-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z" />
            </svg>
            {result.persona_used || 'None'}
          </span>
          {result.source_type_used && (
            <span className={`flex items-center gap-1.5 px-3 py-1 rounded-full border font-bold ${
              result.source_type_used === 'Internet'
                ? 'bg-sky-50 text-sky-700 border-sky-200'
                : result.source_type_used === 'Knowledge Base'
                ? 'bg-emerald-50 text-emerald-700 border-emerald-200'
                : 'bg-stone-50 text-stone-600 border-stone-200'
            }`}>
              <svg className="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                {result.source_type_used === 'Internet' ? (
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M21 12a9 9 0 01-9 9m9-9a9 9 0 00-9-9m9 9H3m9 9a9 9 0 01-9-9m9 9c1.657 0 3-4.03 3-9s-1.343-9-3-9m0 18c-1.657 0-3-4.03-3-9s1.343-9 3-9m-9 9a9 9 0 019-9" />
                ) : (
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M3 7v10a2 2 0 002 2h14a2 2 0 002-2V9a2 2 0 00-2-2h-6l-2-2H5a2 2 0 00-2 2z" />
                )}
              </svg>
              Source: {result.source_type_used}
            </span>
          )}
        </div>
      </div>

      {/* Metrics Row */}
      <div className="no-print grid grid-cols-1 lg:grid-cols-2 gap-6 mb-6">
        <QualityScore metrics={quality_metrics} />
        <HallucinationFlags stats={hallucination_stats} />
      </div>

      {/* Platform Tabs */}
      {availablePlatforms.length > 0 && (
        <div className="no-print flex border-b border-stone-200 mb-6 gap-2">
          {availablePlatforms.map(platform => (
            <button
              key={platform}
              onClick={() => setActiveTab(platform)}
              className={`px-4 py-2 font-semibold text-sm capitalize transition-all border-b-2 cursor-pointer ${
                currentTab === platform 
                  ? 'border-zinc-900 text-zinc-900 font-bold' 
                  : 'border-transparent text-stone-500 hover:text-stone-800'
              }`}
            >
              {platform}
            </button>
          ))}
        </div>
      )}

      {/* Content Output */}
      <div className="prose prose-stone max-w-none min-h-[150px] bg-[#faf7f2]/50 p-6 rounded-xl border border-stone-200/70 text-stone-900 leading-relaxed text-sm">
        {activeContent?.content ? (
          <SimpleMarkdown>{activeContent.content}</SimpleMarkdown>
        ) : (
          <p className="text-stone-500 italic">No content generated for this platform.</p>
        )}
      </div>
      <CitationPanel citations={citations} />
    </div>
  );
};

export default ContentPreview;
