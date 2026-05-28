lucide.createIcons();

document.addEventListener('DOMContentLoaded', () => {
    const cardInput = document.getElementById('cardNumber');
    const expiryInput = document.getElementById('expiry');
    const form = document.getElementById('paymentForm');
    const payBtn = document.getElementById('payBtn');

    // Format Card Number with spaces
    if (cardInput) {
        cardInput.addEventListener('input', (e) => {
            let value = e.target.value.replace(/\D/g, '');
            value = value.replace(/(.{4})/g, '$1 ').trim();
            e.target.value = value;
        });
    }

    // Format Expiry Date (MM/YY)
    if (expiryInput) {
        expiryInput.addEventListener('input', (e) => {
            let value = e.target.value.replace(/\D/g, '');
            if (value.length >= 2) {
                value = value.substring(0, 2) + '/' + value.substring(2, 4);
            }
            e.target.value = value;
        });
    }

    // Handle Form Submission with Loading State
    if (form) {
        form.addEventListener('submit', (e) => {
            // Note: In a real Razorpay integration, you would fetch the order ID here
            // and open the Razorpay modal instead of submitting the form directly.
            
            payBtn.disabled = true;
            payBtn.innerHTML = 'Processing...';
            payBtn.classList.add('opacity-75', 'cursor-not-allowed');
        });
    }
});