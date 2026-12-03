import React from 'react';

const QualityScore = ({ metrics }) => {
  if (!metrics) return null;

  const { composite_score, grade_level, adherence_score, target_grade, breakdown } = metrics;
  const mainScore = composite_score ?? adherence_score ?? 0;

  let theme = {
    bg: 'bg-teal-50/70',
    border: 'border-teal-200/80',
    iconBg: 'bg-teal-100',
    iconText: 'text-teal-700',
    title: 'text-teal-900',
    desc: 'text-teal-700'
  };

  if (mainScore < 75) {
    theme = {
      bg: 'bg-amber-50/70',
      border: 'border-amber-200/80',
      iconBg: 'bg-amber-100',
      iconText: 'text-amber-700',
      title: 'text-amber-900',
      desc: 'text-amber-700'
    };
  }
  if (mainScore < 50) {
    theme = {
      bg: 'bg-rose-50/70',
      border: 'border-rose-200/80',
      iconBg: 'bg-rose-100',
      iconText: 'text-rose-700',
      title: 'text-rose-900',
      desc: 'text-rose-700'
    };
  }

  const breakdownItems = breakdown ? [
    { label: 'Factuality', value: breakdown.factuality, weight: '30%' },
    { label: 'Audience', value: breakdown.audience_alignment, weight: '25%' },
    { label: 'Citations', value: breakdown.citation_coverage, weight: '20%' },
    { label: 'Platform', value: breakdown.platform_compliance, weight: '15%' },
    { label: 'Readability', value: breakdown.readability_match, weight: '10%' },
  ] : [];

  return (
    <div className={`p-5 rounded-xl border ${theme.bg} ${theme.border} transition-all`}>
      <div className="flex items-center justify-between mb-3">
        <div className="flex items-center gap-3">
          <div className={`${theme.iconBg} p-2 rounded-lg ${theme.iconText}`}>
            <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
            </svg>
          </div>
          <div>
            <h4 className={`font-serif font-bold text-base ${theme.title}`}>
              Quality Score
            </h4>
            <p className={`text-xs font-medium ${theme.desc}`}>
              Target Grade: {target_grade} | Actual: {grade_level}
            </p>
          </div>
        </div>
        <div className="text-right">
          <div className="text-3xl font-serif font-extrabold text-stone-900 tracking-tight">
            {mainScore.toFixed ? mainScore.toFixed(1) : mainScore}
          </div>
          <div className="text-[10px] text-stone-500 font-bold uppercase tracking-wider">Composite</div>
        </div>
      </div>

      {breakdownItems.length > 0 && (
        <div className="grid grid-cols-5 gap-1.5 mt-3 pt-3 border-t border-stone-200/60">
          {breakdownItems.map((item, i) => (
            <div key={i} className="text-center">
              <div className="text-[10px] font-bold text-stone-500 mb-0.5">{item.label}</div>
              <div className="text-xs font-bold text-stone-800">{item.value?.toFixed?.(0) ?? 'N/A'}</div>
              <div className="text-[9px] text-stone-400">{item.weight}</div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

export default QualityScore;
