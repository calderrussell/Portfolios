# Calder Russell’s engineering portfolio

The public site is at [calderrussell.me](https://calderrussell.me/). The Vercel deployment serves the static files in `portfolio-1/` from `main`.

The homepage and current projects are in `portfolio-1/index.html`. Use the page checkpoints to navigate to each project. Older projects in `portfolio-1/content/projects/` remain available through their original fragment links.

## Local preview

From the repository root, run:

```sh
python3 -m http.server 8000 --bind 127.0.0.1 --directory portfolio-1
```

Open [the local preview](http://127.0.0.1:8000/). No build step is required.
