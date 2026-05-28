// Function to Open the Modal
function openBookingModal() {
    const modal = document.getElementById('bookingModal');
    if (modal) {
        modal.classList.remove('hidden');
    }
}

// Function to Close the Modal
function closeBookingModal() {
    const modal = document.getElementById('bookingModal');
    if (modal) {
        modal.classList.add('hidden');
    }
}

// Logic: Change Button Text based on "Clinic" vs "Video" selection
document.addEventListener('DOMContentLoaded', function() {
    const modeSelect = document.getElementById('modeSelect');
    const bookBtn = document.getElementById('bookBtn');
    
    if (modeSelect && bookBtn) {
        modeSelect.addEventListener('change', function() {
            if (this.value === 'Video') {
                bookBtn.innerText = "Proceed to Payment (₹500)";
                bookBtn.style.backgroundColor = "#2563eb"; // Blue for Video
            } else {
                bookBtn.innerText = "Confirm Booking (Pay at Clinic)";
                bookBtn.style.backgroundColor = "#dc2626"; // Red for Clinic (YouTube Style)
            }
        });
    }
});