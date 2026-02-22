"""
API Client for Frontend
"""

const API_BASE = "http://localhost:8001/api/v1";
const DEMO_API = "http://localhost:8001/api/v1/demo";

class APIClient {
    constructor() {
        this.baseURL = API_BASE;
    }

    async request(method, endpoint, data = null) {
        const url = `${this.baseURL}${endpoint}`;
        const options = {
            method,
            headers: {
                "Content-Type": "application/json",
            },
        };

        if (data) {
            options.body = JSON.stringify(data);
        }

        try {
            const response = await fetch(url, options);
            if (!response.ok) {
                const error = await response.json();
                throw new Error(error.detail || `HTTP ${response.status}`);
            }
            return await response.json();
        } catch (error) {
            console.error("API Error:", error);
            throw error;
        }
    }

    // Cost endpoints
    async calculateCost(provider, model, inputTokens, outputTokens) {
        return this.request("POST", "/cost/calculate", {
            provider,
            model,
            input_tokens: inputTokens,
            output_tokens: outputTokens,
            modality: "text",
        });
    }

    async compareModels(inputTokens, outputTokens) {
        return this.request("POST", "/cost/compare", {
            provider: "openai", // Dummy, compare endpoint ignores this
            model: "gpt-4o",
            input_tokens: inputTokens,
            output_tokens: outputTokens,
        });
    }

    async findCheapestModel(inputTokens, outputTokens) {
        return this.request("GET", `/cost/cheapest?input_tokens=${inputTokens}&output_tokens=${outputTokens}`);
    }

    // Prediction endpoints
    async predictMonthlySpend(historicalCosts) {
        return this.request("POST", "/predict/monthly-spend", {
            historical_costs: historicalCosts,
            method: "ensemble",
        });
    }

    async analyzeTrend(historicalCosts) {
        return this.request("POST", "/predict/trend-analysis", {
            historical_costs: historicalCosts,
        });
    }

    async detectAnomaly(historicalCosts, currentCost) {
        return this.request("POST", "/predict/detect-anomaly", {
            historical_costs: historicalCosts,
            current_cost: currentCost,
        });
    }

    // Optimization endpoints
    async recommendModel(taskDescription, qualityRequirement, budgetLimit = null) {
        return this.request("POST", "/optimize/recommend", {
            task_description: taskDescription,
            quality_requirement: qualityRequirement,
            budget_limit: budgetLimit,
        });
    }

    async compareForTask(taskDescription, inputTokens, outputTokens) {
        return this.request(
            "GET",
            `/optimize/compare-for-task?task_description=${encodeURIComponent(taskDescription)}&input_tokens=${inputTokens}&output_tokens=${outputTokens}`
        );
    }

    // Demo endpoints
    async demoCompareGPT4() {
        return fetch(`${DEMO_API}/compare-gpt-4`).then(r => r.json());
    }

    async demoCheapestModel() {
        return fetch(`${DEMO_API}/cheapest-model`).then(r => r.json());
    }

    async demoSpendingPrediction() {
        return fetch(`${DEMO_API}/spending-prediction`).then(r => r.json());
    }

    async demoTaskRecommendation() {
        return fetch(`${DEMO_API}/task-recommendation`, { method: "POST" }).then(r => r.json());
    }
}

const apiClient = new APIClient();
