document.addEventListener('DOMContentLoaded', () => {
    const searchInput = document.getElementById('searchInput');
    const searchBtn = document.getElementById('searchBtn');
    const resultsSection = document.getElementById('resultsSection');
    const btnText = document.getElementById('btnText');
    const spinner = document.querySelector('.spinner');

    const originalUrlInput = document.getElementById('originalUrlInput');

    // Navigation & Sections
    const navDashboard = document.getElementById('navDashboard');
    const navSearch = document.getElementById('navSearch');
    const dashboardSection = document.getElementById('dashboardSection');
    const searchSection = document.getElementById('searchSection');
    // resultsSection is already declared above

    // Load Stats on Init
    fetchDashboardStats();

    // Navigation Events
    navDashboard.addEventListener('click', (e) => {
        e.preventDefault();
        switchView('dashboard');
    });

    navSearch.addEventListener('click', (e) => {
        e.preventDefault();
        switchView('search');
    });

    function switchView(view) {
        if (view === 'dashboard') {
            dashboardSection.classList.remove('hidden');
            searchSection.classList.add('hidden');
            resultsSection.classList.add('hidden'); // Hide results when going to dash

            navDashboard.classList.add('active');
            navSearch.classList.remove('active');

            fetchDashboardStats(); // Refresh stats
        } else {
            dashboardSection.classList.add('hidden');
            searchSection.classList.remove('hidden');
            // Don't auto-hide results if they exist, but normally we might want to keep state
            if (resultsSection.innerHTML.trim() !== '') {
                resultsSection.classList.remove('hidden');
            }

            navDashboard.classList.remove('active');
            navSearch.classList.add('active');
        }
    }

    async function fetchDashboardStats() {
        try {
            const res = await fetch('/api/v1/dashboard/stats');
            if (res.ok) {
                const data = await res.json();
                document.getElementById('statTotalScans').textContent = data.total_scans_today;
                document.getElementById('statHighRisk').textContent = data.high_risk_detected;
                document.getElementById('statTakedowns').textContent = data.takedowns_issued;
                document.getElementById('statStatus').textContent = data.system_status;
            }
        } catch (error) {
            console.error('Failed to load stats:', error);
        }
    }

    async function performSearch() {
        const query = searchInput.value.trim();
        const originalUrl = originalUrlInput.value.trim();

        if (!query && !originalUrl) {
            alert('Please enter a keyword OR an original video URL.');
            return;
        }

        // UI Loading State
        btnText.classList.add('hidden');
        spinner.classList.remove('hidden');
        searchBtn.disabled = true;
        resultsSection.classList.add('hidden');
        resultsSection.innerHTML = '';

        try {
            let apiUrl = `/api/v1/search?max_results=10`;
            if (originalUrl) {
                apiUrl += `&original_video_url=${encodeURIComponent(originalUrl)}`;
            }
            if (query) {
                apiUrl += `&query=${encodeURIComponent(query)}`;
            }

            const response = await fetch(apiUrl);
            const data = await response.json();

            if (data.results && data.results.length > 0) {
                renderResults(data.results);
                resultsSection.classList.remove('hidden');
            } else {
                alert('No results found.');
            }
        } catch (error) {
            console.error('Error:', error);
            alert('An error occurred while fetching results.');
        } finally {
            // Reset UI
            btnText.classList.remove('hidden');
            spinner.classList.add('hidden');
            searchBtn.disabled = false;
        }
    }

    function renderResults(results) {
        results.forEach(video => {
            const card = document.createElement('div');
            card.className = 'card';

            // Determine badge class
            const riskClass = video.risk_score >= 50 ? 'high-risk' : (video.risk_score > 20 ? 'medium-risk' : 'low-risk');

            // Build risk factors HTML
            const riskFactorsHtml = video.risk_factors.map(factor =>
                `<div class="risk-item">⚠️ ${factor}</div>`
            ).join('');

            // Visual Match Badge
            const visualMatchBadge = video.match_type === 'Visual Match'
                ? `<span class="badge visual-match">👁️ Visual Match</span>`
                : '';

            card.innerHTML = `
                <img src="${video.thumbnail_url}" alt="${video.title}" class="thumbnail">
                <div class="card-content">
                    <div class="badges">
                        <span class="badge ${riskClass}">${video.status}</span>
                        <span class="badge">Score: ${video.risk_score}</span>
                        ${visualMatchBadge}
                    </div>
                    <h3>${video.title}</h3>
                    <div class="channel">${video.channel_title}</div>
                    
                    ${riskFactorsHtml ? `<div class="risk-factors">${riskFactorsHtml}</div>` : ''}
                </div>
            `;
            resultsSection.appendChild(card);
        });
    }

    searchBtn.addEventListener('click', performSearch);
    searchInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') performSearch();
    });
});
