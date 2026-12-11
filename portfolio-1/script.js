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
