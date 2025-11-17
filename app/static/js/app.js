// Handle form submission
document.getElementById('fitForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    
    // Get form elements
    const submitBtn = document.getElementById('submitBtn');
    const submitText = document.getElementById('submitText');
    const loadingText = document.getElementById('loadingText');
    const resultsDiv = document.getElementById('results');
    const errorDiv = document.getElementById('errorMessage');
    const resultContent = document.getElementById('resultContent');
    
    // Get form values
    const userText = document.getElementById('user_text').value.trim();
    const jobText = document.getElementById('job_text').value.trim();
    const language = document.getElementById('language').value;
    
    // Validate
    if (!userText || !jobText) {
        showError('الرجاء إدخال الملف الشخصي ووصف الوظيفة / Please enter user profile and job description');
        return;
    }
    
    // Show loading state
    submitBtn.disabled = true;
    submitText.classList.add('hidden');
    loadingText.classList.remove('hidden');
    resultsDiv.classList.add('hidden');
    errorDiv.classList.add('hidden');
    
    try {
        // Call API
        const response = await fetch('/v1/explain-fit', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                user_text: userText,
                job_text: jobText,
                language: language
            })
        });
        
        if (!response.ok) {
            const errorData = await response.json().catch(() => ({ detail: 'Unknown error' }));
            throw new Error(errorData.detail || `HTTP error! status: ${response.status}`);
        }
        
        const data = await response.json();
        
        // Render results
        renderResults(data);
        
        // Show results
        resultsDiv.classList.remove('hidden');
        
    } catch (error) {
        console.error('Error:', error);
        showError(`خطأ: ${error.message} / Error: ${error.message}`);
    } finally {
        // Reset button state
        submitBtn.disabled = false;
        submitText.classList.remove('hidden');
        loadingText.classList.add('hidden');
    }
});

function showError(message) {
    const errorDiv = document.getElementById('errorMessage');
    errorDiv.textContent = message;
    errorDiv.classList.remove('hidden');
    document.getElementById('results').classList.remove('hidden');
}

function renderResults(data) {
    // Render summary
    document.getElementById('summary').textContent = data.summary || 'لا يوجد ملخص / No summary available';
    
    // Render fit reasons
    const fitReasonsDiv = document.getElementById('fitReasons');
    if (data.fit_reasons && data.fit_reasons.length > 0) {
        fitReasonsDiv.innerHTML = data.fit_reasons.map((reason, idx) => `
            <div class="fit-reason-item">
                <h4>${idx + 1}. ${reason.reason}</h4>
                ${reason.evidence_from_user && reason.evidence_from_user.length > 0 ? `
                    <div class="evidence-list">
                        <strong>من المستخدم / From User:</strong>
                        <ul>
                            ${reason.evidence_from_user.map(evidence => `<li>${evidence}</li>`).join('')}
                        </ul>
                    </div>
                ` : ''}
                ${reason.evidence_from_job && reason.evidence_from_job.length > 0 ? `
                    <div class="evidence-list">
                        <strong>من الوظيفة / From Job:</strong>
                        <ul>
                            ${reason.evidence_from_job.map(evidence => `<li>${evidence}</li>`).join('')}
                        </ul>
                    </div>
                ` : ''}
            </div>
        `).join('');
    } else {
        fitReasonsDiv.innerHTML = '<p>لا توجد أسباب متاحة / No fit reasons available</p>';
    }
    
    // Render skill match matrix
    const skillMatrixBody = document.getElementById('skillMatrixBody');
    if (data.skill_match_matrix && data.skill_match_matrix.length > 0) {
        skillMatrixBody.innerHTML = data.skill_match_matrix.map(item => `
            <tr>
                <td>${item.job_requirement || '-'}</td>
                <td>
                    ${item.matched_user_signals && item.matched_user_signals.length > 0 
                        ? `<ul style="list-style-position: inside; margin: 0;">${item.matched_user_signals.map(signal => `<li>${signal}</li>`).join('')}</ul>`
                        : '-'}
                </td>
                <td>
                    <span class="match-strength ${item.match_strength ? item.match_strength.toLowerCase() : 'low'}">
                        ${item.match_strength || 'Low'}
                    </span>
                </td>
                <td>${item.notes || '-'}</td>
            </tr>
        `).join('');
    } else {
        skillMatrixBody.innerHTML = '<tr><td colspan="4" style="text-align: center;">لا توجد بيانات متاحة / No data available</td></tr>';
    }
    
    // Render gaps
    const gapsDiv = document.getElementById('gaps');
    if (data.gaps && data.gaps.length > 0) {
        gapsDiv.innerHTML = data.gaps.map(gap => `
            <div class="gap-item">
                <h4>${gap.gap}</h4>
                <p><strong>اقتراح للتحسين / Suggested Upskilling:</strong> ${gap.suggested_upskilling}</p>
            </div>
        `).join('');
    } else {
        gapsDiv.innerHTML = '<p>لا توجد فجوات محددة / No gaps identified</p>';
    }
    
    // Render confidence
    const confidence = data.confidence || 0;
    const confidenceFill = document.getElementById('confidenceFill');
    const confidenceValue = document.getElementById('confidenceValue');
    confidenceFill.style.width = `${confidence}%`;
    confidenceValue.textContent = `${confidence}%`;
    
    // Render warnings
    const warningsSection = document.getElementById('warningsSection');
    const warningsList = document.getElementById('warnings');
    if (data.warnings && data.warnings.length > 0) {
        warningsList.innerHTML = data.warnings.map(warning => `<li>${warning}</li>`).join('');
        warningsSection.classList.remove('hidden');
    } else {
        warningsSection.classList.add('hidden');
    }
}

