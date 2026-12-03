import React from 'react';

const CitationPanel = ({ citations }) => {
  if (!citations || citations.length === 0) {
    return null;
  }

  return (
    <div className="bg-[#faf7f2]/60 p-6 rounded-xl border border-stone-200 mt-8">
      <h3 className="text-base font-serif font-bold text-stone-900 mb-4 flex items-center gap-2">
        <svg className="w-5 h-5 text-zinc-800" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M12 6.253v13m0-13C10.832 5.477 9.246 5 7.5 5S4.168 5.477 3 6.253v13C4.168 18.477 5.754 18 7.5 18s3.332.477 4.5 1.253m0-13C13.168 5.477 14.754 5 16.5 5c1.747 0 3.332.477 4.5 1.253v13C19.832 18.477 18.247 18 16.5 18c-1.746 0-3.332.477-4.5 1.253" />
        </svg>
        Sources & Citations
      </h3>
      <div className="space-y-3">
        {citations.map((cite) => (
          <div key={cite.id} className="flex gap-3 items-start bg-white p-3.5 rounded-lg border border-stone-200/80 text-xs">
            <span className="flex-shrink-0 bg-stone-100 text-zinc-900 border border-stone-200 font-bold px-2 py-0.5 rounded">
              [{cite.id}]
            </span>
            <div>
              <p className="font-semibold text-stone-900">{cite.source}</p>
              <p className="text-stone-600 italic mt-0.5">"{cite.snippet}"</p>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

export default CitationPanel;
