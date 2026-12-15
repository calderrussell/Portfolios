'use strict';

const mast = document.querySelector('.mast');
const menu = mast.querySelector('.menu');
const checkpoints = [...mast.querySelectorAll('nav a')].map(link => ({
    link, section: document.querySelector(link.hash)
}));

function showMenu(open) {
    menu.setAttribute('aria-expanded', String(open));
    mast.classList.toggle('expanded', open);
}
menu.addEventListener('click', event => {
    const open = !mast.classList.contains('expanded');
    showMenu(open);
    if (open && event.detail === 0) checkpoints[0].link.focus();
});
document.addEventListener('click', event => {
    if (!menu.contains(event.target)) showMenu(false);
});
document.addEventListener('keydown', event => {
    if (event.key === 'Escape' && mast.classList.contains('expanded')) {
        showMenu(false);
        menu.focus();
    }
});
mast.addEventListener('focusout', event => {
    if (event.relatedTarget && !mast.contains(event.relatedTarget)) showMenu(false);
});

function updateNavigation() {
    mast.classList.toggle('scrolled', scrollY > 16);
    const line = mast.offsetHeight + 58;
    const bottom = innerHeight + scrollY >= document.documentElement.scrollHeight - 2;
    const current = bottom ? checkpoints.at(-1) :
        checkpoints.findLast(({section}) => section.getBoundingClientRect().top <= line);
    for (const item of checkpoints) {
        if (item === current) item.link.setAttribute('aria-current', 'location');
        else item.link.removeAttribute('aria-current');
    }
}
window.addEventListener('scroll', updateNavigation, {passive:true});
window.addEventListener('resize', updateNavigation);
window.addEventListener('pageshow', updateNavigation);
updateNavigation();

const theme = document.querySelector('.theme');
const root = document.documentElement;
theme.setAttribute('aria-pressed', String(root.dataset.theme === 'light'));
theme.addEventListener('click', () => {
    const light = root.dataset.theme !== 'light';
    root.dataset.theme = light ? 'light' : 'dark';
    theme.setAttribute('aria-pressed', String(light));
    try { localStorage.setItem('theme', root.dataset.theme); } catch {}
});

const projects = [...document.querySelectorAll('[data-field]')];
const filters = document.querySelectorAll('[data-filter]');
function filterBy(active) {
    for (const button of filters) button.setAttribute('aria-pressed', String(active === button));
    const field = active.dataset.filter;
    for (const project of projects) {
        project.hidden = field !== 'all' && !project.dataset.field.split(' ').includes(field);
    }
    const count = projects.filter(p => !p.hidden).length;
    document.querySelector('#count').textContent = count + ' projects shown';
    updateNavigation();
}
// Application links can open with the matching work already selected.
const focusKey = new URL(location.href).searchParams.get('focus');
filterBy([...filters].find(b => b.dataset.filter === focusKey) || filters[0]);
for (const button of filters) button.addEventListener('click', () => {
    filterBy(button);
    const url = new URL(location.href);
    if (button.dataset.filter === 'all') url.searchParams.delete('focus');
    else url.searchParams.set('focus',button.dataset.filter);
    history.replaceState(history.state,'',url);
});

// Film-connected peak height in µm, sampled directly from the impact case at α = 0.5.
const impact = [
    [0,0], [45,254], [105,327], [155,472], [195,521], [255,594], [335,763], [400,884]
];
function replay(viewer, signal) {
    const slider = viewer.querySelector('input');
    const button = viewer.querySelector('button');
    const startLabel = button.getAttribute('aria-label');
    const readings = viewer.querySelectorAll('output');
    const splash = viewer.dataset.replay === 'impact';
    let timer;
    function render() {
        const index = slider.valueAsNumber;
        if (splash) {
            const [time, height] = impact[index];
            const file = 'assets/impact/' + time + '.webp';
            const img = viewer.querySelector('img');
            img.src = file;
            img.alt = time === 0 ? 'Oil drop just above the film before contact.' :
                'Simulated oil film and splash at ' + time + ' microseconds.';
            viewer.querySelector('a').href = time === 335 ? 'assets/impact/splash.webp' : file;
            readings[0].textContent = time + ' µs';
            readings[1].textContent = height + ' µm';
            slider.setAttribute('aria-valuetext', time + ' microseconds, peak height ' + height + ' micrometers');
        } else {
            // Both strips start at frame 104 and advance three 12.5 µs writes per step.
            const time = (105 + index * 3) * 0.0125;
            for (const strip of viewer.querySelectorAll('.jet')) {
                strip.style.backgroundPositionY = index / Number(slider.max) * 100 + '%';
            }
            readings[0].textContent = time.toFixed(4).replace(/0$/, '') + ' ms';
            slider.setAttribute('aria-valuetext', readings[0].textContent);
        }
    }
    function pause() {
        clearInterval(timer);
        timer = null;
        button.setAttribute('aria-label', startLabel);
        button.querySelector('use').setAttribute('href','#i-play');
    }
    function play() {
        if (timer) return pause();
        if (slider.valueAsNumber >= Number(slider.max) - 1) slider.value = 0;
        button.setAttribute('aria-label', 'Pause playback');
        button.querySelector('use').setAttribute('href','#i-pause');
        render();
        timer = setInterval(() => {
            slider.stepUp();
            render();
            if (slider.value === slider.max) pause();
        }, splash ? 700 : 175);
    }
    button.addEventListener('click', play);
    slider.addEventListener('input', () => { pause(); render(); });
    signal.addEventListener('abort', pause, {once:true});
    render();
}

// A project is a shareable fragment. Its native dialog leaves the grid and focus in place.
const studies = new Map([...document.querySelectorAll('template[data-study]')].map(t => ['#'+t.dataset.study,t]));
const reader = document.querySelector('#reader');
const article = reader.querySelector('article');
const dismiss = document.querySelector('#dismiss');
const next = reader.querySelector('.next');
const copy = document.querySelector('#copy');
let controller, currentProject, copyTimeout;

const oldLinks = new Map([
    ['#bike','#translate-asl'], ['#ml','#bluebikes'], ['#llm','#markov'], ['#race','#math-enrollment']
]);
function renderRoute() {
    const fragment = location.hash.toLowerCase();
    const hash = oldLinks.get(fragment) || fragment;
    if (hash !== fragment) history.replaceState(history.state,'',hash);
    const study = studies.get(hash);
    if (!study && !currentProject) return;
    if (currentProject === hash && reader.open) return;
    controller?.abort();
    clearTimeout(copyTimeout);
    copy.querySelector('span').textContent = '';
    article.querySelectorAll('video').forEach(v => v.pause());
    if (!study) {
        currentProject = null;
        reader.close();
        article.replaceChildren();
        updateNavigation();
        return;
    }
    currentProject = hash;
    controller = new AbortController();
    const choices = projects.filter(p => !p.hidden || p.hash === hash);
    const following = choices[(choices.findIndex(p => p.hash === hash) + 1) % choices.length];
    next.href = following.hash;
    const label = document.createElement('div');
    const hint = document.createElement('span');
    hint.textContent = 'Next project';
    label.append(hint, studies.get(following.hash).content.querySelector('h2').textContent);
    next.replaceChildren(label,next.querySelector('svg'));
    document.querySelector('#org').textContent = study.dataset.org;
    article.replaceChildren(study.content.cloneNode(true));
    article.querySelector('h2').id = 'study-title';
    article.querySelectorAll('[data-replay]').forEach(el => replay(el,controller.signal));
    if (!reader.open) reader.showModal();
    reader.scrollTop = 0;
    dismiss.focus({preventScroll:true});
}
document.addEventListener('click', event => {
    const link = event.target.closest('a');
    if (!link || !studies.has(link.getAttribute('href')) || event.defaultPrevented ||
        event.button || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    if (reader.open) history.replaceState(history.state,'',link.hash);
    else history.pushState({fromGrid:true},'',link.hash);
    renderRoute();
});
function closeReader() {
    if (history.state?.fromGrid) history.back();
    else {
        history.replaceState(null,'','#projects');
        renderRoute();
        document.querySelector('#projects').scrollIntoView({behavior:'instant'});
        projects.find(p => !p.hidden)?.focus({preventScroll:true});
    }
}
reader.addEventListener('cancel', event => {event.preventDefault();closeReader();});
dismiss.addEventListener('click',closeReader);
reader.addEventListener('click', event => {
    if (event.target !== reader) return;
    const box = reader.getBoundingClientRect();
    if (event.clientX < box.left || event.clientX > box.right ||
        event.clientY < box.top || event.clientY > box.bottom) closeReader();
});
copy.addEventListener('click',async () => {
    const status = copy.querySelector('span');
    clearTimeout(copyTimeout);
    try {
        await navigator.clipboard.writeText(location.href);
        status.textContent = 'Copied';
    } catch {
        window.prompt('Copy project link',location.href);
    }
    copyTimeout = setTimeout(()=>{status.textContent = '';},1800);
});
window.addEventListener('hashchange',renderRoute);
window.addEventListener('popstate',renderRoute);
renderRoute();
