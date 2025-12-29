/**
 * GitLab Wrapped - Main Application
 */

class GitLabWrappedApp {
    constructor() {
        this.form = document.getElementById('configForm');
        this.progressSection = document.getElementById('progressSection');
        this.progressFill = document.getElementById('progressFill');
        this.progressText = document.getElementById('progressText');
        this.generateBtn = document.getElementById('generateBtn');
        
        this.init();
    }

    init() {
        // Form submission
        this.form.addEventListener('submit', (e) => this.handleSubmit(e));
        
        // Token visibility toggle
        document.getElementById('toggleToken').addEventListener('click', () => {
            const input = document.getElementById('accessToken');
            input.type = input.type === 'password' ? 'text' : 'password';
        });
        
        // Token help modal
        document.getElementById('tokenHelp').addEventListener('click', (e) => {
            e.preventDefault();
            document.getElementById('tokenModal').classList.remove('hidden');
        });
        
        document.getElementById('closeModal').addEventListener('click', () => {
            document.getElementById('tokenModal').classList.add('hidden');
        });
        
        document.querySelector('.modal-backdrop')?.addEventListener('click', () => {
            document.getElementById('tokenModal').classList.add('hidden');
        });
    }

    async handleSubmit(e) {
        e.preventDefault();
        
        const gitlabUrl = document.getElementById('gitlabUrl').value.trim();
        const accessToken = document.getElementById('accessToken').value.trim();
        const year = document.getElementById('year').value;
        
        if (!gitlabUrl || !accessToken) {
            this.showError('Por favor completa todos los campos');
            return;
        }
        
        // Save config to sessionStorage (not localStorage for security)
        sessionStorage.setItem('gitlab_config', JSON.stringify({
            url: gitlabUrl,
            token: accessToken,
            year: parseInt(year)
        }));
        
        // Show progress
        this.showProgress();
        
        try {
            // Validate token by fetching user
            await this.validateToken(gitlabUrl, accessToken);
            
            this.updateProgress(30, 'Token válido! Extrayendo datos...');
            
            // Start extraction
            await this.extractData(gitlabUrl, accessToken, year);
            
            this.updateProgress(100, '¡Listo! Redirigiendo...');
            
            // Redirect to wrapped
            setTimeout(() => {
                window.location.href = 'wrapped/index.html';
            }, 500);
            
        } catch (error) {
            console.error('Error:', error);
            this.hideProgress();
            this.showError(error.message || 'Error al conectar con GitLab');
        }
    }

    async validateToken(gitlabUrl, token) {
        this.updateProgress(10, 'Verificando token...');
        
        const response = await fetch(`${gitlabUrl}/api/v4/user`, {
            headers: {
                'PRIVATE-TOKEN': token
            }
        });
        
        if (!response.ok) {
            if (response.status === 401) {
                throw new Error('Token inválido o expirado');
            }
            throw new Error('No se pudo conectar con GitLab');
        }
        
        const user = await response.json();
        sessionStorage.setItem('gitlab_user', JSON.stringify(user));
        
        return user;
    }

    async extractData(gitlabUrl, token, year) {
        const apiUrl = `${gitlabUrl}/api/v4`;
        const since = `${year}-01-01T00:00:00Z`;
        const until = `${year}-12-31T23:59:59Z`;
        
        const headers = { 'PRIVATE-TOKEN': token };
        
        // Fetch projects
        this.updateProgress(35, 'Obteniendo proyectos...');
        const projects = await this.fetchPaginated(`${apiUrl}/projects?membership=true&archived=false&simple=true`, headers);
        
        // Fetch commits, MRs, issues from each project
        this.updateProgress(45, 'Obteniendo commits...');
        const allCommits = [];
        const allMRs = [];
        const allIssues = [];
        
        const user = JSON.parse(sessionStorage.getItem('gitlab_user'));
        const userEmail = user.email || '';
        const userId = user.id;
        
        for (let i = 0; i < projects.length; i++) {
            const project = projects[i];
            const progress = 45 + (i / projects.length) * 40;
            this.updateProgress(progress, `Procesando ${project.name}...`);
            
            try {
                // Commits
                const commits = await this.fetchPaginated(
                    `${apiUrl}/projects/${project.id}/repository/commits?since=${since}&until=${until}&with_stats=true`,
                    headers
                );
                commits.forEach(c => {
                    c._project_id = project.id;
                    c._project_name = project.path_with_namespace;
                });
                // Filter by author email if available
                const myCommits = commits.filter(c => 
                    !userEmail || c.author_email?.toLowerCase() === userEmail.toLowerCase()
                );
                allCommits.push(...myCommits);
                
                // Merge Requests
                const mrs = await this.fetchPaginated(
                    `${apiUrl}/projects/${project.id}/merge_requests?created_after=${since}&created_before=${until}&author_id=${userId}&state=all`,
                    headers
                );
                mrs.forEach(m => {
                    m._project_id = project.id;
                    m._project_name = project.path_with_namespace;
                });
                allMRs.push(...mrs);
                
                // Issues
                const issues = await this.fetchPaginated(
                    `${apiUrl}/projects/${project.id}/issues?created_after=${since}&created_before=${until}&author_id=${userId}&state=all`,
                    headers
                );
                issues.forEach(i => {
                    i._project_id = project.id;
                    i._project_name = project.path_with_namespace;
                });
                allIssues.push(...issues);
                
            } catch (err) {
                // Skip projects with access issues
                console.warn(`Skipping project ${project.name}:`, err.message);
            }
        }
        
        this.updateProgress(90, 'Calculando métricas...');
        
        // Calculate metrics
        const metrics = this.calculateMetrics(allCommits, allMRs, allIssues, projects, year);
        
        // Generate story
        const story = this.generateStory(metrics, year);
        
        // Store everything
        sessionStorage.setItem('gitlab_metrics', JSON.stringify(metrics));
        sessionStorage.setItem('gitlab_story', JSON.stringify(story));
        sessionStorage.setItem('gitlab_year', year);
        
        return metrics;
    }

    async fetchPaginated(url, headers, maxPages = 5) {
        const items = [];
        let page = 1;
        
        while (page <= maxPages) {
            const separator = url.includes('?') ? '&' : '?';
            const response = await fetch(`${url}${separator}page=${page}&per_page=100`, { headers });
            
            if (!response.ok) throw new Error(`HTTP ${response.status}`);
            
            const data = await response.json();
            if (!data.length) break;
            
            items.push(...data);
            if (data.length < 100) break;
            
            page++;
        }
        
        return items;
    }

    calculateMetrics(commits, mrs, issues, projects, year) {
        // Base stats
        const totalCommits = commits.length;
        const totalAdditions = commits.reduce((sum, c) => sum + (c.stats?.additions || 0), 0);
        const totalDeletions = commits.reduce((sum, c) => sum + (c.stats?.deletions || 0), 0);
        
        const mergedMRs = mrs.filter(m => m.state === 'merged').length;
        const closedIssues = issues.filter(i => i.state === 'closed').length;
        
        // Activity patterns
        const dayCount = {};
        const hourCount = {};
        const dailyCommits = {};
        
        commits.forEach(c => {
            const date = new Date(c.created_at);
            const day = date.toLocaleDateString('en-US', { weekday: 'long' });
            const hour = date.getHours();
            const dateStr = date.toISOString().split('T')[0];
            
            dayCount[day] = (dayCount[day] || 0) + 1;
            hourCount[hour] = (hourCount[hour] || 0) + 1;
            dailyCommits[dateStr] = (dailyCommits[dateStr] || 0) + 1;
        });
        
        // Most active project
        const projectCommits = {};
        commits.forEach(c => {
            projectCommits[c._project_name] = (projectCommits[c._project_name] || 0) + 1;
        });
        
        const topProject = Object.entries(projectCommits)
            .sort((a, b) => b[1] - a[1])[0] || ['N/A', 0];
        
        // Most active day
        const mostActiveDay = Object.entries(dayCount)
            .sort((a, b) => b[1] - a[1])[0] || ['N/A', 0];
        
        // Most active date
        const mostActiveDate = Object.entries(dailyCommits)
            .sort((a, b) => b[1] - a[1])[0] || ['N/A', 0];
        
        // Night commits (22:00-06:00)
        const nightCommits = commits.filter(c => {
            const hour = new Date(c.created_at).getHours();
            return hour >= 22 || hour < 6;
        }).length;
        
        // Weekend commits
        const weekendCommits = commits.filter(c => {
            const day = new Date(c.created_at).getDay();
            return day === 0 || day === 6;
        }).length;
        
        // Calculate streak
        const sortedDates = Object.keys(dailyCommits).sort();
        let maxStreak = 0;
        let currentStreak = 1;
        
        for (let i = 1; i < sortedDates.length; i++) {
            const prev = new Date(sortedDates[i - 1]);
            const curr = new Date(sortedDates[i]);
            const diff = (curr - prev) / (1000 * 60 * 60 * 24);
            
            if (diff === 1) {
                currentStreak++;
                maxStreak = Math.max(maxStreak, currentStreak);
            } else {
                currentStreak = 1;
            }
        }
        
        return {
            year: parseInt(year),
            base: {
                commits: { total: totalCommits, additions: totalAdditions, deletions: totalDeletions },
                merge_requests: { total: mrs.length, merged: mergedMRs },
                issues: { total: issues.length, closed: closedIssues }
            },
            activity: {
                by_day: dayCount,
                by_hour: hourCount,
                most_active_day: mostActiveDay[0],
                most_active_date: mostActiveDate[0],
                most_active_date_commits: mostActiveDate[1],
                streak_days: maxStreak || 1,
                night_commits: nightCommits,
                weekend_commits: weekendCommits
            },
            projects: {
                project_count: projects.length,
                top_project: topProject[0],
                top_project_commits: topProject[1]
            }
        };
    }

    generateStory(metrics, year) {
        const slides = [];
        const m = metrics;
        
        // Welcome
        slides.push({
            id: 'welcome',
            type: 'intro',
            title: `Tu ${year} en GitLab`,
            subtitle: 'Vamos a ver qué lograste este año...'
        });
        
        // Commits
        slides.push({
            id: 'commits',
            type: 'stat',
            title: 'Commits',
            value: m.base.commits.total,
            description: `Escribiste ${m.base.commits.additions.toLocaleString()} líneas de código`,
            subtext: `y eliminaste ${m.base.commits.deletions.toLocaleString()} líneas`,
            emoji: '📝'
        });
        
        // Most active day
        if (m.activity.most_active_date) {
            slides.push({
                id: 'peak_day',
                type: 'highlight',
                title: 'Tu día más productivo',
                value: new Date(m.activity.most_active_date).toLocaleDateString('es-ES', { 
                    weekday: 'long', 
                    year: 'numeric', 
                    month: 'long', 
                    day: 'numeric' 
                }),
                description: `${m.activity.most_active_date_commits} commits en un solo día!`,
                emoji: '🔥'
            });
        }
        
        // Weekly pattern
        slides.push({
            id: 'best_day',
            type: 'chart',
            title: `Los ${m.activity.most_active_day} son tu día`,
            description: 'Tu día más activo de la semana',
            data: m.activity.by_day,
            chart_type: 'bar',
            emoji: '📅'
        });
        
        // Merge Requests
        slides.push({
            id: 'mrs',
            type: 'stat',
            title: 'Merge Requests',
            value: m.base.merge_requests.merged,
            description: `De ${m.base.merge_requests.total} MRs creados`,
            emoji: '🔀'
        });
        
        // Top project
        slides.push({
            id: 'project',
            type: 'highlight',
            title: 'Tu proyecto favorito',
            value: m.projects.top_project?.split('/').pop() || 'N/A',
            description: `${m.projects.top_project_commits} commits`,
            subtext: `Contribuiste a ${m.projects.project_count} proyectos este año`,
            emoji: '📁'
        });
        
        // Streak
        if (m.activity.streak_days > 1) {
            slides.push({
                id: 'streak',
                type: 'achievement',
                title: 'Racha de commits',
                value: `${m.activity.streak_days} días`,
                description: 'Tu racha más larga de commits consecutivos',
                emoji: '🔥'
            });
        }
        
        // Night owl
        if (m.activity.night_commits > m.base.commits.total * 0.1) {
            slides.push({
                id: 'night_owl',
                type: 'achievement',
                title: 'Night Owl 🦉',
                value: `${m.activity.night_commits} commits`,
                description: 'Commits entre las 22:00 y las 06:00',
                emoji: '🦉'
            });
        }
        
        // Summary
        slides.push({
            id: 'summary',
            type: 'summary',
            title: `Eso fue tu ${year}`,
            stats: [
                { label: 'Commits', value: m.base.commits.total },
                { label: 'MRs Merged', value: m.base.merge_requests.merged },
                { label: 'Proyectos', value: m.projects.project_count },
                { label: 'Líneas escritas', value: m.base.commits.additions }
            ],
            footer: '¡Sigue así! 🚀'
        });
        
        return { year, slides, total_slides: slides.length };
    }

    showProgress() {
        this.progressSection.classList.remove('hidden');
        this.generateBtn.disabled = true;
    }

    hideProgress() {
        this.progressSection.classList.add('hidden');
        this.generateBtn.disabled = false;
    }

    updateProgress(percent, text) {
        this.progressFill.style.width = `${percent}%`;
        this.progressText.textContent = text;
    }

    showError(message) {
        // For now, just alert. Could be a nicer toast.
        alert(message);
    }
}

// Initialize app
document.addEventListener('DOMContentLoaded', () => {
    new GitLabWrappedApp();
});
