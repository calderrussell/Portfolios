"""Render the blue Earth illustration with Python 3, NumPy, SciPy, and Pillow.
Run python3 globe.py to write globe.webp in this folder. No network required.

The land mask uses public-domain Natural Earth 1:110m country outlines from
pyogrio's naturalearth_lowres fixture, with the Americas subset rounded to
hundredths of a degree. Made with Natural Earth, naturalearthdata.com.
The city lights and orbital trajectories are illustrative.
"""
from pathlib import Path
import base64
import json
import zlib

import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter, map_coordinates

W, H = 3200, 1365
# The map is projected in the design's reference frame, then cropped to the
# hero. The Cambridge anchor is at 71.8% across and 46.2% down in the image.
L, T, U, V = 130, 40, 1310, 660
X, Y, R = 1804, 1846, 1822.65
lon0, lat0 = np.radians([-71.09, 42.36])
radians = np.pi / 180
k = np.array([L + U*.718 - X, T + V*.462 - Y])/R
k = np.r_[k, np.sqrt(1-np.dot(k,k))]
north = np.array([.34,-1,(k[1]-.34*k[0])/k[2]])
north /= np.linalg.norm(north)
east = np.cross(k,north)
axis = north*np.cos(lat0) + k*np.sin(lat0)
zero = k*np.cos(lat0) - north*np.sin(lat0)


def project(lon, lat):
    a, b = np.radians(lon)-lon0, np.radians(lat)
    coords = [np.cos(b)*(np.sin(a)*e+np.cos(a)*z) + np.sin(b)*p
              for e,z,p in zip(east,zero,axis)]
    return X+R*coords[0], Y+R*coords[1], coords[2]


def mask():
    im = Image.new('L', (7200,3600))
    painter = ImageDraw.Draw(im)
    def polygon(vs, val):
        painter.polygon([(int((180+x)*30),int((100-y)*30)) for x,y in vs],val)
    for ring in json.loads(zlib.decompress(base64.b64decode(COAST))):
        polygon(np.array(ring)/100,255)
    # A few hand-drawn Great Lakes silhouettes omitted from the source at
    # 1:110m, primarily for visual orientation near the Great Lakes.
    for ring in [
        [(-92.2,46.7),(-89.5,47.9),(-88.4,48.5),(-86.5,48.9),(-85,47.9),(-84.5,46.5),(-87.5,46.5),(-88,47.5),(-90,46.6)],
        [(-87.7,41.7),(-87.6,43.4),(-87,44.9),(-86.7,45.8),(-84.9,45.8),(-86.3,43.7),(-86.25,42.3),(-87.1,41.6)],
        [(-84.6,45.9),(-83.1,46.2),(-81,45.8),(-80,45),(-81,44.5),(-81.8,45.1),(-82.3,43.0),(-83,44),(-83.9,43.7),(-83.3,44.7),(-83.5,45.3)],
        [(-83.5,41.7),(-82.4,41.95),(-81.1,42.6),(-79.1,42.9),(-80.4,42),(-81.9,41.4)],
        [(-79.8,43.3),(-79.2,43.8),(-76.3,44.2),(-76.2,43.5),(-77.2,43.3),(-78.5,43.4)]
    ]: polygon(ring,0)
    return np.asarray(im)


def add_light(buf, strength, color):
    for i,value in enumerate(color):
        buf[:,:,i] += strength*value


def smooth(x):
    x=np.clip(x,0,1)
    return x*x*(3-2*x)


def render():
    rng = np.random.default_rng(127)
    world = mask()
    im = np.zeros((H,W,3),np.float32)+np.array([1,2,5],np.float32)
    x = np.linspace(L,L+U,W,dtype=np.float32)[None,:]
    y = np.linspace(T,T+V,H,dtype=np.float32)[:,None]
    dx,dy = (x-X)/R,(y-Y)/R
    rho = np.hypot(dx,dy)
    dist = R*(1-rho)
    space = dist<0
    dz = np.sqrt(np.maximum(0,1-rho*rho))
    def dot(a):
        return a[0]*dx+a[1]*dy+a[2]*dz
    lat = np.arcsin(np.clip(dot(axis),-1,1))/radians
    lon = (np.arctan2(dot(east),dot(zero))+lon0)/radians
    land = map_coordinates(world,[(100-lat)*30,(180+lon)*30],order=1).astype('f')/255
    land[space] = 0
    day = .55+.45*np.exp(-((x-1190)/435)**2)
    # A blue light field and latitude-corrected pinpoints of land.
    gain = day*(.42+.58*np.exp(-dist.clip(0)/320))
    add_light(im, gain*~space, (4,16,40))
    # Soft, cool radial light across the Atlantic.
    sea = np.exp(-((x-1320)/379)**2 - ((y-372)/217)**2)
    add_light(im,sea*~space,(2,9,19))
    add_light(im, gain*land, (4,20,47))
    # A staggered, constant-arc-length lattice, squeezed by foreshortening.
    spacing = .175
    row = np.rint(lat/spacing)
    pitch = 360/np.round(360/spacing*np.cos(row*spacing*radians))
    fx = np.abs((lon/pitch+.5*(row%2)+.5)%1-.5)
    fy = lat/spacing-row
    scatter = np.mod(np.sin(np.floor(lon/pitch+.5*(row%2)+.5)*36.255+row*11.379)*247.99,1)
    dotlight = np.exp(-28*(fx**2+fy**2)) * (.55 + .8*scatter)
    dotlight = dotlight*smooth((dist-1)/63) + .07*(1-smooth((dist-1)/63))
    add_light(im,gain*land*dotlight,(124,186,232))
    add_light(im,gain*np.maximum(0,gaussian_filter(land,1.6)-gaussian_filter(land,5)),(52,128,200))
    for v,count,power in [(lat,4,.66),(lon,5,.66)]:
        delta = (v+count*.5)%count-count*.5
        vy,vx = np.gradient(v)
        pix = np.abs(delta)/np.maximum(.001,np.hypot(vx,vy))
        add_light(im,gain*~space*power*np.exp(-pix**2/1.6),(35,81,130))
    # Small clusters of city lights with a few bright cores.
    lights = np.zeros((H,W),dtype='f')
    cities = [
        (-71.09,42.36,1.16),(-74,40.71,1.55),(-75.16,39.95,.92),(-77.04,38.9,1.1),
        (-71.41,41.82,.54),(-72.68,41.76,.6),(-72.92,41.31,.55),(-76.6,39.3,.77),
        (-73.75,42.65,.53),(-78.88,42.88,.68),(-79.38,43.65,.9),(-73.57,45.5,.81),
        (-75.7,45.42,.54),(-63.6,44.6,.47),(-71.2,46.8,.56),(-70.25,43.66,.42),
        (-80,40.44,.65),(-87.6,41.9,1),(-83.05,42.33,.73),(-81.69,41.5,.7),
        (-77.44,37.54,.67),(-76.28,36.85,.57),(-78.64,35.78,.66),(-80.84,35.23,.7),
        (-84.39,33.75,.92),(-81.66,30.33,.64),(-81.38,28.54,.68),(-80.2,25.76,.86)
    ]
    for lon_,lat_,power in cities:
        size = int(520*power)
        angle = rng.uniform(0,2*np.pi,size)
        extent = rng.exponential(.42*power,size)
        px,py,pz = project(lon_+extent*np.cos(angle),lat_+extent*np.sin(angle))
        ix,iy = ((px-L)*W/U).astype(int), ((py-T)*H/V).astype(int)
        ok = (pz>0)&(ix>=0)&(iy>=0)&(ix<W)&(iy<H)
        np.add.at(lights,(iy[ok],ix[ok]),rng.uniform(.09,.94,ok.sum()))
    glow = 5*gaussian_filter(lights,.78) + 1.6*gaussian_filter(lights,2.7) + 2.4*gaussian_filter(lights,12)
    add_light(im,np.tanh(glow*.71)*(.12+.88*land),(230,151,56))
    add_light(im,np.tanh(glow*.062),(134,111,70))
    for a,b,power in cities[:9]:
        gx,gy,gz=project(a,b)
        center=np.hypot(x-gx,y-gy)/power
        add_light(im,np.exp(-center/10),(73,33,10))
        add_light(im,np.exp(-center/1.8),(176,166,98))
    # Layered atmosphere. The long blue tail fades into sparse starlight.
    bright = (.85*day + .15) * (.65+.35*np.exp(-((x-1070)/240)**2))
    for w1,w2,color in [(66,94,(2,9,35)),(23,37,(3,32,97)),(6,9,(5,74,138)),
                        (1.85,2.6,(65,169,221)),(.55,.94,(180,210,255))]:
        add_light(im,bright*np.exp(-np.abs(dist)/np.where(space,w1,w2)),color)
    stars = np.zeros((H,W),dtype='f')
    n=1630
    stars[rng.integers(H,size=n),rng.integers(W,size=n)] = rng.uniform(.09,.93,n)**5
    add_light(im,(gaussian_filter(stars,.75)+1.3*gaussian_filter(stars,2.4))*space,(406,490,610))
    # Orbital arcs are drawn with an illuminated segment and a soft falloff.
    def arc(cx,cy,ra,rb,theta,peak,taper,strength,marker=None):
        dx,dy = x-cx,y-cy
        c,s = np.cos(theta),np.sin(theta)
        u,v = (c*dx+s*dy)/ra,(-s*dx+c*dy)/rb
        err = (np.hypot(u,v)-1)/np.hypot(u/ra,v/rb)
        window = np.exp(-((x-peak)/taper)**2)*strength*smooth((x-695)/175)
        stroke = np.exp(-(err/.5)**2)+.14*np.exp(-np.abs(err)/2.8)
        add_light(im,window*stroke,(142,208,255))
        if marker is not None:
            idx=np.argmin(np.abs(x-marker))
            ye=np.argmin(np.abs(err[:H//2,idx]))
            px=np.hypot(x-marker,y-y[ye,0])
            add_light(im,np.exp(-(px/2.25)**2)+.55*np.exp(-px/7),(190,224,255))
    arc(1235,402,620,318,-.13,947,252,.86,875)
    arc(1230,487,840,207,-.67,1294,354,.62)
    arc(1114,769,675,290,-.75,1290,333,.64,1285)
    bright = smooth((x-435)/310)*(.42+.58*smooth((704-y)/247))
    im = 1+(im-1)*(.06+.94*bright[:,:,None])
    return Image.fromarray(np.clip(im,0,255).astype('uint8')).resize((2560,1092),Image.Resampling.LANCZOS)


# Compressed ring coordinates, stored locally to make the image reproducible.
COAST = b"""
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
"""

if __name__ == '__main__':
    render().save(Path(__file__).with_suffix('.webp'),quality=91,method=6)
