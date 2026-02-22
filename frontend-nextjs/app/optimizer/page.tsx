/**
 * Model Optimizer Page
 */

'use client';

import { useState } from 'react';
import PageLayout from '@/components/PageLayout';
import FormGroup from '@/components/FormGroup';
import Alert from '@/components/Alert';
import { apiClient, RecommendationResponse } from '@/lib/api-client';
import { useRecommendationStore } from '@/lib/store';
import toast from 'react-hot-toast';

export default function Optimizer() {
  const recStore = useRecommendationStore();
  const [result, setResult] = useState<RecommendationResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleOptimize = async () => {
    if (!recStore.taskDescription.trim()) {
      toast.error('✕ Please enter a task description');
      return;
    }

    setLoading(true);
    setError(null);

    try {
      const response = await apiClient.recommendModel(
        recStore.taskDescription,
        recStore.qualityRequirement,
        recStore.budgetLimit
      );

      setResult(response);
      recStore.setRecommendation(response);
      toast.success('✓ Recommendation generated');
    } catch (err) {
      const errorMsg = err instanceof Error ? err.message : 'Failed to get recommendation';
      setError(errorMsg);
      toast.error(`✕ ${errorMsg}`);
    } finally {
      setLoading(false);
    }
  };

  return (
    <PageLayout
      title="✨ Model Optimizer"
      description="Get AI-powered model recommendations for your specific tasks"
    >
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        {/* Input Form */}
        <div className="card">
          <h2 className="text-xl font-bold text-white mb-6">Task Configuration</h2>

          <FormGroup label="Task Description">
            <textarea
              className="input min-h-32"
              value={recStore.taskDescription}
              onChange={(e) => recStore.setTaskDescription(e.target.value)}
              placeholder="e.g., Image analysis and content moderation for social media posts"
            />
            <p className="text-slate-400 text-sm mt-1">
              Describe what you want the model to do for better recommendations
            </p>
          </FormGroup>

          <FormGroup label="Quality Requirement">
            <select
              className="input"
              value={recStore.qualityRequirement}
              onChange={(e) =>
                recStore.setQualityRequirement(
                  e.target.value as 'low' | 'medium' | 'high'
                )
              }
            >
              <option value="low">Low Cost (Quality ≥ 7.0/10)</option>
              <option value="medium">Balanced (Quality ≥ 8.0/10)</option>
              <option value="high">High Quality (Quality ≥ 8.5/10)</option>
            </select>
          </FormGroup>

          <FormGroup label="Budget Limit (Optional, USD)">
            <input
              type="number"
              className="input"
              value={recStore.budgetLimit || ''}
              onChange={(e) => recStore.setBudgetLimit(e.target.value ? parseFloat(e.target.value) : undefined)}
              placeholder="e.g., 0.05"
              min="0"
              step="0.001"
            />
            <p className="text-slate-400 text-sm mt-1">
              Leave empty for no limit
            </p>
          </FormGroup>

          <button
            className="btn btn-primary w-full mt-6"
            onClick={handleOptimize}
            disabled={loading}
          >
            {loading ? '🔄 Analyzing...' : 'Get Recommendation'}
          </button>
        </div>

        {/* Results */}
        <div>
          {error && <Alert type="error" message={error} onClose={() => setError(null)} />}

          {result && (
            <div className="space-y-4">
              {/* Primary Recommendation */}
              <div className="bg-indigo-500/10 border border-indigo-400 rounded-lg p-6">
                <div className="flex items-center justify-between mb-4">
                  <h3 className="text-lg font-bold text-white">Recommended Model</h3>
                  <span className="badge badge-primary">Primary</span>
                </div>

                <div className="mb-4">
                  <p className="text-2xl font-bold text-indigo-300">
                    {result.primary_recommendation.provider.toUpperCase()} -{' '}
                    {result.primary_recommendation.model}
                  </p>
                  <p className="text-slate-400 text-sm mt-2">
                    {result.primary_recommendation.reasoning}
                  </p>
                </div>

                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <p className="text-slate-400 text-sm">Cost</p>
                    <p className="text-lg font-semibold text-white">
                      ${result.primary_recommendation.cost_usd.toFixed(4)}
                    </p>
                    <p className="text-sm text-green-400">
                      ₹{result.primary_recommendation.cost_inr.toFixed(2)}
                    </p>
                  </div>
                  <div>
                    <p className="text-slate-400 text-sm">Quality</p>
                    <p className="text-lg font-semibold text-white">
                      {result.primary_recommendation.quality_score}/10
                    </p>
                    <p className="text-sm text-blue-400">
                      Speed: {result.primary_recommendation.speed_score}/10
                    </p>
                  </div>
                </div>
              </div>

              {/* Alternatives */}
              {result.alternatives.length > 0 && (
                <div>
                  <h4 className="text-md font-semibold text-white mb-3">Alternative Options</h4>
                  <div className="space-y-3">
                    {result.alternatives.map((alt, idx) => (
                      <div
                        key={idx}
                        className="bg-slate-800 border border-slate-700 rounded-lg p-4 hover:border-slate-600 transition"
                      >
                        <p className="font-semibold text-slate-100">
                          {alt.provider.toUpperCase()} -{alt.model}
                        </p>
                        <p className="text-slate-400 text-sm mt-1">{alt.trade_off}</p>
                        <div className="flex gap-4 mt-3">
                          <span className="text-sm">
                            <span className="text-slate-400">Cost:</span>{' '}
                            <span className="font-semibold text-white">
                              ${alt.cost_usd.toFixed(4)}
                            </span>
                          </span>
                          <span className="text-sm">
                            <span className="text-slate-400">Quality:</span>{' '}
                            <span className="font-semibold text-white">
                              {alt.quality_score}/10
                            </span>
                          </span>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* Savings */}
              <div className="bg-green-500/10 border border-green-400 rounded-lg p-4">
                <p className="text-green-400 font-semibold">
                  💚 Potential Savings
                </p>
                <p className="text-2xl font-bold text-white mt-1">
                  ${result.savings_potential_usd.toFixed(4)}
                </p>
              </div>
            </div>
          )}

          {!result && !error && (
            <div className="card h-full flex items-center justify-center">
              <div className="text-center">
                <p className="text-4xl mb-2">✨</p>
                <p className="text-slate-400">
                  Describe your task to get AI-powered recommendations
                </p>
              </div>
            </div>
          )}
        </div>
      </div>
    </PageLayout>
  );
}
