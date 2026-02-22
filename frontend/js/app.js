/* Main App Script */

let pieChart, lineChart, forecastChart;

// Initialize app on page load
document.addEventListener("DOMContentLoaded", () => {
    setupNavigation();
    initializeCharts();
    checkAPIStatus();
    loadDemoData();
});

// Navigation setup
function setupNavigation() {
    const navLinks = document.querySelectorAll(".nav-link");
    navLinks.forEach(link => {
        link.addEventListener("click", (e) => {
            e.preventDefault();
            navLinks.forEach(l => l.classList.remove("active"));
            link.classList.add("active");
            const section = document.querySelector(link.getAttribute("href"));
            section.scrollIntoView({ behavior: "smooth" });
        });
    });
}

// Initialize charts
function initializeCharts() {
    const pieCtx = document.getElementById("pieChart")?.getContext("2d");
    if (pieCtx) {
        pieChart = new Chart(pieCtx, {
            type: "doughnut",
            data: {
                labels: ["OpenAI", "Anthropic", "Google"],
                datasets: [{
                    data: [45, 30, 25],
                    backgroundColor: ["#6366f1", "#8b5cf6", "#ec4899"],
                    borderColor: "#1e293b",
                    borderWidth: 2,
                }],
            },
            options: {
                responsive: true,
                maintainAspectRatio: true,
                plugins: {
                    legend: {
                        labels: { color: "#f1f5f9" },
                    },
                },
            },
        });
    }

    const lineCtx = document.getElementById("lineChart")?.getContext("2d");
    if (lineCtx) {
        const labels = Array.from({length: 30}, (_, i) => `Day ${i+1}`);
        const data = Array.from({length: 30}, () => Math.random() * 100 + 50);
        
        lineChart = new Chart(lineCtx, {
            type: "line",
            data: {
                labels,
                datasets: [{
                    label: "Daily Cost (USD)",
                    data,
                    borderColor: "#6366f1",
                    backgroundColor: "rgba(99, 102, 241, 0.1)",
                    tension: 0.4,
                    fill: true,
                    pointBackgroundColor: "#6366f1",
                    pointBorderColor: "#1e293b",
                    pointBorderWidth: 2,
                }],
            },
            options: {
                responsive: true,
                plugins: {
                    legend: {
                        labels: { color: "#f1f5f9" },
                    },
                },
                scales: {
                    y: {
                        ticks: { color: "#94a3b8" },
                        grid: { color: "#334155" },
                    },
                    x: {
                        ticks: { color: "#94a3b8" },
                        grid: { color: "#334155" },
                    },
                },
            },
        });
    }
}

// Calculate Cost
async function calculateCost() {
    const provider = document.getElementById("provider").value;
    const model = document.getElementById("model").value;
    const inputTokens = parseInt(document.getElementById("inputTokens").value) || 0;
    const outputTokens = parseInt(document.getElementById("outputTokens").value) || 0;

    try {
        const result = await apiClient.calculateCost(provider, model, inputTokens, outputTokens);
        
        document.getElementById("inputCost").textContent = `$${result.breakdown.input_cost_usd.toFixed(6)}`;
        document.getElementById("outputCost").textContent = `$${result.breakdown.output_cost_usd.toFixed(6)}`;
        document.getElementById("totalUSD").textContent = `$${result.cost_usd.toFixed(4)}`;
        document.getElementById("totalINR").textContent = `₹${result.cost_inr.toFixed(2)}`;
        
        document.getElementById("calcResult").style.display = "block";
    } catch (error) {
        alert("Error: " + error.message);
    }
}

// Compare Models
async function compareModels() {
    const inputTokens = parseInt(document.getElementById("compareInputTokens").value) || 0;
    const outputTokens = parseInt(document.getElementById("compareOutputTokens").value) || 0;

    try {
        const result = await apiClient.compareModels(inputTokens, outputTokens);
        const tbody = document.getElementById("comparisonBody");
        tbody.innerHTML = "";

        result.all.slice(0, 10).forEach(item => {
            const row = tbody.insertRow();
            row.innerHTML = `
                <td><strong>${item.provider}</strong></td>
                <td>${item.model}</td>
                <td>$${item.cost_usd.toFixed(6)}</td>
                <td>₹${item.cost_inr.toFixed(2)}</td>
                <td>⭐ 8.5/10</td>
            `;
        });

        document.getElementById("comparisonTable").style.display = "block";
    } catch (error) {
        alert("Error: " + error.message);
    }
}

// Predict Spending
async function predictSpending() {
    const input = document.getElementById("historicalCosts").value;
    const historicalCosts = input.split(",").map(v => parseFloat(v.trim())).filter(v => !isNaN(v));

    if (historicalCosts.length < 2) {
        alert("Please enter at least 2 cost values");
        return;
    }

    try {
        const result = await apiClient.predictMonthlySpend(historicalCosts);

        document.getElementById("predictedSpend").textContent = `$${result.predicted_monthly_spend_usd.toFixed(2)}`;
        document.getElementById("predictedSpendINR").textContent = result.predicted_monthly_spend_inr.toFixed(2);
        document.getElementById("confidence").textContent = `${(result.confidence * 100).toFixed(0)}`;
        document.getElementById("trend").textContent = result.trend.charAt(0).toUpperCase() + result.trend.slice(1);
        document.getElementById("dailyAverage").textContent = `$${result.daily_average_usd.toFixed(2)}`;

        document.getElementById("predictionResult").style.display = "block";

        // Update forecast chart
        if (!forecastChart) {
            const forecastCtx = document.getElementById("forecastChart").getContext("2d");
            forecastChart = new Chart(forecastCtx, {
                type: "bar",
                data: {
                    labels: Array.from({length: 30}, (_, i) => `Day ${i+1}`),
                    datasets: [{
                        label: "Forecasted Daily Cost (USD)",
                        data: Array.from({length: 30}, () => result.daily_average_usd),
                        backgroundColor: "#6366f1",
                        borderRadius: 4,
                    }],
                },
                options: {
                    responsive: true,
                    plugins: {
                        legend: { labels: { color: "#f1f5f9" } },
                    },
                    scales: {
                        y: {
                            ticks: { color: "#94a3b8" },
                            grid: { color: "#334155" },
                        },
                        x: {
                            ticks: { color: "#94a3b8" },
                            grid: { color: "#334155" },
                        },
                    },
                },
            });
        }
    } catch (error) {
        alert("Error: " + error.message);
    }
}

// Get Recommendation
async function getRecommendation() {
    const taskDesc = document.getElementById("taskDesc").value;
    const qualityReq = document.getElementById("qualityReq").value;

    if (!taskDesc.trim()) {
        alert("Please enter a task description");
        return;
    }

    try {
        const result = await apiClient.recommendModel(taskDesc, qualityReq);

        const primary = result.primary_recommendation;
        document.getElementById("recModel").textContent = `${primary.provider.toUpperCase()} - ${primary.model}`;
        document.getElementById("recReasoning").textContent = primary.reasoning;
        document.getElementById("recCost").textContent = primary.cost_usd.toFixed(4);
        document.getElementById("recCostINR").textContent = primary.cost_inr.toFixed(2);
        document.getElementById("recQuality").textContent = primary.quality_score.toFixed(1);
        document.getElementById("recSpeed").textContent = primary.speed_score.toFixed(1);

        let altHTML = "";
        result.alternatives.forEach(alt => {
            altHTML += `
                <div class="recommendation-card">
                    <h4>${alt.provider.toUpperCase()} - ${alt.model}</h4>
                    <p class="stat-subtext">${alt.trade_off}</p>
                    <div class="breakdown">
                        <p><strong>Cost:</strong> $${alt.cost_usd.toFixed(4)}</p>
                        <p><strong>Quality:</strong> ${alt.quality_score}/10</p>
                    </div>
                </div>
            `;
        });
        document.getElementById("alternatives").innerHTML = altHTML;

        document.getElementById("optimizerResult").style.display = "block";
    } catch (error) {
        alert("Error: " + error.message);
    }
}

// Check API Status
async function checkAPIStatus() {
    try {
        const response = await fetch("http://localhost:8001/health");
        const data = await response.json();
        
        document.getElementById("apiStatus").innerHTML = `✅ <strong>API Status: OK</strong>`;
        document.getElementById("apiInfo").innerHTML = `Environment: ${data.environment} | Debug: ${data.debug}`;
    } catch (error) {
        document.getElementById("apiStatus").innerHTML = `❌ <strong>API Status: DOWN</strong>`;
        document.getElementById("apiInfo").innerHTML = `Make sure the backend server is running on http://localhost:8001`;
    }
}

// Load Demo Data
async function loadDemoData() {
    try {
        // Load demo comparison
        const demoCompare = await apiClient.demoCompareGPT4();
        console.log("Demo GPT-4 Comparison:", demoCompare);
        
        // Load demo prediction
        const demoPredict = await apiClient.demoSpendingPrediction();
        console.log("Demo Prediction:", demoPredict);
    } catch (error) {
        console.log("Demo data unavailable - API not running yet");
    }
}
