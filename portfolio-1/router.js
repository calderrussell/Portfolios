const routes = new Map([
    ['home', 'content/home.html'],
    ['about', 'content/about.html'],
    ['projects', 'content/projects.html'],
    ['droplet-radiators', 'content/projects/droplet-radiators.html'],
    ['rocket-team', 'content/projects/rocket-team.html'],
    ['cubesat', 'content/projects/cubesat.html'],
    ['nasa', 'content/projects/NASA.html'],
    // Keep existing links to earlier projects working.
    ['bike', 'content/projects/bike.html'],
    ['cave', 'content/projects/cave.html'],
    ['motor', 'content/projects/motor.html'],
    ['ml', 'content/projects/ML.html'],
    ['llm', 'content/projects/LLM.html'],
    ['race', 'content/projects/race.html']
]);

const content = document.getElementById('content-area');
const navLinks = document.querySelectorAll('.nav-link');
let currentRequest;

async function loadRoute(focusContent = false) {
    currentRequest?.abort();
    currentRequest = new AbortController();
    const { signal } = currentRequest;
    const page = location.hash.slice(1) || 'home';
    const path = routes.get(page);

    try {
        if (!path) throw new Error('Unknown route');
        const response = await fetch(path, { signal });
        if (!response.ok) throw new Error('Page unavailable');
        const html = await response.text();
        if (signal.aborted) return;
        content.innerHTML = html;
    } catch {
        if (signal.aborted) return;
        content.innerHTML = '<h1>Page unavailable</h1><p><a href="#home">Return home</a></p>';
    }

    const activePage = !path || ['home', 'about', 'projects'].includes(page) ? page : 'projects';
    for (const link of navLinks) {
        if (link.dataset.page === activePage) {
            link.setAttribute('aria-current', page === activePage ? 'page' : 'location');
        } else {
            link.removeAttribute('aria-current');
        }
    }

    const heading = content.querySelector('h1, h2');
    document.title = page === 'home' ? 'Calder Russell | Engineering Portfolio'
        : (heading ? heading.textContent.trim() + ' | Calder Russell' : 'Calder Russell');
    if (focusContent) {
        const focusTarget = heading || content;
        focusTarget.tabIndex = -1;
        focusTarget.focus({ preventScroll: true });
        window.scrollTo(0, 0);
    }
}

document.querySelector('.skip-link').addEventListener('click', (event) => {
    event.preventDefault();
    content.focus();
});

window.addEventListener('hashchange', () => loadRoute(true));
loadRoute();
