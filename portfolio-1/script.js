const themeToggle = document.querySelector('.theme-toggle');
const systemTheme = window.matchMedia('(prefers-color-scheme: dark)');

function isDarkTheme() {
    const theme = document.documentElement.dataset.theme;
    return theme ? theme === 'dark' : systemTheme.matches;
}

function updateThemeButton() {
    themeToggle.setAttribute('aria-pressed', String(isDarkTheme()));
}

themeToggle.addEventListener('click', () => {
    const theme = isDarkTheme() ? 'light' : 'dark';
    document.documentElement.dataset.theme = theme;
    try {
        localStorage.setItem('theme', theme);
    } catch {
        // Theme changes still work for the current page.
    }
    updateThemeButton();
});

systemTheme.addEventListener('change', updateThemeButton);
updateThemeButton();

const siteHeader = document.querySelector('.site-header');
const checkpointBar = siteHeader.querySelector('.checkpoint-bar');
const checkpoints = Array.from(checkpointBar.querySelectorAll('a')).map((link) => ({
    link,
    target: document.getElementById(link.hash.slice(1))
}));
let activeCheckpoint = checkpoints[0];
let pendingFrame = false;

function updateCheckpoint() {
    pendingFrame = false;
    const marker = Math.max(0, siteHeader.getBoundingClientRect().bottom) + 18;
    let current = checkpoints[0];
    for (const checkpoint of checkpoints) {
        if (checkpoint.target.getBoundingClientRect().top > marker) break;
        current = checkpoint;
    }
    if (current !== activeCheckpoint) {
        activeCheckpoint.link.removeAttribute('aria-current');
        current.link.setAttribute('aria-current', 'location');
        activeCheckpoint = current;
    }
}

function queueCheckpointUpdate() {
    if (!pendingFrame) {
        pendingFrame = true;
        requestAnimationFrame(updateCheckpoint);
    }
}

function updateCheckpointOffset() {
    document.documentElement.style.setProperty('--header-height', siteHeader.offsetHeight + 'px');
    queueCheckpointUpdate();
}

updateCheckpointOffset();
new ResizeObserver(updateCheckpointOffset).observe(siteHeader);
window.addEventListener('scroll', queueCheckpointUpdate, { passive: true });
window.addEventListener('resize', queueCheckpointUpdate);
function scrollToCheckpoint() {
    const hash = location.hash || '#home';
    const checkpoint = checkpoints.find(({ link }) => link.hash === hash);
    if (!checkpoint) return;

    requestAnimationFrame(() => {
        if ((location.hash || '#home') === hash) {
            checkpoint.target.scrollIntoView({ block: 'start' });
            queueCheckpointUpdate();
        }
    });
}

window.addEventListener('hashchange', scrollToCheckpoint);
if (location.hash) {
    window.addEventListener('pageshow', scrollToCheckpoint, { once: true });
}

const archiveRoutes = new Map([
    ['bike', 'bike.html'],
    ['cave', 'cave.html'],
    ['motor', 'motor.html'],
    ['ml', 'ML.html'],
    ['llm', 'LLM.html'],
    ['race', 'race.html']
]);
const archive = document.getElementById('archived-project');
let archiveRequest;

async function loadArchivedProject() {
    archiveRequest?.abort();
    archive.hidden = true;
    archive.replaceChildren();

    const file = archiveRoutes.get(location.hash.slice(1));
    if (!file) return;

    archiveRequest = new AbortController();
    const { signal } = archiveRequest;

    try {
        const response = await fetch('content/projects/' + file, { signal });
        if (!response.ok) throw new Error('Archived project unavailable');
        const html = await response.text();
        if (signal.aborted) return;
        const template = document.createElement('template');
        template.innerHTML = html;
        const wrapper = template.content.querySelector('.project-detail');
        if (!wrapper) throw new Error('Archived project content missing');
        const heading = wrapper.querySelector('h1');
        if (heading) {
            const title = document.createElement('h2');
            title.textContent = heading.textContent;
            heading.replaceWith(title);
            archive.setAttribute('aria-label', title.textContent);
        }
        archive.append(template.content);
    } catch {
        if (signal.aborted) return;
        archive.textContent = 'Archived project unavailable.';
    }

    archive.hidden = false;
    archive.focus({ preventScroll: true });
    archive.scrollIntoView();
}

window.addEventListener('hashchange', loadArchivedProject);
loadArchivedProject();
