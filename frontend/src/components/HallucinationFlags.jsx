import React from 'react';

const HallucinationFlags = ({ stats }) => {
  if (!stats) return null;

  const { rate, total_claims, unsupported } = stats;
  const isHighRisk = rate > 0.2;

  return (
    <div className={`p-5 rounded-xl border flex items-center justify-between ${isHighRisk ? 'bg-orange-50/70 border-orange-200/80' : 'bg-teal-50/70 border-teal-200/80'}`}>
      <div className="flex items-center gap-3">
        {isHighRisk ? (
          <div className="bg-orange-100 p-2 rounded-lg text-orange-700">
            <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
            </svg>
          </div>
        ) : (
          <div className="bg-teal-100 p-2 rounded-lg text-teal-700">
            <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
            </svg>
          </div>
        )}
        
        <div>
          <h4 className={`font-serif font-bold text-base ${isHighRisk ? 'text-orange-900' : 'text-teal-900'}`}>
            Hallucination Shield
          </h4>
          <p className={`text-xs font-medium ${isHighRisk ? 'text-orange-700' : 'text-teal-700'}`}>
            {unsupported > 0 
              ? `${unsupported} of ${total_claims} claims were unsupported and adjusted.` 
              : `All ${total_claims} factual claims were fully supported by corpus.`}
          </p>
        </div>
      </div>
      <div className="text-right">
        <div className="text-3xl font-serif font-extrabold text-stone-900">
          {((1 - rate) * 100).toFixed(0)}%
        </div>
        <div className="text-[10px] text-stone-500 font-bold uppercase tracking-wider">Factual</div>
      </div>
    </div>
  );
};

export default HallucinationFlags;
