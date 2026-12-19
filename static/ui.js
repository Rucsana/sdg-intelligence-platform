/* Shared UI interactions: mobile navigation menu */
(function () {
    document.addEventListener('DOMContentLoaded', function () {
        var btn = document.querySelector('.mobile-menu-btn');
        if (!btn) return;
        var nav = btn.closest('.navbar');
        var menu = nav ? nav.querySelector('.nav-account, .nav-links') : null;
        if (!menu) return;

        btn.addEventListener('click', function () {
            var isOpen = menu.classList.toggle('mobile-open');
            btn.setAttribute('aria-expanded', isOpen ? 'true' : 'false');
            btn.textContent = isOpen ? '✕' : '☰';
        });

        document.addEventListener('click', function (e) {
            if (!nav.contains(e.target) && menu.classList.contains('mobile-open')) {
                menu.classList.remove('mobile-open');
                btn.setAttribute('aria-expanded', 'false');
                btn.textContent = '☰';
            }
        });
    });
})();
