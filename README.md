# Calder Russell’s engineering portfolio

Vercel serves the static files in [portfolio-1/](portfolio-1/) from the main branch at [calderrussell.me](https://calderrussell.me/). The site has a filterable project index, shareable case studies, experience and an about section.

From the repository root run the following command and open the [local preview](http://127.0.0.1:8000/).

```sh
python3 -m http.server 8000 --bind 127.0.0.1 --directory portfolio-1
```

See [the site notes](portfolio-1/README.md) for the filter URLs, media sources and editing details. Before publishing, check deep links, browser history, keyboard navigation, simulation playback, the Boston maps and the four linked PDFs on desktop and mobile. To test video chapter seeking, use a static server with HTTP byte range support.
