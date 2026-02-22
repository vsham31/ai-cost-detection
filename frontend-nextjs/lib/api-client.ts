/**
 * TypeScript API Client for AI Cost Detection System
 */

import axios, { AxiosInstance } from 'axios';

export interface CostCalculationRequest {
  provider: 'openai' | 'anthropic' | 'google' | 'cohere';
  model: string;
  input_tokens: number;
  output_tokens: number;
  modality?: 'text' | 'image' | 'audio' | 'video';
  input_count?: number;
}

export interface CostCalculationResponse {
  provider: string;
  model: string;
  input_tokens: number;
  output_tokens: number;
  cost_usd: number;
  cost_inr: number;
  breakdown: {
    input_cost_usd: number;
    output_cost_usd: number;
    vision_cost_usd?: number;
  };
}

export interface ComparisonItem {
  provider: string;
  model: string;
  cost_usd: number;
  cost_inr: number;
  quality_score?: number;
}

export interface PredictionResponse {
  predicted_monthly_spend_usd: number;
  predicted_monthly_spend_inr: number;
  confidence: number;
  method: string;
  trend: 'increasing' | 'decreasing' | 'stable';
  trend_percentage: number;
  daily_average_usd: number;
  forecast_period_days: number;
}

export interface RecommendationResponse {
  primary_recommendation: {
    provider: string;
    model: string;
    cost_usd: number;
    cost_inr: number;
    quality_score: number;
    speed_score: number;
    composite_score: number;
    reasoning: string;
  };
  alternatives: Array<{
    provider: string;
    model: string;
    cost_usd: number;
    quality_score: number;
    trade_off: string;
  }>;
  savings_potential_usd: number;
  task_category: string;
}

export interface HealthResponse {
  status: string;
  environment: string;
  debug: boolean;
}

export interface SystemInfo {
  system: string;
  version: string;
  environment: string;
  providers: string[];
  models: Record<string, string[]>;
}

class APIClient {
  private client: AxiosInstance;
  private baseURL: string;

  constructor(baseURL?: string) {
    this.baseURL = baseURL || process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8001';
    this.client = axios.create({
      baseURL: this.baseURL,
      headers: {
        'Content-Type': 'application/json',
      },
    });
  }

  // Health & System
  async healthCheck(): Promise<HealthResponse> {
    const response = await this.client.get('/health');
    return response.data;
  }

  async getSystemInfo(): Promise<SystemInfo> {
    const response = await this.client.get('/api/v1/info');
    return response.data;
  }

  // Cost Calculation
  async calculateCost(request: CostCalculationRequest): Promise<CostCalculationResponse> {
    const response = await this.client.post('/api/v1/cost/calculate', request);
    return response.data;
  }

  async compareModels(
    inputTokens: number,
    outputTokens: number,
    modality: string = 'text'
  ): Promise<{ cheapest: ComparisonItem; all: ComparisonItem[] }> {
    const response = await this.client.post('/api/v1/cost/compare', {
      provider: 'openai',
      model: 'gpt-4o',
      input_tokens: inputTokens,
      output_tokens: outputTokens,
      modality,
    });
    return response.data;
  }

  async findCheapestModel(
    inputTokens: number,
    outputTokens: number
  ): Promise<{ provider: string; model: string; cost_usd: number; cost_inr: number }> {
    const response = await this.client.get('/api/v1/cost/cheapest', {
      params: {
        input_tokens: inputTokens,
        output_tokens: outputTokens,
      },
    });
    return response.data;
  }

  async estimateMonthlySpend(
    provider: string,
    model: string,
    dailyRequests: number,
    avgInputTokens: number,
    avgOutputTokens: number
  ): Promise<any> {
    const response = await this.client.post('/api/v1/cost/estimate-monthly', null, {
      params: {
        provider,
        model,
        daily_requests: dailyRequests,
        avg_input_tokens: avgInputTokens,
        avg_output_tokens: avgOutputTokens,
      },
    });
    return response.data;
  }

  // Prediction
  async predictMonthlySpend(
    historicalCosts: number[],
    method: string = 'ensemble'
  ): Promise<PredictionResponse> {
    const response = await this.client.post('/api/v1/predict/monthly-spend', {
      historical_costs: historicalCosts,
      method,
    });
    return response.data;
  }

  async analyzeTrend(historicalCosts: number[]): Promise<any> {
    const response = await this.client.post('/api/v1/predict/trend-analysis', {
      historical_costs: historicalCosts,
    });
    return response.data;
  }

  async detectAnomaly(
    historicalCosts: number[],
    currentCost: number,
    sensitivity: number = 2.0
  ): Promise<any> {
    const response = await this.client.post('/api/v1/predict/detect-anomaly', {
      historical_costs: historicalCosts,
      current_cost: currentCost,
      sensitivity,
    });
    return response.data;
  }

  // Optimization
  async recommendModel(
    taskDescription: string,
    qualityRequirement: 'low' | 'medium' | 'high' = 'medium',
    budgetLimit?: number
  ): Promise<RecommendationResponse> {
    const response = await this.client.post('/api/v1/optimize/recommend', {
      task_description: taskDescription,
      quality_requirement: qualityRequirement,
      budget_limit: budgetLimit,
    });
    return response.data;
  }

  async compareForTask(
    taskDescription: string,
    inputTokens: number = 1000,
    outputTokens: number = 500
  ): Promise<any> {
    const response = await this.client.get('/api/v1/optimize/compare-for-task', {
      params: {
        task_description: taskDescription,
        input_tokens: inputTokens,
        output_tokens: outputTokens,
      },
    });
    return response.data;
  }

  // Demo Endpoints
  async demoCompareGPT4(): Promise<any> {
    const response = await this.client.get('/api/v1/demo/compare-gpt-4');
    return response.data;
  }

  async demoCheapestModel(): Promise<any> {
    const response = await this.client.get('/api/v1/demo/cheapest-model');
    return response.data;
  }

  async demoSpendingPrediction(): Promise<any> {
    const response = await this.client.get('/api/v1/demo/spending-prediction');
    return response.data;
  }

  async demoTaskRecommendation(): Promise<any> {
    const response = await this.client.post('/api/v1/demo/task-recommendation');
    return response.data;
  }
}

// Export singleton instance
export const apiClient = new APIClient();
