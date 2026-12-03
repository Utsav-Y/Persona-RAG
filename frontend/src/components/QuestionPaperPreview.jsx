import React, { useState } from 'react';

const RBT_COLORS = {
  remember:   { bg: 'bg-sky-50',     text: 'text-sky-800',     border: 'border-sky-200',     barBg: 'bg-sky-500' },
  understand: { bg: 'bg-emerald-50', text: 'text-emerald-800', border: 'border-emerald-200', barBg: 'bg-emerald-500' },
  apply:      { bg: 'bg-amber-50',   text: 'text-amber-800',   border: 'border-amber-200',   barBg: 'bg-amber-500' },
  analyze:    { bg: 'bg-stone-100',  text: 'text-stone-900',  border: 'border-stone-300',  barBg: 'bg-stone-700' },
  evaluate:   { bg: 'bg-rose-50',    text: 'text-rose-800',    border: 'border-rose-200',    barBg: 'bg-rose-500' },
  create:     { bg: 'bg-violet-50',  text: 'text-violet-800',  border: 'border-violet-200',  barBg: 'bg-violet-500' },
};

const RBT_LABELS = {
  remember: 'Remember', understand: 'Understand', apply: 'Apply',
  analyze: 'Analyze', evaluate: 'Evaluate', create: 'Create',
};

const RbtBadge = ({ level }) => {
  const colors = RBT_COLORS[level] || RBT_COLORS.remember;
  const label = RBT_LABELS[level] || level;
  return (
    <span className={`text-[11px] ${colors.bg} ${colors.text} ${colors.border} border px-2.5 py-0.5 rounded-full font-bold whitespace-nowrap capitalize`}>
      {label}
    </span>
  );
};

const QuestionPaperPreview = ({ paper }) => {
  const [showAnswerKey, setShowAnswerKey] = useState(false);

  if (!paper) return null;

  const { sections, total_marks, topic, rbt_levels, rbt_distribution, retrieved_chunks } = paper;

  const allCounts = rbt_distribution ? Object.values(rbt_distribution).map(d => d.count) : [];
  const maxCount = Math.max(...allCounts, 1);

  return (
    <div className="print-card bg-white rounded-2xl shadow-xs border border-stone-200/90 overflow-hidden transition-all">
      {/* Editorial Header */}
      <div className="bg-[#f5f2eb] border-b border-stone-200 p-8 text-stone-900">
        <div className="flex items-center justify-between flex-wrap gap-4">
          <div className="flex justify-between items-start w-full flex-wrap gap-4">
            <div>
              <span className="text-xs font-bold uppercase tracking-wider text-zinc-700 mb-1 block">Examination Sheet</span>
              <h2 className="text-3xl font-serif font-extrabold tracking-tight">Question Paper</h2>
              <p className="text-stone-600 mt-1 text-base font-medium">{topic}</p>
            </div>
            <button
              onClick={() => window.print()}
              className="no-print bg-white border border-stone-300 hover:border-stone-400 hover:bg-stone-50 text-stone-700 hover:text-stone-900 px-4 py-2.5 rounded-xl text-xs font-bold flex items-center gap-2 transition cursor-pointer shadow-xs"
            >
              <svg className="w-4 h-4 text-zinc-700" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M12 10v6m0 0l-3-3m3 3l3-3m2 8H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
              </svg>
              Download PDF
            </button>
          </div>
          <div className="flex items-center gap-2.5 flex-wrap">
            <span className="bg-white border border-stone-200 px-3.5 py-1.5 rounded-full text-xs font-bold text-stone-800 shadow-xs">
              Total: {total_marks} Marks
            </span>
            <span className="bg-white border border-stone-200 px-3.5 py-1.5 rounded-full text-xs font-bold text-stone-800 shadow-xs">
              {retrieved_chunks} Sources
            </span>
            <span className="bg-white border border-stone-200 px-3.5 py-1.5 rounded-full text-xs font-bold text-stone-800 shadow-xs">
              RBT: {rbt_levels?.length || 6} Levels
            </span>
          </div>
        </div>
      </div>

      {/* RBT Distribution Chart Header */}
      <div className="no-print px-8 pt-6">
        {rbt_distribution && (
          <div className="w-full bg-[#faf7f2]/60 p-4 rounded-xl border border-stone-200/70">
            <h4 className="text-xs font-bold uppercase tracking-wider text-stone-600 mb-3">Bloom's Taxonomy Distribution</h4>
            <div className="space-y-1.5">
              {Object.entries(rbt_distribution).map(([level, data]) => {
                const colors = RBT_COLORS[level] || RBT_COLORS.remember;
                const widthPercent = maxCount > 0 ? (data.count / maxCount) * 100 : 0;
                return (
                  <div key={level} className="flex items-center gap-2.5">
                    <span className="text-xs font-semibold text-stone-600 w-20 text-right">{data.label}</span>
                    <div className="flex-1 h-4 bg-stone-100 rounded-full overflow-hidden">
                      <div
                        className={`h-full ${colors.barBg} rounded-full transition-all duration-500 ease-out flex items-center justify-end pr-1.5`}
                        style={{ width: data.count > 0 ? `${Math.max(widthPercent, 12)}%` : '0%' }}
                      >
                        {data.count > 0 && (
                          <span className="text-white text-[10px] font-bold">{data.count}</span>
                        )}
                      </div>
                    </div>
                    {data.count === 0 && <span className="text-[10px] text-stone-300">0</span>}
                  </div>
                );
              })}
            </div>
          </div>
        )}
      </div>

      {/* Main Question Paper Content */}
      <div className="p-8 space-y-10">
        {/* Section A — MCQs */}
        {sections?.mcq?.questions?.length > 0 && (
          <section>
            <div className="flex items-center gap-3 mb-4">
              <div className="w-8 h-8 bg-teal-100 text-teal-800 rounded-lg flex items-center justify-center font-bold text-sm">
                A
              </div>
              <div>
                <h3 className="text-lg font-serif font-bold text-stone-900">{sections.mcq.title}</h3>
                <p className="text-xs text-stone-500">{sections.mcq.instructions}</p>
              </div>
            </div>
            <div className="space-y-4 ml-1">
              {sections.mcq.questions.map((q, idx) => (
                <div key={idx} className="bg-[#faf7f2]/50 rounded-xl p-5 border border-stone-200/70">
                  <div className="flex justify-between items-start mb-3 gap-2">
                    <p className="font-semibold text-stone-900 text-sm flex-1">
                      <span className="text-teal-700 font-bold mr-2">Q{idx + 1}.</span>
                      {q.question}
                    </p>
                    <div className="flex items-center gap-2 flex-shrink-0">
                      <span className="no-print">
                        <RbtBadge level={q.rbt_level} />
                      </span>
                      <span className="text-xs bg-teal-50 text-teal-800 border border-teal-200 px-2 py-0.5 rounded-full font-bold">
                        {q.marks} {q.marks === 1 ? 'mark' : 'marks'}
                      </span>
                    </div>
                  </div>
                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 ml-4">
                    {Object.entries(q.options || {}).map(([key, value]) => (
                      <div
                        key={key}
                        className="flex items-start gap-2 p-2.5 rounded-lg text-xs bg-white border border-stone-200 text-stone-800"
                      >
                        <span className="font-bold text-stone-400">
                          {key}.
                        </span>
                        <span>{value}</span>
                      </div>
                    ))}
                  </div>
                </div>
              ))}
            </div>
          </section>
        )}

        {/* Section B — Short Answer */}
        {sections?.short_answer?.questions?.length > 0 && (
          <section>
            <div className="flex items-center gap-3 mb-4">
              <div className="w-8 h-8 bg-amber-100 text-amber-800 rounded-lg flex items-center justify-center font-bold text-sm">
                B
              </div>
              <div>
                <h3 className="text-lg font-serif font-bold text-stone-900">{sections.short_answer.title}</h3>
                <p className="text-xs text-stone-500">{sections.short_answer.instructions}</p>
              </div>
            </div>
            <div className="space-y-4 ml-1">
              {sections.short_answer.questions.map((q, idx) => (
                <div key={idx} className="bg-[#faf7f2]/50 rounded-xl p-5 border border-stone-200/70">
                  <div className="flex justify-between items-start gap-2">
                    <p className="font-semibold text-stone-900 text-sm flex-1">
                      <span className="text-amber-700 font-bold mr-2">Q{idx + 1}.</span>
                      {q.question}
                    </p>
                    <div className="flex items-center gap-2 flex-shrink-0">
                      <span className="no-print">
                        <RbtBadge level={q.rbt_level} />
                      </span>
                      <span className="text-xs bg-amber-50 text-amber-800 border border-amber-200 px-2 py-0.5 rounded-full font-bold">
                        {q.marks} marks
                      </span>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </section>
        )}

        {/* Section C — Long Answer */}
        {sections?.long_answer?.questions?.length > 0 && (
          <section>
            <div className="flex items-center gap-3 mb-4">
              <div className="w-8 h-8 bg-rose-100 text-rose-800 rounded-lg flex items-center justify-center font-bold text-sm">
                C
              </div>
              <div>
                <h3 className="text-lg font-serif font-bold text-stone-900">{sections.long_answer.title}</h3>
                <p className="text-xs text-stone-500">{sections.long_answer.instructions}</p>
              </div>
            </div>
            <div className="space-y-4 ml-1">
              {sections.long_answer.questions.map((q, idx) => (
                <div key={idx} className="bg-[#faf7f2]/50 rounded-xl p-5 border border-stone-200/70">
                  <div className="flex justify-between items-start gap-2">
                    <p className="font-semibold text-stone-900 text-sm flex-1">
                      <span className="text-rose-700 font-bold mr-2">Q{idx + 1}.</span>
                      {q.question}
                    </p>
                    <div className="flex items-center gap-2 flex-shrink-0">
                      <span className="no-print">
                        <RbtBadge level={q.rbt_level} />
                      </span>
                      <span className="text-xs bg-rose-50 text-rose-800 border border-rose-200 px-2 py-0.5 rounded-full font-bold">
                        {q.marks} marks
                      </span>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </section>
        )}

        {/* Marks Summary */}
        <div className="bg-[#f5f2eb] rounded-xl p-5 border border-stone-200">
          <h4 className="font-serif font-bold text-stone-800 mb-3 text-sm">Marks Breakdown</h4>
          <div className="grid grid-cols-4 gap-4 text-center">
            <div className="bg-white rounded-lg p-3 border border-stone-200/80">
              <p className="text-2xl font-serif font-extrabold text-teal-700">{sections?.mcq?.total_marks || 0}</p>
              <p className="text-[10px] text-stone-500 font-bold uppercase tracking-wider mt-1">MCQs</p>
            </div>
            <div className="bg-white rounded-lg p-3 border border-stone-200/80">
              <p className="text-2xl font-serif font-extrabold text-amber-700">{sections?.short_answer?.total_marks || 0}</p>
              <p className="text-[10px] text-stone-500 font-bold uppercase tracking-wider mt-1">Short</p>
            </div>
            <div className="bg-white rounded-lg p-3 border border-stone-200/80">
              <p className="text-2xl font-serif font-extrabold text-rose-700">{sections?.long_answer?.total_marks || 0}</p>
              <p className="text-[10px] text-stone-500 font-bold uppercase tracking-wider mt-1">Long</p>
            </div>
            <div className="bg-white rounded-lg p-3 border border-stone-300">
              <p className="text-2xl font-serif font-extrabold text-zinc-900">{total_marks}</p>
              <p className="text-[10px] text-stone-500 font-bold uppercase tracking-wider mt-1">Total</p>
            </div>
          </div>
        </div>

        {/* Toggle Answer Key Card at the bottom */}
        <div className="no-print pt-4 border-t border-dashed border-stone-300">
          <div className="flex flex-col items-center text-center p-6 bg-teal-50/40 rounded-2xl border border-teal-200/80">
            <div className="w-10 h-10 rounded-xl bg-teal-100 text-teal-800 flex items-center justify-center mb-3">
              <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z" />
              </svg>
            </div>
            <h4 className="font-serif font-bold text-stone-900 text-lg mb-1">Answer Key & Solution Guide</h4>
            <p className="text-xs text-stone-600 max-w-md mb-4">
              {showAnswerKey 
                ? 'Answer key is currently revealed below.' 
                : 'Click below to reveal official answers, scoring keys, and explanations.'}
            </p>
            <button
              onClick={() => setShowAnswerKey(!showAnswerKey)}
              className="px-6 py-2.5 rounded-xl text-xs font-bold transition-all cursor-pointer bg-zinc-900 hover:bg-zinc-800 text-white shadow-xs"
            >
              {showAnswerKey ? 'Hide Answer Key' : 'Reveal Answer Key'}
            </button>
          </div>
        </div>

        {/* Dedicated Answer Key Section at Bottom */}
        {showAnswerKey && (
          <div className="mt-8 pt-8 border-t-2 border-dashed border-teal-300 animate-in fade-in slide-in-from-top-4 duration-300">
            <div className="bg-[#faf7f2] rounded-2xl p-6 border border-teal-200">
              <div className="flex items-center gap-3 mb-6 border-b border-teal-200/80 pb-4">
                <span className="bg-teal-700 text-white font-serif font-bold px-3 py-1 rounded-lg text-xs tracking-wider uppercase">
                  Official Key
                </span>
                <h3 className="text-2xl font-serif font-extrabold text-stone-900">
                  Answer Key & Marking Scheme
                </h3>
              </div>

              <div className="space-y-8">
                {/* MCQ Answers */}
                {sections?.mcq?.questions?.length > 0 && (
                  <div>
                    <h4 className="font-serif font-bold text-stone-800 text-base mb-3 flex items-center gap-2">
                      <span className="w-5 h-5 bg-teal-100 text-teal-800 text-xs rounded-full flex items-center justify-center">A</span>
                      Section A — MCQ Answers
                    </h4>
                    <div className="space-y-3">
                      {sections.mcq.questions.map((q, idx) => (
                        <div key={idx} className="bg-white p-4 rounded-xl border border-stone-200/80 text-xs">
                          <div className="flex justify-between font-bold text-stone-900 mb-1.5">
                            <span>Q{idx + 1}. Correct Option: <span className="text-teal-700">{q.correct_answer}</span> — {q.options?.[q.correct_answer]}</span>
                            <span className="text-[10px] text-stone-500">1 Mark</span>
                          </div>
                          {q.explanation && (
                            <p className="text-stone-600 bg-teal-50/60 p-2.5 rounded-lg border border-teal-100 mt-2">
                              <strong className="text-teal-900">Explanation:</strong> {q.explanation}
                            </p>
                          )}
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                {/* Short Answer Solutions */}
                {sections?.short_answer?.questions?.length > 0 && (
                  <div>
                    <h4 className="font-serif font-bold text-stone-800 text-base mb-3 flex items-center gap-2">
                      <span className="w-5 h-5 bg-amber-100 text-amber-800 text-xs rounded-full flex items-center justify-center">B</span>
                      Section B — Short Answer Model Answers
                    </h4>
                    <div className="space-y-3">
                      {sections.short_answer.questions.map((q, idx) => (
                        <div key={idx} className="bg-white p-4 rounded-xl border border-stone-200/80 text-xs space-y-2">
                          <div className="font-bold text-stone-900 flex justify-between">
                            <span>Q{idx + 1}. {q.question}</span>
                            <span className="text-[10px] text-stone-500">{q.marks} Marks</span>
                          </div>
                          <div className="bg-teal-50/60 p-3 rounded-lg border border-teal-100 text-stone-800">
                            <strong className="text-teal-900 block mb-1">Model Answer:</strong>
                            {q.expected_answer}
                          </div>
                          {q.key_points?.length > 0 && (
                            <div className="bg-stone-50 p-2.5 rounded-lg border border-stone-200 text-stone-700">
                              <strong className="text-stone-900 block mb-1">Key Scoring Points:</strong>
                              <ul className="list-disc pl-4 space-y-0.5">
                                {q.key_points.map((pt, pidx) => (
                                  <li key={pidx}>{pt}</li>
                                ))}
                              </ul>
                            </div>
                          )}
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                {/* Long Answer Solutions */}
                {sections?.long_answer?.questions?.length > 0 && (
                  <div>
                    <h4 className="font-serif font-bold text-stone-800 text-base mb-3 flex items-center gap-2">
                      <span className="w-5 h-5 bg-rose-100 text-rose-800 text-xs rounded-full flex items-center justify-center">C</span>
                      Section C — Long Answer Model Answers
                    </h4>
                    <div className="space-y-3">
                      {sections.long_answer.questions.map((q, idx) => (
                        <div key={idx} className="bg-white p-4 rounded-xl border border-stone-200/80 text-xs space-y-2">
                          <div className="font-bold text-stone-900 flex justify-between">
                            <span>Q{idx + 1}. {q.question}</span>
                            <span className="text-[10px] text-stone-500">{q.marks} Marks</span>
                          </div>
                          <div className="bg-teal-50/60 p-3 rounded-lg border border-teal-100 text-stone-800 leading-relaxed">
                            <strong className="text-teal-900 block mb-1">Detailed Model Answer:</strong>
                            {q.expected_answer}
                          </div>
                          {q.key_points?.length > 0 && (
                            <div className="bg-stone-50 p-2.5 rounded-lg border border-stone-200 text-stone-700">
                              <strong className="text-stone-900 block mb-1">Essential Key Points:</strong>
                              <ul className="list-disc pl-4 space-y-0.5">
                                {q.key_points.map((pt, pidx) => (
                                  <li key={pidx}>{pt}</li>
                                ))}
                              </ul>
                            </div>
                          )}
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default QuestionPaperPreview;
