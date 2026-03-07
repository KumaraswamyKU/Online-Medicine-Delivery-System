const menuToggle = document.getElementById('menuToggle');
const actions = document.getElementById('actions');

if (menuToggle && actions) {
    menuToggle.addEventListener('click', () => {
        const isOpen = actions.classList.toggle('open');
        menuToggle.setAttribute('aria-expanded', isOpen ? 'true' : 'false');
    });
}





