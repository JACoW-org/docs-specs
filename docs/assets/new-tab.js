// Links to other sites, and to files (PDF, Word, JSON, archives...), open in a new tab; new-tab.css
// marks them with an arrow. This replaces the mkdocs-open-in-new-tab plugin: Zensical runs no
// MkDocs plugins. document$ is the theme's page-load signal, so it also runs after instant loading.
const FILE = /\.(pdf|docx?|xlsx?|pptx?|json|zip|rar|7z|tar|gz|tgz|bz2|xz)$/i;

document$.subscribe(() => {
    for (const a of document.querySelectorAll("a[href]")) {
        if (a.host !== location.host || FILE.test(a.pathname)) {
            a.target = "_blank";
            a.rel = "noopener";
        }
    }
});
