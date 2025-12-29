/**
 * GitLab Wrapped - Dashboard
 */

class Dashboard {
    constructor() {
        this.metrics = null;
        this.charts = {};

        this.init();
    }

    init() {
        // Load data
        const metricsData = sessionStorage.getItem('gitlab_metrics');
        const year = sessionStorage.getItem('gitlab_year') || '2025';

        if (metricsData) {
            this.metrics = JSON.parse(metricsData);
        } else {
            this.loadDemoData();
        }

        // Set year badge
        document.getElementById('yearBadge').textContent = year;

        // Navigation
        this.setupNavigation();

        // Render data
        this.renderOverview();
        this.renderCommits();
        this.renderMergeRequests();
        this.renderActivity();
        this.renderProjects();

        // Refresh button
        document.getElementById('refreshBtn').addEventListener('click', () => {
            window.location.href = '../index.html';
        });
    }

    loadDemoData() {
        this.metrics = {
            year: 2025,
            base: {
                commits: { total: 847, additions: 52341, deletions: 18293 },
                merge_requests: { total: 189, merged: 156, open: 12, closed: 21 },
                issues: { total: 234, open: 45, closed: 189 }
            },
            activity: {
                by_day: {
                    'Lunes': 120,
                    'Martes': 145,
                    'Miércoles': 168,
                    'Jueves': 156,
                    'Viernes': 134,
                    'Sábado': 48,
                    'Domingo': 76
                },
                by_hour: {
                    0: 12, 1: 8, 2: 5, 3: 3, 4: 2, 5: 4,
                    6: 15, 7: 28, 8: 45, 9: 78, 10: 95, 11: 89,
                    12: 45, 13: 67, 14: 82, 15: 88, 16: 92, 17: 76,
                    18: 45, 19: 32, 20: 28, 21: 22, 22: 18, 23: 15
                },
                most_active_day: 'Miércoles',
                most_active_date: '2025-03-15',
                most_active_date_commits: 47,
                streak_days: 23,
                night_commits: 127,
                weekend_commits: 124
            },
            projects: {
                project_count: 15,
                top_projects: [
                    { name: 'company/awesome-api', commits: 234, merge_requests: 45 },
                    { name: 'company/frontend-app', commits: 187, merge_requests: 38 },
                    { name: 'company/data-pipeline', commits: 156, merge_requests: 28 },
                    { name: 'company/mobile-sdk', commits: 98, merge_requests: 22 },
                    { name: 'company/infrastructure', commits: 76, merge_requests: 15 }
                ]
            }
        };
    }

    setupNavigation() {
        const navItems = document.querySelectorAll('.nav-item');
        const sections = document.querySelectorAll('.section');

        navItems.forEach(item => {
            item.addEventListener('click', (e) => {
                e.preventDefault();
                const sectionId = item.dataset.section;

                // Update nav
                navItems.forEach(n => n.classList.remove('active'));
                item.classList.add('active');

                // Show section
                sections.forEach(s => s.classList.add('hidden'));
                document.getElementById(sectionId).classList.remove('hidden');
            });
        });
    }

    renderOverview() {
        const m = this.metrics;

        // Stats
        document.getElementById('totalCommits').textContent = this.formatNumber(m.base.commits.total);
        document.getElementById('totalMRs').textContent = this.formatNumber(m.base.merge_requests.total);
        document.getElementById('totalIssues').textContent = this.formatNumber(m.base.issues.total);
        document.getElementById('totalProjects').textContent = m.projects.project_count;

        // Weekly chart
        this.charts.weekly = new Chart(
            document.getElementById('weeklyChart'),
            {
                type: 'bar',
                data: {
                    labels: Object.keys(m.activity.by_day),
                    datasets: [{
                        label: 'Commits',
                        data: Object.values(m.activity.by_day),
                        backgroundColor: '#FC6D26',
                        borderRadius: 6
                    }]
                },
                options: this.getChartOptions()
            }
        );

        // Hourly chart
        const hours = Array.from({ length: 24 }, (_, i) => `${i}:00`);
        const hourData = hours.map((_, i) => m.activity.by_hour[i] || 0);

        this.charts.hourly = new Chart(
            document.getElementById('hourlyChart'),
            {
                type: 'line',
                data: {
                    labels: hours,
                    datasets: [{
                        label: 'Commits',
                        data: hourData,
                        borderColor: '#6B4FBB',
                        backgroundColor: 'rgba(107, 79, 187, 0.1)',
                        fill: true,
                        tension: 0.4
                    }]
                },
                options: this.getChartOptions()
            }
        );
    }

    renderCommits() {
        const c = this.metrics.base.commits;

        document.getElementById('linesAdded').textContent = this.formatNumber(c.additions);
        document.getElementById('linesDeleted').textContent = this.formatNumber(c.deletions);
        document.getElementById('netLines').textContent = this.formatNumber(c.additions - c.deletions);

        // Day chart
        const m = this.metrics;
        this.charts.day = new Chart(
            document.getElementById('dayChart'),
            {
                type: 'bar',
                data: {
                    labels: Object.keys(m.activity.by_day),
                    datasets: [{
                        label: 'Commits',
                        data: Object.values(m.activity.by_day),
                        backgroundColor: [
                            '#FC6D26', '#FCA326', '#6B4FBB', '#9B8AE0',
                            '#43e97b', '#4facfe', '#f093fb'
                        ],
                        borderRadius: 8
                    }]
                },
                options: {
                    ...this.getChartOptions(),
                    indexAxis: 'y'
                }
            }
        );
    }

    renderMergeRequests() {
        const mr = this.metrics.base.merge_requests;

        document.getElementById('mrsMerged').textContent = mr.merged || 0;
        document.getElementById('mrsOpen').textContent = mr.open || 0;
        document.getElementById('mrsClosed').textContent = mr.closed || 0;

        this.charts.mr = new Chart(
            document.getElementById('mrChart'),
            {
                type: 'doughnut',
                data: {
                    labels: ['Merged', 'Open', 'Closed'],
                    datasets: [{
                        data: [mr.merged || 0, mr.open || 0, mr.closed || 0],
                        backgroundColor: ['#238636', '#d29922', '#f85149'],
                        borderWidth: 0
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: {
                            position: 'bottom',
                            labels: { color: '#8B949E' }
                        }
                    }
                }
            }
        );
    }

    renderActivity() {
        const a = this.metrics.activity;

        document.getElementById('mostActiveDay').textContent = a.most_active_day || '-';
        document.getElementById('longestStreak').textContent = `${a.streak_days || 0} días`;
        document.getElementById('nightCommits').textContent = a.night_commits || 0;

        // Heatmap-style bar chart for hours
        const hours = Array.from({ length: 24 }, (_, i) => i);
        const hourData = hours.map(h => a.by_hour[h] || 0);

        this.charts.heatmap = new Chart(
            document.getElementById('heatmapChart'),
            {
                type: 'bar',
                data: {
                    labels: hours.map(h => `${h}:00`),
                    datasets: [{
                        label: 'Commits',
                        data: hourData,
                        backgroundColor: hourData.map(v => {
                            const max = Math.max(...hourData);
                            const intensity = v / max;
                            return `rgba(252, 109, 38, ${0.3 + intensity * 0.7})`;
                        }),
                        borderRadius: 4
                    }]
                },
                options: this.getChartOptions()
            }
        );
    }

    renderProjects() {
        const projects = this.metrics.projects.top_projects || [];

        // Chart
        if (projects.length > 0) {
            this.charts.projects = new Chart(
                document.getElementById('projectsChart'),
                {
                    type: 'bar',
                    data: {
                        labels: projects.map(p => p.name.split('/').pop()),
                        datasets: [{
                            label: 'Commits',
                            data: projects.map(p => p.commits),
                            backgroundColor: '#FC6D26',
                            borderRadius: 6
                        }]
                    },
                    options: {
                        ...this.getChartOptions(),
                        indexAxis: 'y'
                    }
                }
            );
        }

        // List
        const list = document.getElementById('projectsList');
        list.innerHTML = projects.map((p, i) => {
            const rankClass = i === 0 ? 'gold' : i === 1 ? 'silver' : i === 2 ? 'bronze' : '';
            const name = p.name.split('/').pop();
            const path = p.name;

            return `
                <div class="project-item">
                    <div class="project-rank ${rankClass}">${i + 1}</div>
                    <div class="project-info">
                        <div class="project-name">${name}</div>
                        <div class="project-path">${path}</div>
                    </div>
                    <div class="project-stats">
                        <div class="project-commits">${p.commits}</div>
                        <div class="project-commits-label">commits</div>
                    </div>
                </div>
            `;
        }).join('');
    }

    getChartOptions() {
        return {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false }
            },
            scales: {
                x: {
                    grid: { color: 'rgba(255, 255, 255, 0.05)' },
                    ticks: { color: '#8B949E' }
                },
                y: {
                    grid: { color: 'rgba(255, 255, 255, 0.05)' },
                    ticks: { color: '#8B949E' }
                }
            }
        };
    }

    formatNumber(num) {
        if (typeof num !== 'number') return num;
        return num.toLocaleString();
    }
}

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    new Dashboard();
});
