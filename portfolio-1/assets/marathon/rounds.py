"""Build the offline Boston solver replay from the animation exports.

Requires Shapely 2.1+ and pyproj. From the optimization project root run
python rounds.py animation/output/data/demo output/final-route-maps-2026-12-06/massgis-water.geojson rounds.html
"""
import argparse
import json
from pathlib import Path

from pyproj import Transformer
from shapely.geometry import LineString, box, shape
from shapely import transform


def path(points):
    """Quantize the projected coordinates and convert northings to SVG."""
    data = []
    for x, y in points:
        point = f"{round(x)},{-round(y)}"
        if not data or point != data[-1]:
            data.append(point)
    return 'M' + ' '.join(data) if len(data) > 1 else ''


def parts(geometry):
    if hasattr(geometry, 'geoms'):
        for child in geometry.geoms:
            yield from parts(child)
    elif not geometry.is_empty:
        yield geometry


def geography(network, hydro):
    # EPSG:32619 local coordinates in metres relative to the start.
    extent = box(-4050, -3300, 3950, 3150)
    streets = [[], []]
    for coordinates in network['streets']:
        road = LineString(coordinates)
        if not extent.intersects(road):
            continue
        for segment in parts(extent.intersection(road)):
            if segment.geom_type == 'LineString':
                streets[road.length > 95].append(path(segment.simplify(4).coords))

    ox, oy = network['origin']
    utm = Transformer.from_crs('EPSG:4326', network['crs'], always_xy=True)

    def project(lon, lat):
        x, y = utm.transform(lon, lat)
        return x - ox, y - oy

    water = []
    for feature in hydro['features']:
        polygon = transform(shape(feature['geometry']), project, interleaved=False)
        for region in parts(extent.intersection(polygon)):
            if region.geom_type == 'Polygon' and region.area > 400:
                area = region.simplify(5)
                for ring in [area.exterior, *area.interiors]:
                    water.append(path(ring.coords) + 'Z')
    return ''.join(water), ''.join(streets[0]), ''.join(streets[1])


def replay(trace):
    steps, rows = [], []
    for index, item in enumerate(trace['rounds']):
        components = item['components']
        attached, = [c for c in components if c['contains_start']]
        length = attached['length_m']
        n = len(components) - 1
        total = sum(c['length_m'] for c in components)
        layers = ['', '']
        for c in components:
            layers[c['contains_start']] += ''.join(path(coords) for coords in c['paths'])
        hidden = ' hidden' if index else ''
        steps.append(f'<g class="step{hidden}" data-m="{round(length)}" data-total="{round(total)}" data-count="{n}">'
                     f'<path class="off" d="{layers[0]}"/><path class="on" d="{layers[1]}"/></g>')
        rows.append(f'<button type="button" aria-label="Round {index+1}" aria-pressed="{str(index==0).lower()}">{index+1}</button>')
    return ''.join(steps), ''.join(rows)


PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Boston 5 km · Solver rounds</title>
<style>
:root {
  color-scheme: dark;
  --bg:#080d15; --ink:#f3f7fc; --dim:#a3b2c4; --edge:#27303e;
  --blue:#41e3ff; --orange:#ff965d;
  --mono:"SFMono-Regular",Consolas,"Liberation Mono",monospace;
  font:14px/1.35 -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;
  color:var(--ink); background:var(--bg);
}
*{box-sizing:border-box}
body,figure,h1,p{margin:0}
main{
  height:100vh; height:100dvh; display:grid;
  grid-template:"top top" 59px "map data" minmax(0,1fr) "credit credit" 31px / minmax(0,1fr) clamp(222px,25%,320px);
}
header,nav,footer,.key,.total{display:flex;align-items:center}
header{grid-area:top;justify-content:space-between;padding:0 clamp(12px,2.4vw,28px);border-bottom:1px solid var(--edge)}
h1{font-size:15px;font-weight:570;letter-spacing:-.025em}
h1 span{color:var(--dim);font-weight:450;margin-left:6px}
nav{gap:clamp(3px,.5vw,7px);color:var(--dim);font-size:13px}
nav span{margin-right:9px}
button{border:1px solid transparent;border-radius:5px;color:#c4d3e4;background:#101b29;min-width:0;width:40px;height:36px;font:14px var(--mono);cursor:pointer;touch-action:manipulation}
button:hover{background:#1f3146;color:white}
button[aria-pressed=true]{background:var(--blue);color:#071118;font-weight:650}
button:focus-visible,a:focus-visible{outline:2px solid white;outline-offset:2px}
figure{grid-area:map;min-width:0;min-height:0;position:relative;overflow:hidden;background:#09111c}
svg{position:absolute;inset:0;width:100%;height:100%}
svg path{vector-effect:non-scaling-stroke;fill:none;stroke-linejoin:round;stroke-linecap:round}
#water{fill-rule:evenodd;fill:#0d3052;stroke:#1d496d;stroke-width:.8}
#short{stroke:#25394f;stroke-width:.68}
#long{stroke:#344d68;stroke-width:1.13}
.close #short{stroke-width:1.1}
.close #long{stroke-width:1.6}
.labels{font:var(--font,96px) var(--mono);letter-spacing:.09em;fill:#adc1d9;paint-order:stroke;stroke:#09111c;stroke-linejoin:round;stroke-width:.31em;text-anchor:middle}
.river{stroke:#0d3052;fill:#a4c6e6;letter-spacing:.05em}
.hidden, .close .wide, svg:not(.close) .detail{display:none}
#steps path{stroke-width:3.4}
#steps .off{stroke:var(--orange);stroke-width:3.2}
#steps .on{stroke:var(--blue);stroke-width:4.2}
.close #steps .on{stroke-width:4.6}
#steps{filter:drop-shadow(0 0 3px #071322)}
#mark{fill:white;stroke:#07111c;stroke-width:2px;vector-effect:non-scaling-stroke}
#start{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;font-weight:600;letter-spacing:0;fill:white}
.scale{position:absolute;bottom:11px;left:13px;font:10px var(--mono);color:#c5d7ea;text-shadow:0 1px 3px black}
.scale:before{content:"";display:block;width:var(--scale,50px);border:solid 1px;border-top:none;height:4px;margin-bottom:3px}
aside{grid-area:data;display:grid;align-content:center;gap:clamp(13px,5vh,36px);padding:0 clamp(20px,2.5vw,36px);border-left:1px solid var(--edge);font-variant-numeric:tabular-nums}
#round{font:11px var(--mono);letter-spacing:.1em;color:#aac0d8;text-transform:uppercase}
.key{gap:8px;color:#c1cfdf;font-size:13px;white-space:nowrap}
.key:before{content:"";height:3px;width:16px;border-radius:3px;background:var(--color)}
.connected{--color:var(--blue)}
.detached{--color:var(--orange)}
.value{font-size:clamp(28px,3.5vw,43px);font-weight:500;letter-spacing:-.046em;line-height:1.14;margin-top:6px}
small{font:15px var(--mono);letter-spacing:0;color:var(--dim)}
.total{font-size:12px;color:#b5c6d8;justify-content:space-between;gap:5px}
.bar{height:5px;margin-top:9px;background:var(--orange);border-radius:3px;overflow:hidden}
#fill{height:100%;width:29.06%;background:var(--blue)}
footer{grid-area:credit;border-top:1px solid var(--edge);padding:0 20px;gap:6px;color:#93a5ba;font-size:11px}
a{color:inherit;text-underline-offset:2px}
@media(max-width:710px),(max-aspect-ratio:5/4){
  main{grid-template:"top" 54px "map" minmax(0,1fr) "data" auto "credit" 30px / minmax(0,1fr)}
  aside{grid-template-columns:1.15fr 1fr;gap:12px 8px;padding:13px clamp(12px,3.5vw,26px) 15px;border:0;border-top:1px solid var(--edge)}
  #round{display:none}
  .result{grid-column:1/-1}
  .bar{margin-top:5px;height:4px}
  .value{font-size:clamp(22px,6vw,29px);margin-top:4px}
  .key{font-size:clamp(11px,3vw,13px);gap:5px}
  .key:before{width:11px}
  .total{font-size:11px}
  footer{padding:0 5px;justify-content:center;font-size:clamp(9px,2.72vw,11px);gap:4px}
  .scale{bottom:7px;left:9px;font-size:9px}
  #short{stroke-width:.55}
  #long{stroke-width:.87}
  #steps .off{stroke-width:2.4}
  #steps .on{stroke-width:3}
  .close #steps .on{stroke-width:3.5}
}
@media(max-width:550px){
  h1{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)}
  header{padding:0 9px}
  nav{width:100%;gap:3px;font-size:12px}
  nav span{margin-right:3px}
  button{width:auto;flex:1;height:37px;font-size:13px;padding:0}
}
@media(max-width:340px){header{padding:0 5px}nav{font-size:11px}nav span{margin-right:1px}button{font-size:12px}aside{padding-inline:9px}.key{font-size:10.5px}.key:before{width:8px}footer{letter-spacing:-.12px}}
@media(max-height:400px){aside{gap:8px;padding-block:8px}.value{font-size:22px}}
@media(prefers-reduced-motion:no-preference){button{transition:background .15s,color .15s}#fill{transition:width .18s}}
</style>
</head>
<body>
<main>
<header>
<h1>Boston <span>5 km</span></h1>
<nav aria-label="Solver round"><span>Round</span>__BUTTONS__</nav>
</header>
<figure>
<svg role="img" aria-label="Boston street map showing the loop connected to the start in cyan and detached loops in orange." viewBox="-2420 -1850 4740 3830">
<path id="water" d="__WATER__"/>
<path id="short" d="__SHORT__"/>
<path id="long" d="__LONG__"/>
<g class="labels">
<g class="wide">
<text x="-1710" y="-1490">CAMBRIDGE</text>
<text x="-490" y="-798" class="river" transform="rotate(-16 -490 -798)">Charles River</text>
<text x="-1090" y="613">FENWAY</text>
<text x="880" y="-691">BOSTON</text>
<text x="120" y="976">SOUTH END</text>
</g>
<g class="detail">
<text x="-52" y="-193">BACK BAY</text>
<text x="705" y="-360">PUBLIC GARDEN</text>
<text x="120" y="862">SOUTH END</text>
</g>
</g>
<g id="steps">__ROUTES__</g>
<circle id="mark" cx="0" cy="0" r="43"/>
<text id="start" class="labels" x="0" y="-240">Start</text>
</svg>
<div class="scale">500 m</div>
</figure>
<aside aria-live="polite" aria-atomic="true">
<div id="round">Round 1 of 7</div>
<div class="connected"><p class="key">Connected to start</p><p class="value"><span id="length">1.403</span> <small>km</small></p></div>
<div class="detached"><p class="key">Detached loops</p><p class="value" id="count">23</p></div>
<div class="result">
<p class="total"><span>Total selected</span><span id="total">4.827 km</span></p>
<div class="bar" aria-hidden="true"><div id="fill"></div></div>
</div>
</aside>
<footer>
<a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener noreferrer">© OpenStreetMap contributors</a> ·
<a href="https://www.mass.gov/info-details/massgis-data-massdep-hydrography-125000" target="_blank" rel="noopener noreferrer">USGS / MassDEP / MassGIS</a>
</footer>
</main>
<script>
const map = document.querySelector('svg');
const steps = [...document.querySelectorAll('.step')];
const buttons = [...document.querySelectorAll('button')];
const byId = id => document.getElementById(id);
let current = 0;
function fit() {
  const close = current === steps.length - 1;
  const {width, height} = map.getBoundingClientRect();
  if (!width || !height) return;
  const [x,y,w,h] = close ? [625,402,1930,1680] : [-62,68,4730,3870];
  const unit = Math.max(w/width,h/height);
  const font = width < 380 ? 9 : width < 530 ? 10 : 11;
  map.classList.toggle('close',close);
  map.setAttribute('viewBox',[x-width*unit/2,y-height*unit/2,width*unit,height*unit].join(' '));
  map.style.setProperty('--font',font*unit+'px');
  byId('mark').setAttribute('r',(width < 370 ? 3.7 : 4.8)*unit);
  byId('start').setAttribute('x',unit*(close ? -6 : 0));
  byId('start').setAttribute('y',unit*(close ? (width < 440 ? 14 : 20) : -28));
  const distance = close ? 200 : 500;
  const scale = document.querySelector('.scale');
  scale.textContent = distance+' m';
  scale.style.setProperty('--scale',(distance/unit)+'px');
}
function select(index, focus=false) {
  current=index;
  buttons.forEach((b,i) => {
    b.setAttribute('aria-pressed',String(i===index));
    steps[i].classList.toggle('hidden',i!==index);
  });
  const {m,total,count} = steps[index].dataset;
  byId('round').textContent = 'Round '+(index+1)+' of '+steps.length;
  byId('length').textContent = (m/1000).toFixed(3);
  byId('count').textContent = count;
  byId('total').textContent = (total/1000).toFixed(3)+' km';
  byId('fill').style.width = (100*m/total)+'%';
  fit();
  if(focus) buttons[index].focus({preventScroll:true});
}
buttons.forEach((b,i) => b.addEventListener('click',() => select(i)));
document.addEventListener('keydown',event=>{
  if(event.altKey || event.ctrlKey || event.metaKey) return;
  const last = steps.length-1;
  const next = {ArrowLeft:Math.max(0,current-1),ArrowRight:Math.min(last,current+1),Home:0,End:last}[event.key];
  if(!Number.isInteger(next)) return;
  event.preventDefault();
  select(next,true);
});
new ResizeObserver(fit).observe(map);
select(0);
</script>
</body>
</html>
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('demo', type=Path)
    parser.add_argument('water', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    trace = json.loads((args.demo / 'boston_trace.json').read_text())
    network = json.loads((args.demo / 'boston_network.json').read_text())
    water, short, long = geography(network, json.loads(args.water.read_text()))
    routes, buttons = replay(trace)
    page = (PAGE.replace('__WATER__', water).replace('__SHORT__', short)
            .replace('__LONG__', long).replace('__ROUTES__', routes)
            .replace('__BUTTONS__', buttons))
    args.output.write_text(page, encoding='utf-8')


if __name__ == '__main__':
    main()
