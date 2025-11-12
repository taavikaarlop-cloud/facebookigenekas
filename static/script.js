// Facebook Post Generator - Client-side JavaScript

document.addEventListener('DOMContentLoaded', function() {
    const form = document.getElementById('generateForm');
    const urlInput = document.getElementById('urlInput');
    const generateBtn = document.getElementById('generateBtn');
    const statusMessage = document.getElementById('statusMessage');
    const resultSection = document.getElementById('resultSection');

    // Handle form submission
    form.addEventListener('submit', async function(e) {
        e.preventDefault();

        const url = urlInput.value.trim();

        if (!url) {
            showStatus('Palun sisesta URL', 'error');
            return;
        }

        // Validate URL format
        if (!url.startsWith('http://') && !url.startsWith('https://')) {
            showStatus('URL peab algama http:// või https://', 'error');
            return;
        }

        // Disable button and show loading
        setLoading(true);
        showStatus('⏳ Laen ja analüüsin veebilehte...', 'loading');
        resultSection.style.display = 'none';

        try {
            const response = await fetch('/generate', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ url: url })
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.error || 'Viga postituse genereerimisel');
            }

            // Show success message
            showStatus('✓ Postitus genereeritud edukalt!', 'success');

            // Display results
            displayResults(data);

        } catch (error) {
            showStatus(`❌ Viga: ${error.message}`, 'error');
        } finally {
            setLoading(false);
        }
    });
});

function setLoading(isLoading) {
    const generateBtn = document.getElementById('generateBtn');
    const btnText = generateBtn.querySelector('.btn-text');
    const loader = generateBtn.querySelector('.loader');

    if (isLoading) {
        generateBtn.disabled = true;
        btnText.textContent = 'Genereerin...';
        loader.style.display = 'inline-block';
    } else {
        generateBtn.disabled = false;
        btnText.textContent = 'Genereeri';
        loader.style.display = 'none';
    }
}

function showStatus(message, type) {
    const statusMessage = document.getElementById('statusMessage');
    statusMessage.textContent = message;
    statusMessage.className = `status-message ${type}`;
    statusMessage.style.display = 'block';

    // Auto-hide success messages after 5 seconds
    if (type === 'success') {
        setTimeout(() => {
            statusMessage.style.display = 'none';
        }, 5000);
    }
}

function displayResults(data) {
    const resultSection = document.getElementById('resultSection');
    const resultTitle = document.getElementById('resultTitle');
    const resultDescription = document.getElementById('resultDescription');
    const resultDate = document.getElementById('resultDate');
    const resultImage = document.getElementById('resultImage');
    const downloadBtn = document.getElementById('downloadBtn');

    // Populate result data
    resultTitle.textContent = data.article.title || 'N/A';
    resultDescription.textContent = data.article.description || 'N/A';
    resultDate.textContent = data.article.date || 'N/A';

    // Set image
    resultImage.src = data.image_url;
    resultImage.alt = data.article.title;

    // Set download link
    downloadBtn.href = `/download/${data.filename}`;

    // Show result section with animation
    resultSection.style.display = 'block';
    resultSection.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

function generateAnother() {
    const urlInput = document.getElementById('urlInput');
    const resultSection = document.getElementById('resultSection');
    const statusMessage = document.getElementById('statusMessage');

    // Clear input
    urlInput.value = '';
    urlInput.focus();

    // Hide result section
    resultSection.style.display = 'none';
    statusMessage.style.display = 'none';

    // Scroll to top
    window.scrollTo({ top: 0, behavior: 'smooth' });
}
