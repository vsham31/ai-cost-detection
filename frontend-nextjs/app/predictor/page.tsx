/**
 * Spending Predictor Page
 */

'use client';

import { useState } from 'react';
import PageLayout from '@/components/PageLayout';
import FormGroup from '@/components/FormGroup';
import Alert from '@/components/Alert';
import { apiClient, PredictionResponse } from '@/lib/api-client';
import { usePredictionStore } from '@/lib/store';
import { parseTokenInput } from '@/lib/utils';
import toast from 'react-hot-toast';

export default function Predictor() {
  const predStore = usePredictionStore();
  const [costInput, setCostInput] = useState(predStore.historicalCosts.join(','));
  const [result, setResult] = useState<PredictionResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handlePredict = async () => {
    const costs = parseTokenInput(costInput);

    if (costs.length < 2) {
      toast.error('✕ Please enter at least 2 cost values');
      return;
    }

    setLoading(true);
    setError(null);

    try {
      const response = await apiClient.predictMonthlySpend(costs, 'ensemble');
      setResult(response);
      predStore.setPrediction(
        response.predicted_monthly_spend_usd,
        response.confidence,
        response.trend
      );
      toast.success('✓ Prediction generated');
    } catch (err) {
      const errorMsg = err instanceof Error ? err.message : 'Failed to predict';
      setError(errorMsg);
      toast.error(`✕ ${errorMsg}`);
    } finally {
      setLoading(false);
    }
  };

  const costs = parseTokenInput(costInput);
  const avgCost = costs.length > 0 ? costs.reduce((a, b) => a + b, 0) / costs.length : 0;
  const minCost = costs.length > 0 ? Math.min(...costs) : 0;
  const maxCost = costs.length > 0 ? Math.max(...costs) : 0;

  return (
    <PageLayout
      title="📈 Cost Predictor"
      description="Forecast your monthly spending with AI-powered predictions"
    >
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        {/* Input Form */}
        <div className="lg:col-span-1">
          <div className="card">
            <h2 className="text-xl font-bold text-white mb-6">Historical Data</h2>

            <FormGroup label="Daily Costs (comma-separated)">
              <textarea
                className="input min-h-32"
                value={costInput}
                onChange={(e) => setCostInput(e.target.value)}
                placeholder="100,105,103,110,115,112,118"
              />
              <p className="text-slate-400 text-sm mt-1">
                Enter your last 7+ days of costs for accurate predictions
              </p>
            </FormGroup>

            <button
              className="btn btn-primary w-full mt-6"
              onClick={handlePredict}
              disabled={loading}
            >
              {loading ? '🔄 Predicting...' : 'Predict Monthly Spend'}
            </button>
          </div>

          {/* Statistics */}
          {costs.length >= 2 && (
            <div className="card mt-6">
              <h3 className="text-lg font-semibold text-white mb-4">Input Statistics</h3>
              <div className="space-y-3">
                <div className="flex justify-between">
                  <span className="text-slate-400">Data Points</span>
                  <span className="font-semibold text-white">{costs.length}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-slate-400">Average</span>
                  <span className="font-semibold text-white">${avgCost.toFixed(2)}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-slate-400">Minimum</span>
                  <span className="font-semibold text-white">${minCost.toFixed(2)}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-slate-400">Maximum</span>
                  <span className="font-semibold text-white">${maxCost.toFixed(2)}</span>
                </div>
              </div>
            </div>
          )}
        </div>

        {/* Results */}
        <div className="lg:col-span-2">
          {error && <Alert type="error" message={error} onClose={() => setError(null)} />}

          {result && (
            <div className="space-y-6">
              {/* Main Prediction */}
              <div className="result-box">
                <h3 className="text-lg font-bold text-white mb-6">Monthly Spending Forecast</h3>

                <div className="grid grid-cols-2 gap-6 mb-6">
                  <div>
                    <p className="text-slate-400 text-sm mb-1">Predicted Spend (USD)</p>
                    <p className="text-4xl font-bold text-indigo-400">
                      ${result.predicted_monthly_spend_usd.toFixed(2)}
                    </p>
                  </div>
                  <div>
                    <p className="text-slate-400 text-sm mb-1">Predicted Spend (INR)</p>
                    <p className="text-4xl font-bold text-green-400">
                      ₹{result.predicted_monthly_spend_inr.toFixed(2)}
                    </p>
                  </div>
                </div>

                <hr className="border-slate-600 mb-6" />

                <div className="grid grid-cols-3 gap-4">
                  <div>
                    <p className="text-slate-400 text-sm">Daily Average</p>
                    <p className="text-xl font-semibold text-white">
                      ${result.daily_average_usd.toFixed(2)}
                    </p>
                  </div>
                  <div>
                    <p className="text-slate-400 text-sm">Confidence</p>
                    <p className="text-xl font-semibold text-white">
                      {(result.confidence * 100).toFixed(0)}%
                    </p>
                  </div>
                  <div>
                    <p className="text-slate-400 text-sm">Trend</p>
                    <p className={`text-xl font-semibold ${
                      result.trend === 'increasing'
                        ? 'text-red-400'
                        : result.trend === 'decreasing'
                        ? 'text-green-400'
                        : 'text-yellow-400'
                    }`}>
                      {result.trend.charAt(0).toUpperCase() + result.trend.slice(1)}
                    </p>
                  </div>
                </div>
              </div>

              {/* Insights */}
              <div className="bg-slate-800 border border-slate-700 rounded-lg p-6">
                <h4 className="text-lg font-semibold text-white mb-4">📊 Insights</h4>
                <div className="space-y-3">
                  <p className="text-slate-300">
                    <span className="text-slate-400">Method:</span>{' '}
                    <span className="font-semibold">{result.method}</span>
                  </p>
                  <p className="text-slate-300">
                    <span className="text-slate-400">Forecast Period:</span>{' '}
                    <span className="font-semibold">{result.forecast_period_days} days</span>
                  </p>
                  <p className="text-slate-300">
                    🎯 Based on your spending pattern, you are{' '}
                    <span className="font-semibold text-amber-400">
                      expected to spend ${result.predicted_monthly_spend_usd.toFixed(2)}
                    </span>/month
                  </p>
                </div>
              </div>

              {/* Recommendations */}
              <div className="bg-indigo-500/10 border border-indigo-400 rounded-lg p-6">
                <h4 className="text-lg font-semibold text-white mb-3">💡 Recommendations</h4>
                <ul className="space-y-2 text-slate-300">
                  {result.trend === 'increasing' && (
                    <>
                      <li>
                        ⚠️ Your costs are increasing. Consider optimizing model selection.
                      </li>
                      <li>📊 Review high-cost API calls and optimize prompt efficiency.</li>
                    </>
                  )}
                  {result.trend === 'decreasing' && (
                    <>
                      <li>✅ Great! Your costs are decreasing over time.</li>
                      <li>📈 Continue current optimization strategies.</li>
                    </>
                  )}
                  {result.trend === 'stable' && (
                    <>
                      <li>📊 Your spending is stable and predictable.</li>
                      <li>🔍 Monitor for any unexpected cost changes.</li>
                    </>
                  )}
                  <li>💰 Review budget weekly to stay on track.</li>
                </ul>
              </div>
            </div>
          )}

          {!result && !error && (
            <div className="card h-full flex items-center justify-center">
              <div className="text-center">
                <p className="text-4xl mb-2">📈</p>
                <p className="text-slate-400">Enter historical costs to see predictions</p>
              </div>
            </div>
          )}
        </div>
      </div>
    </PageLayout>
  );
}
