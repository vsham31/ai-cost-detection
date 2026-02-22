/**
 * Model Comparator Page
 */

'use client';

import { useState } from 'react';
import PageLayout from '@/components/PageLayout';
import FormGroup from '@/components/FormGroup';
import Alert from '@/components/Alert';
import { apiClient, ComparisonItem } from '@/lib/api-client';
import toast from 'react-hot-toast';

export default function Comparator() {
  const [inputTokens, setInputTokens] = useState(1000);
  const [outputTokens, setOutputTokens] = useState(500);
  const [results, setResults] = useState<ComparisonItem[] | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleCompare = async () => {
    setLoading(true);
    setError(null);

    try {
      const response = await apiClient.compareModels(inputTokens, outputTokens);
      setResults(response.all);
      toast.success('✓ Comparison completed');
    } catch (err) {
      const errorMsg = err instanceof Error ? err.message : 'Comparison failed';
      setError(errorMsg);
      toast.error(`✕ ${errorMsg}`);
    } finally {
      setLoading(false);
    }
  };

  const cheapest = results ? results[0] : null;
  const mostExpensive = results ? results[results.length - 1] : null;
  const avgPrice = results
    ? results.reduce((sum, r) => sum + r.cost_usd, 0) / results.length
    : 0;

  return (
    <PageLayout
      title="⚖️ Model Comparator"
      description="Compare costs and quality across all LLM providers"
    >
      <div className="grid grid-cols-1 lg:grid-cols-4 gap-8 mb-8">
        {/* Input Section */}
        <div className="lg:col-span-1">
          <div className="card">
            <h2 className="text-xl font-bold text-white mb-6">Parameters</h2>

            <FormGroup label="Input Tokens">
              <input
                type="number"
                className="input"
                value={inputTokens}
                onChange={(e) => setInputTokens(parseInt(e.target.value) || 0)}
                min="0"
              />
            </FormGroup>

            <FormGroup label="Output Tokens">
              <input
                type="number"
                className="input"
                value={outputTokens}
                onChange={(e) => setOutputTokens(parseInt(e.target.value) || 0)}
                min="0"
              />
            </FormGroup>

            <button
              className="btn btn-primary w-full mt-6"
              onClick={handleCompare}
              disabled={loading}
            >
              {loading ? '🔄 Comparing...' : 'Compare Models'}
            </button>
          </div>
        </div>

        {/* Stats */}
        <div className="lg:col-span-3">
          {results && (
            <div className="grid grid-cols-3 gap-4">
              <div className="stat-card border-green-400/30">
                <h3 className="text-sm font-semibold text-slate-400 uppercase mb-2">
                  💚 Cheapest
                </h3>
                <p className="text-xl font-bold text-green-400">
                  {cheapest?.provider}/{cheapest?.model}
                </p>
                <p className="text-sm text-green-400 mt-1">
                  ${cheapest?.cost_usd.toFixed(4)}
                </p>
              </div>

              <div className="stat-card border-blue-400/30">
                <h3 className="text-sm font-semibold text-slate-400 uppercase mb-2">
                  📊 Average
                </h3>
                <p className="text-xl font-bold text-blue-400">${avgPrice.toFixed(4)}</p>
                <p className="text-sm text-slate-400 mt-1">across all models</p>
              </div>

              <div className="stat-card border-red-400/30">
                <h3 className="text-sm font-semibold text-slate-400 uppercase mb-2">
                  💸 Most Expensive
                </h3>
                <p className="text-xl font-bold text-red-400">
                  {mostExpensive?.provider}/{mostExpensive?.model}
                </p>
                <p className="text-sm text-red-400 mt-1">
                  ${mostExpensive?.cost_usd.toFixed(4)}
                </p>
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Results */}
      {error && <Alert type="error" message={error} onClose={() => setError(null)} />}

      {results && (
        <div className="card">
          <h2 className="text-xl font-bold text-white mb-6">Model Comparison Results</h2>

          <div className="overflow-x-auto">
            <table className="data-table">
              <thead>
                <tr>
                  <th>Provider</th>
                  <th>Model</th>
                  <th>Cost (USD)</th>
                  <th>Cost (INR)</th>
                  <th className="text-right">Savings vs. Most Expensive</th>
                </tr>
              </thead>
              <tbody>
                {results.map((item, idx) => {
                  const savings = mostExpensive
                    ? (
                        ((mostExpensive.cost_usd - item.cost_usd) / mostExpensive.cost_usd) *
                        100
                      ).toFixed(1)
                    : '0';

                  return (
                    <tr
                      key={idx}
                      className={
                        idx === 0 ? 'bg-green-500/5' : idx === results.length - 1 ? 'bg-red-500/5' : ''
                      }
                    >
                      <td>
                        <span className="font-semibold text-indigo-300">
                          {item.provider.charAt(0).toUpperCase() + item.provider.slice(1)}
                        </span>
                      </td>
                      <td>{item.model}</td>
                      <td>
                        <span className="font-mono">
                          ${item.cost_usd.toFixed(6)}
                        </span>
                      </td>
                      <td>
                        <span className="font-mono text-green-400">
                          ₹{item.cost_inr.toFixed(2)}
                        </span>
                      </td>
                      <td className="text-right">
                        {idx === results.length - 1 ? (
                          <span className="text-slate-400">Reference</span>
                        ) : (
                          <span className="text-green-300 font-semibold">{savings}%</span>
                        )}
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>

          {/* Insights */}
          <div className="mt-8 p-6 bg-slate-700/50 rounded-lg border border-slate-600">
            <h3 className="text-lg font-semibold text-white mb-4">💡 Insights</h3>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <div>
                <p className="text-slate-400 text-sm">Total Models Compared</p>
                <p className="text-2xl font-bold text-white">{results.length}</p>
              </div>
              <div>
                <p className="text-slate-400 text-sm">Cost Difference</p>
                <p className="text-2xl font-bold text-green-400">
                  ${(mostExpensive?.cost_usd! - cheapest?.cost_usd!).toFixed(6)}
                </p>
              </div>
              <div>
                <p className="text-slate-400 text-sm">Max Savings Potential</p>
                <p className="text-2xl font-bold text-blue-400">
                  {mostExpensive && cheapest
                    ? (
                        ((mostExpensive.cost_usd - cheapest.cost_usd) / mostExpensive.cost_usd) *
                        100
                      ).toFixed(1)
                    : '0'}
                  %
                </p>
              </div>
            </div>
          </div>
        </div>
      )}

      {!results && !loading && !error && (
        <div className="card h-64 flex items-center justify-center">
          <div className="text-center">
            <p className="text-4xl mb-2">⚖️</p>
            <p className="text-slate-400">Enter token counts and click "Compare Models"</p>
          </div>
        </div>
      )}
    </PageLayout>
  );
}
