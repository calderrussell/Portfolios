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
    if (document.body.classList.contains('reading')) {
        mast.classList.add('scrolled');
        for (const {link} of checkpoints) link.removeAttribute('aria-current');
        return;
    }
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
function restoreFilter() {
    const key = new URL(location.href).searchParams.get('focus');
    filterBy([...filters].find(b => b.dataset.filter === key) || filters[0]);
}
for (const button of filters) button.addEventListener('click', () => {
    filterBy(button);
    const url = new URL(location.href);
    const field = button.dataset.filter;
    if (field === 'all') url.searchParams.delete('focus');
    else url.searchParams.set('focus', field);
    history.replaceState(history.state, '', url);
    lastURL = location.href;
});

function initComparison(viewer, signal) {
    const slider = viewer.querySelector('input');
    const button = viewer.querySelector('.transport button');
    const output = viewer.querySelector('output');
    const strips = viewer.querySelectorAll('.jet');
    const zoom = viewer.querySelectorAll('[data-zoom]');
    let timer;
    function render() {
        // Frame 104 starts at 1.3125 ms. Each step advances three 12.5 µs writes.
        const index = slider.valueAsNumber;
        const time = (105 + index * 3) * 0.0125;
        for (const strip of strips) strip.style.backgroundPositionY = 100 * index / Number(slider.max) + '%';
        output.textContent = time.toFixed(4).replace(/0$/, '') + ' ms';
        slider.setAttribute('aria-valuetext', output.textContent);
    }
    function pause() {
        clearInterval(timer);
        timer = null;
        button.setAttribute('aria-label','Play both simulations');
        button.querySelector('use').setAttribute('href','#i-play');
    }
    button.addEventListener('click', () => {
        if (timer) return pause();
        if (slider.value === slider.max) slider.value = 0;
        button.setAttribute('aria-label','Pause both simulations');
        button.querySelector('use').setAttribute('href','#i-pause');
        render();
        timer = setInterval(() => {
            slider.stepUp();
            render();
            if (slider.value === slider.max) pause();
        }, 195);
    });
    slider.addEventListener('input', () => { pause(); render(); });
    signal.addEventListener('abort',pause,{once:true});
    const scale = choice => {
        for (const b of zoom) b.setAttribute('aria-pressed', String(b.dataset.zoom === choice));
        viewer.dataset.view = choice;
    };
    for (const b of zoom) b.addEventListener('click', () => scale(b.dataset.zoom));
    scale(innerWidth < 620 ? 'end' : 'full');
    render();
}

function initWalkthrough(figure) {
    const video = figure.querySelector('video');
    const chapters = [...figure.querySelectorAll('[data-seconds]')];
    const highlight = () => {
        const active = chapters.findLast(button => Number(button.dataset.seconds) <= video.currentTime);
        for (const button of chapters) {
            if (button === active) button.setAttribute('aria-current', 'time');
            else button.removeAttribute('aria-current');
        }
    };
    for (const button of chapters) {
        button.addEventListener('click', () => {
            video.currentTime = Number(button.dataset.seconds);
            video.play().catch(() => video.focus({preventScroll:true}));
        });
    }
    video.addEventListener('timeupdate', highlight);
    video.addEventListener('seeked', highlight);
}

function initTheory(panel) {
    const slider = panel.querySelector('input');
    const bars = panel.querySelectorAll('.estimate');
    // Eq. 22 coefficients for water and oil, in mm. This is a sensitivity study.
    function estimate() {
        const percent = slider.valueAsNumber / 10;
        const amplitude = percent.toFixed(1) + '%';
        panel.querySelector('#amplitude').textContent = amplitude;
        slider.setAttribute('aria-valuetext', amplitude);
        [1.940,12.966].forEach((coefficient,i) => {
            const length = coefficient * Math.log(100/percent);
            bars[i].querySelector('b').style.width = (length/90*100) + '%';
            bars[i].querySelector('output').textContent = length.toFixed(2) + ' mm';
        });
    }
    slider.addEventListener('input',estimate);
    estimate();
}

// A single document scrollbar serves the landing page and each fragment route.
const landing = document.querySelector('#landing');
const reader = document.querySelector('#reader');
const article = reader.querySelector('article');
const copy = reader.querySelector('#copy');
const next = reader.querySelector('.next');
const studies = new Map([...document.querySelectorAll('template[data-study]')].map(t => ['#'+t.dataset.study,t]));
const aliases = new Map([
    ['#bike','#translate-asl'], ['#ml','#bluebikes'], ['#llm','#markov'], ['#race','#math-enrollment']
]);
const mainTitle = document.title;
let controller, copyTimeout, lastURL, saveTimer;
history.scrollRestoration = 'manual';

function savePosition(trigger = document.activeElement) {
    if (location.href !== lastURL) return;
    const anchor = trigger.closest('[data-field],.position a');
    history.replaceState({...history.state, y:scrollY, origin:anchor?.hash, experience:!!anchor?.closest('.position')},'');
}
window.addEventListener('scroll', () => {
    clearTimeout(saveTimer);
    saveTimer = setTimeout(savePosition,120);
},{passive:true});
window.addEventListener('pagehide',() => savePosition());

function loadProject(study, hash) {
    controller = new AbortController();
    const org = document.createElement('p');
    org.className = 'eyebrow';
    org.textContent = study.dataset.org;
    article.replaceChildren(org,study.content.cloneNode(true));
    const title = article.querySelector('h1');
    title.id = 'study-title';
    title.tabIndex = -1;
    document.title = title.textContent + ' — Calder Russell';
    const comparison = article.querySelector('[data-replay]');
    if (comparison) initComparison(comparison,controller.signal);
    const theory = article.querySelector('.theory');
    if (theory) initTheory(theory);
    const film = article.querySelector('.walkthrough');
    if (film) initWalkthrough(film);
    const choices = projects.filter(p => !p.hidden || p.hash === hash);
    const index = choices.findIndex(p => p.hash === hash);
    const following = choices[(index+1)%choices.length];
    next.href = following.hash;
    const label = document.createElement('div');
    const hint = document.createElement('span');
    hint.textContent = 'Next project';
    label.append(hint,studies.get(following.hash).content.querySelector('h1').textContent);
    next.replaceChildren(label,next.querySelector('svg'));
    return title;
}

function route({restore=false,initial=false}={}) {
    clearTimeout(saveTimer);
    clearTimeout(copyTimeout);
    controller?.abort();
    showMenu(false);
    for (const note of document.querySelectorAll('.cover-note[open],.art-note[open]')) note.open=false;
    const fragment = location.hash.toLowerCase();
    const hash = aliases.get(fragment) || fragment;
    if (hash !== fragment) history.replaceState(history.state,'',hash);
    lastURL = location.href;
    const study = studies.get(hash);
    const state = history.state || {};
    const wasReading = !reader.hidden;
    landing.hidden = !!study;
    reader.hidden = !study;
    document.body.classList.toggle('reading',!!study);
    const skip = document.querySelector('.skip');
    skip.href = study ? '#study-title' : '#projects';
    skip.textContent = study ? 'Skip to project' : 'Skip to projects';
    restoreFilter();
    copy.querySelector('span').textContent = 'Copy link';
    article.replaceChildren();
    let target;
    if (study) {
        target = loadProject(study,hash);
    } else {
        document.title = mainTitle;
        target = checkpoints.find(c => c.link.hash === hash)?.section || document.body;
    }
    const prior = restore && Number.isFinite(state.y);
    if (prior) {
        window.scrollTo({top:state.y,behavior:'instant'});
        if (!study && state.origin) {
            const collection = state.experience ? document.querySelectorAll('.position a') : projects;
            const opener = [...collection].find(item=>item.hash===state.origin && !item.hidden);
            if (opener) target = opener;
        }
    } else if (study || target === document.body) {
        window.scrollTo({top:0,behavior:'instant'});
    } else {
        target.scrollIntoView({behavior:wasReading || initial || restore ? 'instant':'auto'});
    }
    if (!initial && target !== document.body) {
        if (!target.matches('a')) target.tabIndex = -1;
        target.focus({preventScroll:true});
    }
    updateNavigation();
}

document.addEventListener('click', event => {
    const link = event.target.closest('a');
    if (!link || event.defaultPrevented || event.button || event.metaKey ||
        event.ctrlKey || event.shiftKey || event.altKey || !link.getAttribute('href')?.startsWith('#')) return;
    if (!reader.hidden && link.closest('footer') && link.hash === '#home') {
        event.preventDefault();
        window.scrollTo({top:0});
        article.querySelector('h1').focus({preventScroll:true});
        return;
    }
    if (link.hash === '#study-title') {
        event.preventDefault();
        article.querySelector('h1')?.focus();
        return;
    }
    if (!studies.has(link.hash) && !checkpoints.some(c => c.link.hash === link.hash)) return;
    event.preventDefault();
    if (link.classList.contains('return') && history.state?.fromLanding && history.length > 1) {
        history.back();
        return;
    }
    savePosition(link);
    if (location.hash !== link.hash) {
        history.pushState({fromLanding:link.hasAttribute("data-field") && studies.has(link.hash)},'',link.hash);
    }
    route();
});
window.addEventListener('popstate',()=>route({restore:true}));
window.addEventListener('hashchange',()=>{if(location.href !== lastURL) route();});
document.addEventListener('keydown',event=>{
    if (event.key==='Escape' && event.target.closest('.making')) {
        const note=event.target.closest('.making');
        note.open=false;
        note.querySelector('summary').focus();
    }
});
document.addEventListener('click', event => {
    for (const note of document.querySelectorAll('.cover-note[open],.art-note[open]')) {
        if (!note.contains(event.target)) note.open=false;
    }
});
copy.addEventListener('click', async () => {
    const status = copy.querySelector('span');
    clearTimeout(copyTimeout);
    try {
        await navigator.clipboard.writeText(location.href);
        status.textContent = 'Copied';
    } catch {
        window.prompt('Copy project link',location.href);
    }
    copyTimeout = setTimeout(()=>{status.textContent='Copy link';},1800);
});
route({initial:true,restore:true});
