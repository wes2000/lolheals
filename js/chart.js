// js/chart.js — Chart.js horizontal bar chart for ally healing
// Note: Champion icons on Y-axis labels deferred to v2 (requires custom Chart.js plugin).
// v1 uses text-only labels.

let chartInstance = null;

function createHealingChart(canvasId, champions) {
  const ctx = document.getElementById(canvasId);
  if (!ctx) return;

  const top20 = [...champions]
    .sort((a, b) => b.avgAllyHealing - a.avgAllyHealing)
    .slice(0, 20);

  const labels = top20.map(c => c.name);
  const data = top20.map(c => c.avgAllyHealing);

  if (chartInstance) {
    chartInstance.destroy();
  }

  chartInstance = new Chart(ctx, {
    type: 'bar',
    data: {
      labels: labels,
      datasets: [{
        label: 'Avg Ally Healing',
        data: data,
        backgroundColor: 'rgba(10, 200, 185, 0.7)',
        borderColor: '#0AC8B9',
        borderWidth: 1,
        hoverBackgroundColor: 'rgba(200, 155, 60, 0.8)',
        hoverBorderColor: '#C89B3C',
        borderSkipped: false,
      }]
    },
    options: {
      indexAxis: 'y',
      responsive: true,
      maintainAspectRatio: false,
      animation: {
        duration: 200,
        easing: 'easeOutQuart'
      },
      layout: {
        padding: { left: 10, right: 20 }
      },
      scales: {
        x: {
          beginAtZero: true,
          grid: {
            color: 'rgba(200, 155, 60, 0.1)',
          },
          ticks: {
            color: '#A09B8C',
            font: { family: "'Consolas', 'Monaco', monospace" },
            callback: function(value) {
              return value.toLocaleString();
            }
          },
          title: {
            display: true,
            text: 'Average Ally Healing Per Game',
            color: '#A09B8C',
            font: { size: 12 }
          }
        },
        y: {
          grid: { display: false },
          ticks: {
            color: '#F0E6D2',
            font: {
              family: "'Inter', 'Segoe UI', sans-serif",
              size: 12
            }
          }
        }
      },
      plugins: {
        legend: { display: false },
        tooltip: {
          backgroundColor: 'rgba(10, 20, 40, 0.95)',
          titleColor: '#F0E6D2',
          bodyColor: '#A09B8C',
          borderColor: 'rgba(200, 155, 60, 0.5)',
          borderWidth: 1,
          padding: 10,
          callbacks: {
            label: function(context) {
              return `Ally Healing: ${context.raw.toLocaleString()}`;
            }
          }
        }
      }
    }
  });
}

function updateHealingChart(champions) {
  if (!chartInstance) return;

  const top20 = [...champions]
    .sort((a, b) => b.avgAllyHealing - a.avgAllyHealing)
    .slice(0, 20);

  chartInstance.data.labels = top20.map(c => c.name);
  chartInstance.data.datasets[0].data = top20.map(c => c.avgAllyHealing);
  chartInstance.update('active');
}

function destroyHealingChart() {
  if (chartInstance) {
    chartInstance.destroy();
    chartInstance = null;
  }
}
