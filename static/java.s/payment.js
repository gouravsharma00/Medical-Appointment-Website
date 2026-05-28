lucide.createIcons();

document.addEventListener('DOMContentLoaded', () => {
    const cardInput = document.getElementById('cardNumber');
    const expiryInput = document.getElementById('expiry');
    const form = document.getElementById('paymentForm');
    const payBtn = document.getElementById('payBtn');

    // Format Card Number with spaces
    cardInput.addEventListener('input', (e) => {
        let value = e.target.value.replace(/\D/g, '');
        value = value.replace(/(.{4})/g, '$1 ').trim();
        e.target.value = value;
    });

    // Format Expiry Date (MM/YY)
    expiryInput.addEventListener('input', (e) => {
        let value = e.target.value.replace(/\D/g, '');
        if (value.length >= 2) {
            value = value.substring(0, 2) + '/' + value.substring(2, 4);
        }
        e.target.value = value;
    });

    // Handle Form Submission with Loading State
    form.addEventListener('submit', (e) => {
        e.preventDefault(); // Stop immediate submit to show animation
        
        // Disable button and show spinner
        payBtn.disabled = true;
        const originalText = payBtn.innerHTML;
        
        payBtn.innerHTML = `
            <svg class="animate-spin -ml-1 mr-3 h-5 w-5 text-white" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
                <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
            </svg>
            Processing...
        `;
        payBtn.classList.add('opacity-75', 'cursor-not-allowed');

        // Simulate network delay (2 seconds) then submit
        setTimeout(() => {
            form.submit();
        }, 2000);
    });
});