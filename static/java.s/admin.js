// Admin Interaction Logic

// Confirmation popup for sensitive actions
function confirmAction() {
    return confirm("Are you sure you want to confirm this appointment? This will update the patient's status.");
}

document.addEventListener('DOMContentLoaded', function() {
    console.log("Admin Panel Loaded");
    // You can add more admin-specific logic here later (e.g., live refresh)
});