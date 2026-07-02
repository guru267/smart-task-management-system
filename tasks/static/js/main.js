// Client-side interactions for Smart Task Management System

document.addEventListener('DOMContentLoaded', function() {
    // 1. Auto-dismiss alerts after 5 seconds
    const alerts = document.querySelectorAll('.alert-dismissible');
    alerts.forEach(function(alert) {
        setTimeout(function() {
            // Using bootstrap utility to close
            if (typeof bootstrap !== 'undefined') {
                const bsAlert = new bootstrap.Alert(alert);
                bsAlert.close();
            } else {
                alert.style.transition = 'opacity 0.5s ease';
                alert.style.opacity = '0';
                setTimeout(() => alert.remove(), 500);
            }
        }, 5000);
    });

    // 2. Add confirmation message to any delete operations
    const deleteButtons = document.querySelectorAll('.btn-confirm-delete');
    deleteButtons.forEach(button => {
        button.addEventListener('click', function(e) {
            const taskTitle = this.getAttribute('data-task-title') || 'this item';
            if (!confirm(`Are you sure you want to delete "${taskTitle}"? This action cannot be undone.`)) {
                e.preventDefault();
            }
        });
    });

    // 3. Password visibility toggle (if requested fields exist)
    const togglePassword = document.querySelector('#togglePassword');
    const passwordField = document.querySelector('#id_password1') || document.querySelector('#id_password');
    if (togglePassword && passwordField) {
        togglePassword.addEventListener('click', function() {
            const type = passwordField.getAttribute('type') === 'password' ? 'text' : 'password';
            passwordField.setAttribute('type', type);
            // Toggle icon
            const icon = this.querySelector('i');
            if (icon) {
                icon.classList.toggle('bi-eye');
                icon.classList.toggle('bi-eye-slash');
            }
        });
    }

    // 4. Form date validation helper
    const taskForm = document.querySelector('.task-form-validate');
    if (taskForm) {
        const dueDateInput = taskForm.querySelector('input[type="date"]');
        if (dueDateInput) {
            dueDateInput.addEventListener('change', function() {
                const selectedDate = new Date(this.value);
                const today = new Date();
                today.setHours(0, 0, 0, 0);
                selectedDate.setHours(0, 0, 0, 0);

                if (selectedDate < today) {
                    alert("Warning: You are selecting a due date in the past.");
                }
            });
        }
    }
});
