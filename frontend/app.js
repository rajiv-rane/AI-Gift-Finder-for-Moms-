document.getElementById('searchBtn').addEventListener('click', async () => {
    const query = document.getElementById('queryInput').value.trim();
    if (!query) return;

    const btn = document.getElementById('searchBtn');
    const btnText = btn.querySelector('.btn-text');
    const loader = document.getElementById('btnLoader');
    const resultsSection = document.getElementById('resultsSection');
    
    // UI Loading state
    btnText.style.display = 'none';
    loader.style.display = 'block';
    btn.disabled = true;
    resultsSection.style.display = 'none';

    try {
        const response = await fetch('http://127.0.0.1:8000/api/v1/recommend', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ query })
        });
        
        const data = await response.json();
        
        // Populate Summary
        document.getElementById('summaryEn').textContent = data.summary_en;
        document.getElementById('summaryAr').textContent = data.summary_ar;
        
        const confidenceScore = Math.round((data.confidence_score || 0) * 100);
        const badge = document.getElementById('confidenceBadge');
        badge.textContent = `Confidence: ${confidenceScore}%`;
        
        // Color code the badge based on confidence
        if (confidenceScore >= 80) {
            badge.style.color = '#34d399'; badge.style.borderColor = '#10b981'; badge.style.background = 'rgba(16, 185, 129, 0.2)';
        } else if (confidenceScore >= 50) {
            badge.style.color = '#fbbf24'; badge.style.borderColor = '#f59e0b'; badge.style.background = 'rgba(245, 158, 11, 0.2)';
        } else {
            badge.style.color = '#f87171'; badge.style.borderColor = '#ef4444'; badge.style.background = 'rgba(239, 68, 68, 0.2)';
        }
        
        // Populate Grid
        const grid = document.getElementById('productsGrid');
        grid.innerHTML = '';
        
        if (data.recommendations && data.recommendations.length > 0) {
            data.recommendations.forEach((item, i) => {
                const card = document.createElement('div');
                card.className = 'product-card';
                card.style.animation = `fadeInUp 0.5s ease ${i * 0.1}s both`;
                
                card.innerHTML = `
                    <div class="product-name">${item.product_name}</div>
                    <div class="reason-box en">${item.reason_en}</div>
                    <div class="reason-box ar">${item.reason_ar}</div>
                `;
                grid.appendChild(card);
            });
        } else {
            grid.innerHTML = `<p style="color: var(--primary)">${data.uncertainty_reason || 'No products found.'}</p>`;
        }
        
        resultsSection.style.display = 'block';
    } catch (err) {
        alert('Failed to connect to the API. Is your FastAPI server running?');
        console.error(err);
    } finally {
        btnText.style.display = 'block';
        loader.style.display = 'none';
        btn.disabled = false;
    }
});
