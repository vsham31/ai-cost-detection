/**
 * Zustand Store for App State Management
 */

import { create } from 'zustand';

interface SystemState {
  isHealthy: boolean;
  apiUrl: string;
  environment: string;
  loading: boolean;
  error: string | null;
  
  setHealthy: (healthy: boolean) => void;
  setLoading: (loading: boolean) => void;
  setError: (error: string | null) => void;
  resetError: () => void;
}

interface CostState {
  provider: string;
  model: string;
  inputTokens: number;
  outputTokens: number;
  costUSD: number;
  costINR: number;
  
  setProvider: (provider: string) => void;
  setModel: (model: string) => void;
  setInputTokens: (tokens: number) => void;
  setOutputTokens: (tokens: number) => void;
  setCost: (usd: number, inr: number) => void;
  reset: () => void;
}

interface PredictionState {
  historicalCosts: number[];
  predictedSpend: number;
  confidence: number;
  trend: string;
  
  setHistoricalCosts: (costs: number[]) => void;
  setPrediction: (spend: number, confidence: number, trend: string) => void;
  reset: () => void;
}

interface RecommendationState {
  taskDescription: string;
  qualityRequirement: 'low' | 'medium' | 'high';
  budgetLimit?: number;
  recommendation: any | null;
  
  setTaskDescription: (desc: string) => void;
  setQualityRequirement: (req: 'low' | 'medium' | 'high') => void;
  setBudgetLimit: (limit?: number) => void;
  setRecommendation: (rec: any) => void;
  reset: () => void;
}

export const useSystemStore = create<SystemState>((set) => ({
  isHealthy: false,
  apiUrl: process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8001',
  environment: 'development',
  loading: false,
  error: null,
  
  setHealthy: (healthy) => set({ isHealthy: healthy }),
  setLoading: (loading) => set({ loading }),
  setError: (error) => set({ error }),
  resetError: () => set({ error: null }),
}));

export const useCostStore = create<CostState>((set) => ({
  provider: 'openai',
  model: 'gpt-4o',
  inputTokens: 1000,
  outputTokens: 500,
  costUSD: 0,
  costINR: 0,
  
  setProvider: (provider) => set({ provider }),
  setModel: (model) => set({ model }),
  setInputTokens: (tokens) => set({ inputTokens: tokens }),
  setOutputTokens: (tokens) => set({ outputTokens: tokens }),
  setCost: (usd, inr) => set({ costUSD: usd, costINR: inr }),
  reset: () => set({
    provider: 'openai',
    model: 'gpt-4o',
    inputTokens: 1000,
    outputTokens: 500,
    costUSD: 0,
    costINR: 0,
  }),
}));

export const usePredictionStore = create<PredictionState>((set) => ({
  historicalCosts: [100, 105, 103, 110, 115, 112, 118],
  predictedSpend: 0,
  confidence: 0,
  trend: 'stable',
  
  setHistoricalCosts: (costs) => set({ historicalCosts: costs }),
  setPrediction: (spend, confidence, trend) => set({
    predictedSpend: spend,
    confidence,
    trend,
  }),
  reset: () => set({
    historicalCosts: [100, 105, 103, 110, 115, 112, 118],
    predictedSpend: 0,
    confidence: 0,
    trend: 'stable',
  }),
}));

export const useRecommendationStore = create<RecommendationState>((set) => ({
  taskDescription: '',
  qualityRequirement: 'medium',
  budgetLimit: undefined,
  recommendation: null,
  
  setTaskDescription: (desc) => set({ taskDescription: desc }),
  setQualityRequirement: (req) => set({ qualityRequirement: req }),
  setBudgetLimit: (limit) => set({ budgetLimit: limit }),
  setRecommendation: (rec) => set({ recommendation: rec }),
  reset: () => set({
    taskDescription: '',
    qualityRequirement: 'medium',
    budgetLimit: undefined,
    recommendation: null,
  }),
}));
