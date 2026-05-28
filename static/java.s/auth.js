function togglePassword() {
    const passwordInput = document.getElementById('password');
    const eyeIcon = document.querySelector('button i'); // Targets the Lucide icon inside the button

    if (passwordInput.type === 'password') {
        passwordInput.type = 'text';
        // Optional: Change icon color or style if needed to indicate "visible"
        eyeIcon.setAttribute('data-lucide', 'eye-off'); 
    } else {
        passwordInput.type = 'password';
        eyeIcon.setAttribute('data-lucide', 'eye');
    }
    
    // Re-render icons to apply the change (since we swapped the icon name)
    lucide.createIcons();
}