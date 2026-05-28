lucide.createIcons();

// Mobile Menu Toggle (Simple implementation)
const menuBtn = document.getElementById('mobile-menu-btn');
const sidebar = document.getElementById('sidebar');

if(menuBtn && sidebar) {
    menuBtn.addEventListener('click', () => {
        sidebar.classList.toggle('hidden');
        sidebar.classList.toggle('fixed');
        sidebar.classList.toggle('inset-y-0');
        sidebar.classList.toggle('left-0');
        sidebar.classList.toggle('z-50');
        sidebar.classList.toggle('shadow-xl');
    });
}

// --- NEW FEATURES: Home Button & Contact Info ---
document.addEventListener('DOMContentLoaded', () => {
    // 1. Sidebar Injection (Matches Admin Dashboard)
    const sidebarNav = document.querySelector('#sidebar nav');
    if (sidebarNav) {
        const homeLink = document.createElement('a');
        homeLink.href = '/';
        homeLink.className = 'flex items-center px-4 py-2 text-gray-600 hover:bg-gray-50 rounded-md transition-colors';
        homeLink.innerHTML = '<i data-lucide="home" class="w-5 h-5 mr-3"></i> Back to Home';
        sidebarNav.insertBefore(homeLink, sidebarNav.firstChild);
        if (window.lucide) lucide.createIcons();
    }

    const header = document.querySelector('header');
    
    if (header) {
        const navContainer = document.createElement('div');
        navContainer.className = 'flex items-center gap-4 ml-auto';

        // 2. Contact Button
        const contactBtn = document.createElement('button');
        contactBtn.className = 'px-4 py-2 text-sm font-medium text-white bg-blue-600 rounded-md hover:bg-blue-700 transition-colors flex items-center';
        contactBtn.innerHTML = '<i data-lucide="phone" class="w-4 h-4 mr-2"></i> Contact Hospital';
        contactBtn.onclick = () => {
            alert("🏥 Hospital Contact Details\n\n📍 Location: 123 Health Avenue, Medical District\n📞 Phone: +91 98765 43210\n📧 Email: support@hospital.com\n🚑 Emergency: 108");
        };
        navContainer.appendChild(contactBtn);

        header.appendChild(navContainer);
        
        if (window.lucide) lucide.createIcons();
    }
});