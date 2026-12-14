import React, { useState } from 'react'
import { Award, Cpu, Layers, BarChart3 } from 'lucide-react'

export default function ModelArena({ modelsData }) {
  const comparison = modelsData?.comparison || []
  const [selectedModel, setSelectedModel] = useState(
    comparison.find((m) => m.model === 'rf_classifier')?.model || comparison[0]?.model || ''
  )

  const active = comparison.find((m) => m.model === selectedModel) || comparison[0]

  return (
    <div className="space-y-6">
      <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
        {comparison.map((item) => {
          const isSelected = active?.model === item.model
          return (
            <button
              key={item.model}
              onClick={() => setSelectedModel(item.model)}
              className={`cursor-pointer rounded-2xl border p-4 text-left transition-all duration-200 ${
                isSelected
                  ? 'border-cyan-400/70 bg-slate-800/90 shadow-lg shadow-cyan-950/30'
                  : 'border-slate-800 bg-slate-900/70 hover:border-slate-700 hover:bg-slate-800/50'
              }`}
            >
              <div className="flex items-center justify-between gap-2">
                <span className="font-mono text-xs font-semibold text-cyan-400 uppercase">
                  {item.model}
                </span>
                {item.edge_exported && (
                  <span className="inline-flex items-center gap-1 rounded-full bg-emerald-500/15 px-2 py-0.5 text-[10px] font-semibold text-emerald-300">
                    <Cpu className="h-3 w-3" /> ESP32 EDGE
                  </span>
                )}
              </div>
              <div className="mt-1.5 text-sm font-semibold text-slate-100">
                {item.algorithm}
              </div>
              <div className="text-xs text-slate-400">{item.paradigm}</div>

              <div className="mt-4 grid grid-cols-2 gap-2 border-t border-slate-800 pt-3 font-mono text-xs">
                <div>
                  <div className="text-slate-400">Binary Acc</div>
                  <div className="text-base font-bold text-slate-100">
                    {item.accuracy != null ? `${(item.accuracy * 100).toFixed(1)}%` : 'Unlabeled'}
                  </div>
                </div>
                <div>
                  <div className="text-slate-400">
                    {item.multiclass_accuracy != null ? 'Multi-Class' : 'Binary F1'}
                  </div>
                  <div className="text-base font-bold text-emerald-400">
                    {item.multiclass_accuracy != null
                      ? `${(item.multiclass_accuracy * 100).toFixed(1)}%`
                      : item.f1_score != null
                        ? `${(item.f1_score * 100).toFixed(1)}%`
                        : 'N/A'}
                  </div>
                </div>
              </div>
            </button>
          )
        })}
      </div>

      {active && (
        <div className="grid gap-6 lg:grid-cols-2">
          <div className="rounded-2xl border border-slate-800 bg-slate-900/70 p-5">
            <div className="flex items-center gap-2 text-sm font-semibold text-slate-100">
              <Layers className="h-4 w-4 text-cyan-400" />
              <span>Model Diagnostics: {active.algorithm}</span>
            </div>

            <div className="mt-4 grid grid-cols-2 gap-3 font-mono text-xs sm:grid-cols-4">
              <div className="rounded-xl bg-slate-950/70 p-3">
                <div className="text-slate-400">Accuracy</div>
                <div className="mt-1 text-lg font-bold text-slate-100">
                  {active.accuracy != null ? `${(active.accuracy * 100).toFixed(1)}%` : '—'}
                </div>
              </div>
              <div className="rounded-xl bg-slate-950/70 p-3">
                <div className="text-slate-400">Precision</div>
                <div className="mt-1 text-lg font-bold text-slate-100">
                  {active.precision != null ? `${(active.precision * 100).toFixed(1)}%` : '—'}
                </div>
              </div>
              <div className="rounded-xl bg-slate-950/70 p-3">
                <div className="text-slate-400">Recall</div>
                <div className="mt-1 text-lg font-bold text-slate-100">
                  {active.recall != null ? `${(active.recall * 100).toFixed(1)}%` : '—'}
                </div>
              </div>
              <div className="rounded-xl bg-slate-950/70 p-3">
                <div className="text-slate-400">F1 Score</div>
                <div className="mt-1 text-lg font-bold text-emerald-400">
                  {active.f1_score != null ? `${(active.f1_score * 100).toFixed(1)}%` : '—'}
                </div>
              </div>
            </div>

            <div className="mt-4 space-y-2 text-xs text-slate-300">
              <div>
                <span className="text-slate-400">Input Features: </span>
                <span className="font-mono text-cyan-300">{active.features?.join(', ')}</span>
              </div>
              <div>
                <span className="text-slate-400">Train / Test Samples: </span>
                <span className="font-mono">
                  {active.training_samples} / {active.test_samples ?? 'N/A'}
                </span>
              </div>
            </div>

            {active.feature_importances && (
              <div className="mt-5 space-y-2.5 border-t border-slate-800 pt-4">
                <div className="flex items-center gap-2 text-xs font-semibold tracking-wide text-slate-300 uppercase">
                  <BarChart3 className="h-3.5 w-3.5 text-emerald-400" />
                  Feature Importance
                </div>
                {Object.entries(active.feature_importances).map(([feat, score]) => (
                  <div key={feat} className="space-y-1">
                    <div className="flex justify-between font-mono text-xs">
                      <span className="text-slate-300">{feat}</span>
                      <span className="text-emerald-300">{(score * 100).toFixed(1)}%</span>
                    </div>
                    <div className="h-2 overflow-hidden rounded-full bg-slate-800">
                      <div
                        className="h-full rounded-full bg-gradient-to-r from-cyan-500 to-emerald-400"
                        style={{ width: `${Math.min(100, score * 100)}%` }}
                      />
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>

          <div className="rounded-2xl border border-slate-800 bg-slate-900/70 p-5">
            <div className="flex items-center gap-2 text-sm font-semibold text-slate-100">
              <Award className="h-4 w-4 text-emerald-400" />
              <span>
                {active.multiclass_confusion_matrix
                  ? '6-Class Fault Confusion Matrix (Test Split)'
                  : 'Binary Anomaly Confusion Matrix (Test Split)'}
              </span>
            </div>

            {active.multiclass_confusion_matrix ? (
              <div className="mt-4 overflow-x-auto">
                <table className="w-full border-collapse font-mono text-xs">
                  <thead>
                    <tr>
                      <th className="p-2 text-left text-slate-400">Actual \ Pred</th>
                      {active.class_labels.map((lbl) => (
                        <th key={lbl} className="p-2 text-center text-slate-300">
                          {lbl === 'None' ? 'Normal' : lbl.replace(/_/g, ' ').slice(0, 10)}
                        </th>
                      ))}
                    </tr>
                  </thead>
                  <tbody>
                    {active.multiclass_confusion_matrix.map((row, rIdx) => (
                      <tr key={rIdx} className="border-t border-slate-800">
                        <td className="p-2 text-slate-300">
                          {active.class_labels[rIdx] === 'None'
                            ? 'Normal'
                            : active.class_labels[rIdx].replace(/_/g, ' ')}
                        </td>
                        {row.map((val, cIdx) => (
                          <td
                            key={cIdx}
                            className={`p-2 text-center font-bold ${
                              rIdx === cIdx && val > 0
                                ? 'bg-emerald-500/20 text-emerald-300'
                                : val > 0
                                  ? 'bg-red-500/20 text-red-300'
                                  : 'text-slate-600'
                            }`}
                          >
                            {val}
                          </td>
                        ))}
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            ) : active.confusion_matrix ? (
              <div className="mt-5 grid grid-cols-2 gap-3 font-mono text-sm">
                <div className="rounded-xl border border-emerald-500/30 bg-emerald-950/20 p-4">
                  <div className="text-xs text-slate-400">True Normal (TN)</div>
                  <div className="mt-1 text-2xl font-bold text-emerald-300">
                    {active.confusion_matrix[0][0]}
                  </div>
                </div>
                <div className="rounded-xl border border-amber-500/30 bg-amber-950/20 p-4">
                  <div className="text-xs text-slate-400">False Alarm (FP)</div>
                  <div className="mt-1 text-2xl font-bold text-amber-300">
                    {active.confusion_matrix[0][1]}
                  </div>
                </div>
                <div className="rounded-xl border border-red-500/30 bg-red-950/20 p-4">
                  <div className="text-xs text-slate-400">Missed Fault (FN)</div>
                  <div className="mt-1 text-2xl font-bold text-red-300">
                    {active.confusion_matrix[1][0]}
                  </div>
                </div>
                <div className="rounded-xl border border-cyan-500/30 bg-cyan-950/20 p-4">
                  <div className="text-xs text-slate-400">Detected Fault (TP)</div>
                  <div className="mt-1 text-2xl font-bold text-cyan-300">
                    {active.confusion_matrix[1][1]}
                  </div>
                </div>
              </div>
            ) : (
              <p className="mt-4 text-sm text-slate-400">
                Confusion matrix is unavailable for unlabeled live retraining runs.
              </p>
            )}
          </div>
        </div>
      )}
    </div>
  )
}
