lucide.createIcons();

const fileInput = document.getElementById('fileInput');
const fileNameDisplay = document.getElementById('fileName');
const dropZone = document.getElementById('dropZone');
const form = document.getElementById('uploadForm');
const submitBtn = document.getElementById('submitBtn');
const btnText = document.getElementById('btnText');

let selectedFile = null;

// File validation
function validateFile(file) {
    const maxSize = 50 * 1024 * 1024; // 50MB
    const allowedTypes = ['video/mp4', 'video/mov', 'video/avi', 'video/quicktime'];

    if (!allowedTypes.includes(file.type)) {
        showError('Please select a valid video file (MP4, MOV, or AVI)');
        return false;
    }

    if (file.size > maxSize) {
        showError('File size must be less than 50MB');
        return false;
    }

    return true;
}

// Show error message
function showError(message) {
    // Create error message element if it doesn't exist
    let errorMessage = document.getElementById('errorMessage');
    if (!errorMessage) {
        errorMessage = document.createElement('div');
        errorMessage.id = 'errorMessage';
        errorMessage.className = 'mt-4 p-3 bg-red-50 border border-red-200 rounded-lg text-red-700 text-sm hidden';
        form.appendChild(errorMessage);
    }
    errorMessage.textContent = message;
    errorMessage.classList.remove('hidden');
    setTimeout(() => {
        errorMessage.classList.add('hidden');
    }, 5000);
}

// Format file size
function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
}

// Show video preview
function showVideoPreview(file) {
    const videoPreview = document.getElementById('videoPreview');
    if (videoPreview) {
        const url = URL.createObjectURL(file);
        videoPreview.src = url;
        videoPreview.classList.remove('hidden');
    }

    // Update file name display
    fileNameDisplay.textContent = `${file.name} (${formatFileSize(file.size)})`;
    fileNameDisplay.classList.add('text-green-600');

    // Add a check icon visually
    const iconContainer = dropZone.querySelector('.w-12');
    if (iconContainer) {
        iconContainer.innerHTML = '<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="lucide lucide-check text-green-500"><path d="M20 6 9 17l-5-5"/></svg>';
    }
}

// Handle file selection
fileInput.addEventListener('change', function() {
    if(this.files && this.files.length > 0) {
        const file = this.files[0];
        selectedFile = file;

        if (validateFile(file)) {
            showVideoPreview(file);
        } else {
            // Reset if invalid
            this.value = '';
            selectedFile = null;
            const videoPreview = document.getElementById('videoPreview');
            if (videoPreview) videoPreview.classList.add('hidden');
            fileNameDisplay.textContent = 'Click or Drag video here';
            fileNameDisplay.classList.remove('text-green-600', 'text-red-600');
            const iconContainer = dropZone.querySelector('.w-12');
            if (iconContainer) {
                iconContainer.innerHTML = '<i data-lucide="video" class="w-6 h-6 text-gray-400 group-hover:text-red-500 transition"></i>';
                lucide.createIcons();
            }
        }
    }
});

// Drag and Drop Visuals
dropZone.addEventListener('dragover', (e) => {
    e.preventDefault();
    dropZone.classList.add('dragover');
});

dropZone.addEventListener('dragleave', () => {
    dropZone.classList.remove('dragover');
});

dropZone.addEventListener('drop', (e) => {
    e.preventDefault();
    dropZone.classList.remove('dragover');
    const files = e.dataTransfer.files;
    if (files.length > 0) {
        fileInput.files = files;
        // Trigger change event manually
        const event = new Event('change');
        fileInput.dispatchEvent(event);
    }
});

// Upload progress simulation
function simulateUploadProgress() {
    // Create progress bar if it doesn't exist
    let progressContainer = document.getElementById('progressContainer');
    if (!progressContainer) {
        progressContainer = document.createElement('div');
        progressContainer.id = 'progressContainer';
        progressContainer.className = 'mt-4';
        progressContainer.innerHTML = `
            <div class="w-full bg-gray-200 rounded-full h-2">
                <div id="fileProgress" class="bg-red-600 h-2 rounded-full transition-all duration-300" style="width: 0%"></div>
            </div>
            <p class="text-xs text-gray-500 mt-1 text-center">Uploading...</p>
        `;
        form.appendChild(progressContainer);
    }

    const fileProgress = document.getElementById('fileProgress');
    let progress = 0;
    const interval = setInterval(() => {
        progress += Math.random() * 15;
        if (progress >= 100) {
            progress = 100;
            clearInterval(interval);
        }
        fileProgress.style.width = progress + '%';
    }, 200);
}

// Loading State on Submit
form.addEventListener('submit', (e) => {
    if (!selectedFile) {
        e.preventDefault();
        showError('Please select a video file first');
        return;
    }

    // Note: We do NOT preventDefault here because the form needs to submit to Flask.
    // The progress bar will show briefly before the page navigates/reloads.
    
    submitBtn.disabled = true;
    submitBtn.classList.add('opacity-75', 'cursor-not-allowed');
    btnText.textContent = "Uploading to Cloud...";

    // Add spinner
    const icon = submitBtn.querySelector('svg');
    if(icon) icon.remove();
    const spinner = document.createElement('div');
    spinner.className = 'spinner ml-2';
    submitBtn.appendChild(spinner);

    // Start progress animation
    simulateUploadProgress();
});