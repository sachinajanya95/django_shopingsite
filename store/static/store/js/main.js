document.addEventListener('DOMContentLoaded', () => {
    // Quantity stepper buttons (+/-)
    document.querySelectorAll('[data-stepper]').forEach((stepper) => {
        const input = stepper.querySelector('input[type="number"]');
        const decBtn = stepper.querySelector('[data-step="down"]');
        const incBtn = stepper.querySelector('[data-step="up"]');
        if (!input) return;

        const min = parseInt(input.getAttribute('min') || '1', 10);
        const maxAttr = input.getAttribute('max');
        const max = maxAttr ? parseInt(maxAttr, 10) : Infinity;

        if (decBtn) {
            decBtn.addEventListener('click', () => {
                const current = parseInt(input.value || '1', 10);
                if (current > min) {
                    input.value = current - 1;
                    input.dispatchEvent(new Event('change', { bubbles: true }));
                }
            });
        }

        if (incBtn) {
            incBtn.addEventListener('click', () => {
                const current = parseInt(input.value || '1', 10);
                if (current < max) {
                    input.value = current + 1;
                    input.dispatchEvent(new Event('change', { bubbles: true }));
                }
            });
        }
    });

    // Show/hide password toggle
    document.querySelectorAll('[data-toggle-password]').forEach((btn) => {
        btn.addEventListener('click', () => {
            const targetId = btn.getAttribute('data-toggle-password');
            const input = document.getElementById(targetId);
            if (!input) return;
            const icon = btn.querySelector('i');
            if (input.type === 'password') {
                input.type = 'text';
                if (icon) {
                    icon.classList.remove('bi-eye');
                    icon.classList.add('bi-eye-slash');
                }
                btn.setAttribute('aria-label', 'Hide password');
            } else {
                input.type = 'password';
                if (icon) {
                    icon.classList.remove('bi-eye-slash');
                    icon.classList.add('bi-eye');
                }
                btn.setAttribute('aria-label', 'Show password');
            }
        });
    });

    // Auto-submit sort / stock filter controls
    document.querySelectorAll('[data-auto-submit]').forEach((el) => {
        el.addEventListener('change', () => {
            const form = el.closest('form');
            if (form) form.submit();
        });
    });

    // Confirmation dialog on destructive forms
    document.querySelectorAll('form[data-confirm]').forEach((form) => {
        form.addEventListener('submit', (e) => {
            const msg = form.getAttribute('data-confirm');
            if (msg && !window.confirm(msg)) {
                e.preventDefault();
            }
        });
    });

    // Auto-dismiss non-danger flash messages after 5 seconds
    document.querySelectorAll('.flash-alert[data-auto-dismiss]').forEach((alertEl) => {
        window.setTimeout(() => {
            if (window.bootstrap && window.bootstrap.Alert) {
                const instance = window.bootstrap.Alert.getOrCreateInstance(alertEl);
                instance.close();
            }
        }, 5000);
    });
});
