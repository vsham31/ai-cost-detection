/**
 * Cost Calculator Page
 */

'use client';

import { useState } from 'react';
import PageLayout from '@/components/PageLayout';
import FormGroup from '@/components/FormGroup';
import Alert from '@/components/Alert';
import { apiClient, CostCalculationResponse } from '@/lib/api-client';
import { useCostStore } from '@/lib/store';
import toast from 'react-hot-toast';

const models: Record<string, string[]> = {
  openai: ['gpt-4o', 'gpt-4-turbo', 'gpt-3.5-turbo'],
  anthropic: ['claude-3-opus', 'claude-3-sonnet', 'claude-3-haiku'],
  google: ['gemini-1.5-pro', 'gemini-1.5-flash', 'gemini-pro'],
  cohere: ['command'],
};

export default function Calculator() {
  const costStore = useCostStore();
  const [result, setResult] = useState<CostCalculationResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleCalculate = async () => {
    setLoading(true);
    setError(null);

    try {
      const response = await apiClient.calculateCost({
        provider: costStore.provider as 'openai' | 'anthropic' | 'google' | 'cohere',
        model: costStore.model,
        input_tokens: costStore.inputTokens,
        output_tokens: costStore.outputTokens,
      });

      setResult(response);
      costStore.setCost(response.cost_usd, response.cost_inr);
      toast.success('✓ Cost calculated successfully');
    } catch (err) {
      const errorMsg = err instanceof Error ? err.message : 'Calculation failed';
      setError(errorMsg);
      toast.error(`✕ ${errorMsg}`);
    } finally {
      setLoading(false);
    }
  };

  return (
    <PageLayout title="🧮 Cost Calculator" description="Calculate API costs for your LLM usage">
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        {/* Input Form */}
        <div className="card">
          <h2 className="text-xl font-bold text-white mb-6">Input Parameters</h2>

          <FormGroup label="Provider">
            <select
              className="input"
              value={costStore.provider}
              onChange={(e) => costStore.setProvider(e.target.value)}
            >
              {Object.keys(models).map((provider) => (
                <option key={provider} value={provider}>
                  {provider.charAt(0).toUpperCase() + provider.slice(1)}
                </option>
              ))}
            </select>
          </FormGroup>

          <FormGroup label="Model">
            <select
              className="input"
              value={costStore.model}
              onChange={(e) => costStore.setModel(e.target.value)}
            >
              {models[costStore.provider].map((model) => (
                <option key={model} value={model}>
                  {model}
                </option>
              ))}
            </select>
          </FormGroup>

          <FormGroup label="Input Tokens">
            <input
              type="number"
              className="input"
              value={costStore.inputTokens}
              onChange={(e) => costStore.setInputTokens(parseInt(e.target.value) || 0)}
              min="0"
            />
            <p className="text-slate-400 text-sm mt-1">
              ~{Math.round(costStore.inputTokens / 4)} characters
            </p>
          </FormGroup>

          <FormGroup label="Output Tokens">
            <input
              type="number"
              className="input"
              value={costStore.outputTokens}
              onChange={(e) => costStore.setOutputTokens(parseInt(e.target.value) || 0)}
              min="0"
            />
            <p className="text-slate-400 text-sm mt-1">
              ~{Math.round(costStore.outputTokens / 4)} characters
            </p>
          </FormGroup>

          <button
            className="btn btn-primary w-full mt-6"
            onClick={handleCalculate}
            disabled={loading}
          >
            {loading ? '🔄 Calculating...' : 'Calculate Cost'}
          </button>
        </div>

        {/* Results */}
        <div>
          {error && <Alert type="error" message={error} onClose={() => setError(null)} />}

          {result && (
            <div className="result-box">
              <h3 className="text-lg font-bold text-white mb-6">Cost Breakdown</h3>

              <div className="space-y-4">
                <div className="flex justify-between items-center pb-3 border-b border-slate-600">
                  <span className="text-slate-300">Model</span>
                  <span className="font-semibold text-white">
                    {result.provider}/{result.model}
                  </span>
                </div>

                <div className="flex justify-between items-center pb-3 border-b border-slate-600">
                  <span className="text-slate-300">Input Tokens</span>
                  <span className="text-slate-100">{result.input_tokens.toLocaleString()}</span>
                </div>

                <div className="flex justify-between items-center pb-3 border-b border-slate-600">
                  <span className="text-slate-300">Input Cost</span>
                  <span className="text-slate-100">
                    ${result.breakdown.input_cost_usd.toFixed(6)}
                  </span>
                </div>

                <div className="flex justify-between items-center pb-3 border-b border-slate-600">
                  <span className="text-slate-300">Output Tokens</span>
                  <span className="text-slate-100">{result.output_tokens.toLocaleString()}</span>
                </div>

                <div className="flex justify-between items-center pb-3 border-b border-slate-600">
                  <span className="text-slate-300">Output Cost</span>
                  <span className="text-slate-100">
                    ${result.breakdown.output_cost_usd.toFixed(6)}
                  </span>
                </div>

                <div className="mt-6 pt-6 border-t-2 border-indigo-400">
                  <div className="flex justify-between items-center mb-3">
                    <span className="text-lg font-semibold text-white">Total USD</span>
                    <span className="text-2xl font-bold text-indigo-400">
                      ${result.cost_usd.toFixed(4)}
                    </span>
                  </div>

                  <div className="flex justify-between items-center">
                    <span className="text-lg font-semibold text-white">Total INR</span>
                    <span className="text-2xl font-bold text-green-400">
                      ₹{result.cost_inr.toFixed(2)}
                    </span>
                  </div>
                </div>
              </div>
            </div>
          )}

          {!result && !error && (
            <div className="card h-full flex items-center justify-center">
              <div className="text-center">
                <p className="text-2xl mb-2">🧮</p>
                <p className="text-slate-400">Enter values and click "Calculate Cost"</p>
              </div>
            </div>
          )}
        </div>
      </div>
    </PageLayout>
  );
}
