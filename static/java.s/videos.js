lucide.createIcons();

// --- CATEGORY CHIP LOGIC ---
// This handles the visual selection of chips at the top
const chips = document.querySelectorAll('.chip');

chips.forEach(chip => {
    chip.addEventListener('click', () => {
        // Remove active class from all
        chips.forEach(c => c.classList.remove('active'));
        // Add to clicked
        chip.classList.add('active');
        
        // In a real app, you would filter the grid here
        console.log(`Filtering by: ${chip.textContent}`);
    });
});

// --- HOVER PREVIEW ---
// Plays a small snippet when hovering over a video card
const cards = document.querySelectorAll('.group'); // Selecting the card container

cards.forEach(card => {
    const video = card.querySelector('video');
    if(video) {
        card.addEventListener('mouseenter', () => {
           video.play(); 
           // Auto-play on hover
        });
        card.addEventListener('mouseleave', () => {
            video.pause();
            video.currentTime = 5; // Reset to thumb start
        });
    }
});