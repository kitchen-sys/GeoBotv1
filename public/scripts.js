function smoothScroll(event) {
    if (event.target.hash) {
        const target = document.querySelector(event.target.hash);
        if (target) {
            event.preventDefault();
            target.scrollIntoView({ behavior: 'smooth' });
        }
    }
}

document.querySelectorAll('a[href^="#"]').forEach(link => {
    link.addEventListener('click', smoothScroll);
});

document.getElementById('year').textContent = new Date().getFullYear();

const form = document.getElementById('contact-form');
if (form) {
    form.addEventListener('submit', (event) => {
        event.preventDefault();
        alert('In production, this would send your message to Kyzlo Labs.');
        form.reset();
    });
}
