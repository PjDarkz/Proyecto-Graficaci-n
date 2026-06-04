import pygame, math, random, ctypes
from pygame.locals import *
from OpenGL.GL  import *
from OpenGL.GLU import *


pygame.init()
W, H = 1280, 720
pygame.display.set_mode((W, H), DOUBLEBUF | OPENGL)
pygame.display.set_caption("Katana vs Maniquí de Madera")

glMatrixMode(GL_PROJECTION); glLoadIdentity()
gluPerspective(50, W / H, 0.1, 200)
glMatrixMode(GL_MODELVIEW);  glLoadIdentity()

FLOOR_Y = -4.0


cam_shake_x = 0.0
cam_shake_y = 0.0
cam_shake_vx = 0.0
cam_shake_vy = 0.0

def set_camera():
    glLoadIdentity()
    gluLookAt(
        cam_shake_x,        3.5 + cam_shake_y, -22,
        cam_shake_x * 0.2,  1.0,                0,
        0, 1, 0
    )


glEnable(GL_DEPTH_TEST); glDepthFunc(GL_LEQUAL)
glEnable(GL_LIGHTING)
glEnable(GL_COLOR_MATERIAL)
glColorMaterial(GL_FRONT_AND_BACK, GL_AMBIENT_AND_DIFFUSE)
glShadeModel(GL_SMOOTH)
glEnable(GL_NORMALIZE)
glEnable(GL_BLEND); glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
glEnable(GL_FOG)
glFogi(GL_FOG_MODE, GL_EXP2)
glFogfv(GL_FOG_COLOR, (0.04, 0.04, 0.06, 1))
glFogf(GL_FOG_DENSITY, 0.022)


glEnable(GL_LIGHT0)
glLightfv(GL_LIGHT0, GL_POSITION, ( 10, 18, 8, 1))
glLightfv(GL_LIGHT0, GL_DIFFUSE,  (1.00, 0.92, 0.78, 1))
glLightfv(GL_LIGHT0, GL_SPECULAR, (1.00, 0.96, 0.85, 1))
glLightfv(GL_LIGHT0, GL_AMBIENT,  (0.04, 0.03, 0.02, 1))


glEnable(GL_LIGHT1)
glLightfv(GL_LIGHT1, GL_POSITION, (-12, 6, -5, 1))
glLightfv(GL_LIGHT1, GL_DIFFUSE,  (0.12, 0.18, 0.30, 1))
glLightfv(GL_LIGHT1, GL_SPECULAR, (0.00, 0.00, 0.00, 1))
glLightfv(GL_LIGHT1, GL_AMBIENT,  (0.00, 0.00, 0.00, 1))


glEnable(GL_LIGHT2)
glLightfv(GL_LIGHT2, GL_DIFFUSE,  (0, 0, 0, 1))   
glLightfv(GL_LIGHT2, GL_SPECULAR, (0, 0, 0, 1))
glLightf(GL_LIGHT2, GL_CONSTANT_ATTENUATION,  0.0)
glLightf(GL_LIGHT2, GL_LINEAR_ATTENUATION,    0.18)
glLightf(GL_LIGHT2, GL_QUADRATIC_ATTENUATION, 0.05)

glLightModelfv(GL_LIGHT_MODEL_AMBIENT, (0.04, 0.04, 0.06, 1))

impact_flash = 0.0   



_BOX_FACES = [
    ((0,0,1), [(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]),
    ((0,0,-1),[(-1,-1,-1),(-1,1,-1),(1,1,-1),(1,-1,-1)]),
    ((1,0,0), [(1,-1,-1),(1,1,-1),(1,1,1),(1,-1,1)]),
    ((-1,0,0),[(-1,-1,-1),(-1,-1,1),(-1,1,1),(-1,1,-1)]),
    ((0,1,0), [(-1,1,-1),(-1,1,1),(1,1,1),(1,1,-1)]),
    ((0,-1,0),[(-1,-1,-1),(1,-1,-1),(1,-1,1),(-1,-1,1)])
]

def mat(spec=(0.2,0.2,0.2,1), shin=30):
    glMaterialfv(GL_FRONT_AND_BACK, GL_SPECULAR, spec)
    glMaterialf (GL_FRONT_AND_BACK, GL_SHININESS, shin)

def box(x,y,z, sx,sy,sz, col, spec=(0.2,0.2,0.2,1), shin=30):
    mat(spec, shin)
    glPushMatrix()
    glTranslatef(x,y,z); glScalef(sx,sy,sz)
    glColor3fv(col)
    glBegin(GL_QUADS)
    for n,vs in _BOX_FACES:
        glNormal3fv(n)
        for v in vs: glVertex3fv(v)
    glEnd()
    glPopMatrix()

def cyl(x,y,z, r,h, col, segs=14, spec=(0.2,0.2,0.2,1), shin=25):
    mat(spec, shin)
    glPushMatrix(); glTranslatef(x,y,z); glColor3fv(col)
    glBegin(GL_QUAD_STRIP)
    for i in range(segs+1):
        a = 2*math.pi*i/segs
        ca,sa = math.cos(a)*r, math.sin(a)*r
        glNormal3f(math.cos(a),0,math.sin(a))
        glVertex3f(ca,-h,sa); glVertex3f(ca,h,sa)
    glEnd()
    for sign,norm in ((1,(0,1,0)),(-1,(0,-1,0))):
        glBegin(GL_TRIANGLE_FAN)
        glNormal3fv(norm); glVertex3f(0,sign*h,0)
        for i in range(segs+1):
            a = sign*2*math.pi*i/segs
            glVertex3f(math.cos(a)*r, sign*h, math.sin(a)*r)
        glEnd()
    glPopMatrix()

def sph(x,y,z, r, col, stk=10, slc=13, spec=(0.25,0.25,0.25,1), shin=45):
    mat(spec, shin)
    glPushMatrix(); glTranslatef(x,y,z); glColor3fv(col)
    for i in range(stk):
        la0 = math.pi*(-0.5 +  i   /stk)
        la1 = math.pi*(-0.5 + (i+1)/stk)
        z0,zr0 = math.sin(la0),math.cos(la0)
        z1,zr1 = math.sin(la1),math.cos(la1)
        glBegin(GL_QUAD_STRIP)
        for j in range(slc+1):
            lng = 2*math.pi*j/slc
            cx,cy = math.cos(lng),math.sin(lng)
            glNormal3f(cx*zr0,cy*zr0,z0); glVertex3f(r*cx*zr0,r*cy*zr0,r*z0)
            glNormal3f(cx*zr1,cy*zr1,z1); glVertex3f(r*cx*zr1,r*cy*zr1,r*z1)
        glEnd()
    glPopMatrix()


WD  = (0.42, 0.24, 0.09)   
WM  = (0.58, 0.36, 0.16)   
WL  = (0.70, 0.48, 0.24)   
WS  = (0.14, 0.09, 0.04, 1)

def wood_box(x,y,z,sx,sy,sz):
    box(x,y,z,sx,sy,sz,WM,spec=WS,shin=10)
    box(x,y,z,sx-0.018,sy,sz-0.018,WD,spec=WS,shin=7)
    box(x,y,z,sx*0.52,sy,sz*0.52,WL,spec=(0.18,0.12,0.05,1),shin=14)

def wood_cyl(x,y,z,r,h,segs=14):
    cyl(x,y,z,r,h,WM,segs,spec=WS,shin=10)

def wood_sph(x,y,z,r,stk=10,slc=12):
    sph(x,y,z,r,WL,stk,slc,spec=(0.18,0.12,0.05,1),shin=18)



SHADOW_LIGHT = (10.0, 18.0, 8.0)

def shadow_matrix(lx,ly,lz, py):
    
    d = ly - py
    m = [
        d-lx*0,  -lx*1,   0,  0,    
         0,       d,       0, -1,
         0,       0,       d,  0,
        lx*py/d, ly*py/d, 0,  0
    ]
    
    lx,ly,lz = SHADOW_LIGHT
    fy = FLOOR_Y + 0.02
    d = ly - fy
    return (ctypes.c_float*16)(
         d,     0,    0,  0,
        -lx,    0,  -lz,  -1,
         0,     0,    d,   0,
        lx*fy, ly*fy, lz*fy, ly
    )

def push_shadow_state():
    glDisable(GL_LIGHTING)
    glDisable(GL_TEXTURE_2D)
    glEnable(GL_STENCIL_TEST)
    glStencilFunc(GL_EQUAL, 0, 0xFF)
    glStencilOp(GL_KEEP, GL_KEEP, GL_INCR)
    glColor4f(0,0,0,0.38)

def pop_shadow_state():
    glDisable(GL_STENCIL_TEST)
    glEnable(GL_LIGHTING)

def draw_scene_as_shadow(angle, knock_x, knock_y, tilt, body_sway, arm_swing):
    """Dibuja todo con la matrix de sombra activa."""
    glPushMatrix()
    sm = shadow_matrix(*SHADOW_LIGHT, FLOOR_Y + 0.02)
    glMultMatrixf(sm)
    
    glPushMatrix()
    glRotatef(angle,0,0,1)
    _katana_geometry()
    glPopMatrix()
    
    _mannequin_geometry(knock_x, knock_y, tilt, body_sway, arm_swing)
    glPopMatrix()


def _mannequin_geometry(ox, oy, tilt_deg, body_sway, arm_swing):
    glPushMatrix()
    glTranslatef(6.0+ox, 0.0+oy, 0)

    
    glPushMatrix()
    glRotatef(tilt_deg,0,0,1)
    glRotatef(body_sway*2,1,0,0)

    wood_box(0,-0.50,0, 0.72,0.42,0.42)
    wood_box(0, 0.30,0, 0.62,0.52,0.40)
    wood_box(0, 1.10,0, 0.78,0.58,0.44)
    wood_box(0, 1.65,0, 1.12,0.23,0.40)
    wood_cyl(0, 2.06,0, 0.145,0.23)
    wood_sph(0, 2.66,0, 0.40)
    
    box( 0.13,2.73,-0.37, 0.065,0.065,0.04, WD)
    box(-0.13,2.73,-0.37, 0.065,0.065,0.04, WD)
    box( 0.00,2.52,-0.38, 0.13, 0.030,0.04, WD)
    
    box( 0.00,2.62,-0.40, 0.04, 0.04, 0.04, WM)

    
    glPushMatrix()
    glTranslatef(-0.92,1.56,0)
    glRotatef(-22+arm_swing*16,0,0,1)
    wood_cyl(0,-0.56,0, 0.145,0.56)
    wood_sph(0,-1.12,0, 0.155)
    glTranslatef(0,-1.12,0)
    glRotatef(-16,0,0,1)
    wood_cyl(0,-0.46,0, 0.115,0.46)
    wood_box(0,-1.02,0, 0.145,0.19,0.105)
    glPopMatrix()

    
    glPushMatrix()
    glTranslatef(0.92,1.56,0)
    glRotatef(22-arm_swing*16,0,0,1)
    wood_cyl(0,-0.56,0, 0.145,0.56)
    wood_sph(0,-1.12,0, 0.155)
    glTranslatef(0,-1.12,0)
    glRotatef(16,0,0,1)
    wood_cyl(0,-0.46,0, 0.115,0.46)
    wood_box(0,-1.02,0, 0.145,0.19,0.105)
    glPopMatrix()
    glPopMatrix()  

    
    glPushMatrix()
    glTranslatef(-0.33,-0.86,0)
    glRotatef(tilt_deg*0.28,0,0,1)
    wood_cyl(0,-0.66,0, 0.185,0.66)
    wood_sph(0,-1.32,0, 0.20)
    glTranslatef(0,-1.32,0)
    wood_cyl(0,-0.56,0, 0.155,0.56)
    wood_box(0,-1.24,0.09, 0.185,0.125,0.30)
    glPopMatrix()

    
    glPushMatrix()
    glTranslatef(0.33,-0.86,0)
    glRotatef(tilt_deg*0.28,0,0,1)
    wood_cyl(0,-0.66,0, 0.185,0.66)
    wood_sph(0,-1.32,0, 0.20)
    glTranslatef(0,-1.32,0)
    wood_cyl(0,-0.56,0, 0.155,0.56)
    wood_box(0,-1.24,0.09, 0.185,0.125,0.30)
    glPopMatrix()

    glPopMatrix()

def draw_mannequin(ox, oy, tilt_deg, body_sway, arm_swing):
    _mannequin_geometry(ox, oy, tilt_deg, body_sway, arm_swing)


BLADE_COL  = (0.87, 0.90, 0.96)
BLADE_SPEC = (1.0, 1.0, 1.0, 1)
EDGE_COL   = (0.96, 0.97, 1.00)
SPINE_COL  = (0.72, 0.75, 0.80)
GOLD_COL   = (0.84, 0.70, 0.22)
GOLD_SPEC  = (1.0, 0.90, 0.40, 1)
WRAP_COL   = (0.52, 0.33, 0.09)

def _katana_geometry():
    
    box(0, 2.8,0,  0.052, 3.6, 0.022, BLADE_COL, spec=BLADE_SPEC, shin=128)
    
    box(0.025,2.8,0, 0.010, 3.6, 0.014, EDGE_COL,  spec=BLADE_SPEC, shin=128)
    
    box(-0.035,2.8,0,0.014, 3.6, 0.018, SPINE_COL, spec=(0.6,0.6,0.7,1), shin=60)
    
    box(0.008,5.78,0,0.032, 0.42,0.016, EDGE_COL,  spec=BLADE_SPEC, shin=128)
    
    box(0.010,6.15,0,0.020, 0.22,0.012,(0.94,0.95,0.98),spec=BLADE_SPEC,shin=128)

    
    box(0,0.28,0,  0.56,0.065,0.155, GOLD_COL, spec=GOLD_SPEC, shin=90)
    box(0,0.28,0,  0.44,0.108,0.110, (0.72,0.58,0.16), spec=GOLD_SPEC, shin=70)
    cyl(0,0.28,0,  0.105,0.078,(0.92,0.78,0.26),segs=20,spec=GOLD_SPEC,shin=100)
    cyl(0,0.28,0,  0.055,0.090,(0.60,0.45,0.10),segs=20,spec=GOLD_SPEC,shin=60)

    
    box(0,-1.02,0, 0.148,1.18,0.148,(0.07,0.07,0.08),spec=(0.06,0.05,0.04,1),shin=8)
    
    for i in range(7):
        yy = -1.70 + i*0.29
        box(0,yy,0, 0.160,0.055,0.160, WRAP_COL,spec=(0.08,0.05,0.02,1),shin=6)
    
    box(0,-0.15,0,0.172,0.06,0.172,(0.20,0.20,0.22),spec=(0.4,0.4,0.4,1),shin=50)
    
    box(0,-2.24,0,0.185,0.115,0.185,(0.14,0.14,0.16),spec=(0.5,0.5,0.5,1),shin=60)
    cyl(0,-2.24,0,0.095,0.108,(0.18,0.18,0.20),segs=12,spec=(0.5,0.5,0.5,1),shin=60)

def draw_katana(angle, trail_vel):
    glPushMatrix()
    glRotatef(angle,0,0,1)
    _katana_geometry()
    glPopMatrix()


    spd = abs(trail_vel)
    if spd > 0.8:
        glDisable(GL_LIGHTING)
        glDisable(GL_DEPTH_TEST)
        sign = 1 if trail_vel >= 0 else -1
        for i in range(1, 7):
            a_off = sign * i * 4.5
            fade  = (1 - i/7) * min(0.32, spd * 0.15)
            glPushMatrix()
            glRotatef(angle + a_off, 0,0,1)
            glColor4f(0.78, 0.88, 1.0, fade)
            glBegin(GL_TRIANGLE_STRIP)
            
            for t in range(11):
                f   = t/10
                w   = 0.06 * (1-f*0.5) * (1-i/8)
                yp  = f * 6.5
                glVertex3f(-w, yp, 0.005)
                glVertex3f( w, yp, 0.005)
            glEnd()
            glPopMatrix()
        glEnable(GL_DEPTH_TEST)
        glEnable(GL_LIGHTING)


class Spark:
    __slots__ = ('x','y','z','vx','vy','vz','life','maxlife','size','col','rot','rv')
    def __init__(self,x,y,z, style='wood'):
        self.x,self.y,self.z = x,y,z
        spd = random.uniform(0.05, 0.32)
        ang = random.uniform(0, 2*math.pi)
        elv = random.uniform(0.0, 0.38)
        self.vx = math.cos(ang)*spd*math.cos(elv)
        self.vy = math.sin(elv)*spd + random.uniform(0.02,0.18)
        self.vz = math.sin(ang)*spd*math.cos(elv)*0.5
        self.maxlife = random.uniform(0.55,1.10)
        self.life    = self.maxlife
        self.size    = random.uniform(0.04, 0.18)
        self.rot     = random.uniform(0,360)
        self.rv      = random.uniform(-8,8)
        if style=='wood':
            c = random.uniform(0.42,0.70)
            self.col = (c*0.88, c*0.56, c*0.24)
        else: 
            self.col = (1.0, random.uniform(0.7,1.0), random.uniform(0.3,0.6))
            self.size *= 0.4

    def update(self, dt):
        self.vy  -= 0.015*dt*60
        self.x   += self.vx*dt*60
        self.y   += self.vy*dt*60
        self.z   += self.vz*dt*60
        self.vx  *= 0.975
        self.vz  *= 0.975
        self.rot += self.rv*dt*60
        self.life -= 0.016*dt*60
        if self.y < FLOOR_Y + 0.06:
            self.y  = FLOOR_Y + 0.06
            self.vy = abs(self.vy)*0.28
            self.vx *= 0.7; self.vz *= 0.7
        return self.life > 0

particles = []

def spawn_hit(x,y,z):
    for _ in range(38): particles.append(Spark(x,y,z,'wood'))
    for _ in range(10): particles.append(Spark(x,y,z,'spark'))

def draw_particles():
    if not particles: return
    glDisable(GL_LIGHTING)
    glDisable(GL_DEPTH_TEST)
    for p in particles:
        a  = min(1.0, p.life/p.maxlife * 1.8)
        s  = p.size * (p.life/p.maxlife)
        glColor4f(*p.col, a)
        glPushMatrix()
        glTranslatef(p.x, p.y, p.z)
        
        m = glGetFloatv(GL_MODELVIEW_MATRIX)
        m[0][0]=1; m[0][1]=0; m[0][2]=0
        m[1][0]=0; m[1][1]=1; m[1][2]=0
        m[2][0]=0; m[2][1]=0; m[2][2]=1
        glLoadMatrixf(m)
        glTranslatef(p.x, p.y, p.z)
        glRotatef(p.rot,0,0,1)
        glBegin(GL_QUADS)
        glVertex3f(-s,-s,0); glVertex3f(s,-s,0)
        glVertex3f(s, s,0); glVertex3f(-s,s,0)
        glEnd()
        glPopMatrix()
    glEnable(GL_DEPTH_TEST)
    glEnable(GL_LIGHTING)


def draw_floor():
    glEnable(GL_LIGHTING)
    mat(spec=(0.06,0.04,0.02,1), shin=8)

    PLANK_W = 1.8
    for i in range(-16,17):
        x0 = i*PLANK_W
        shade = 0.12 + (i%3)*0.015 + random.uniform(-0.003,0.003)*0  
        base = 0.14 + abs(i%5)*0.012
        col = (base*1.05, base*0.68, base*0.30)
        glColor3fv(col)
        glBegin(GL_QUADS)
        glNormal3f(0,1,0)
        glVertex3f(x0,           FLOOR_Y, -40)
        glVertex3f(x0+PLANK_W-0.04, FLOOR_Y, -40)
        glVertex3f(x0+PLANK_W-0.04, FLOOR_Y,  40)
        glVertex3f(x0,           FLOOR_Y,  40)
        glEnd()
        
        glColor3f(base*0.72, base*0.46, base*0.20)
        glBegin(GL_QUADS)
        glNormal3f(0,1,0)
        glVertex3f(x0+PLANK_W-0.04,FLOOR_Y,-40)
        glVertex3f(x0+PLANK_W,     FLOOR_Y,-40)
        glVertex3f(x0+PLANK_W,     FLOOR_Y, 40)
        glVertex3f(x0+PLANK_W-0.04,FLOOR_Y, 40)
        glEnd()

    
    glDisable(GL_LIGHTING)
    glColor4f(0.06,0.04,0.02,0.9)
    glBegin(GL_LINES)
    for i in range(-16,17):
        x = i*PLANK_W
        glVertex3f(x,FLOOR_Y+0.002,-40); glVertex3f(x,FLOOR_Y+0.002,40)
    glEnd()
    glEnable(GL_LIGHTING)


def draw_dojo_walls():
    glEnable(GL_LIGHTING)
    mat(spec=(0.04,0.04,0.04,1), shin=5)
    
    glColor3f(0.16,0.13,0.10)
    glBegin(GL_QUADS)
    glNormal3f(0,0,1)
    glVertex3f(-40,FLOOR_Y, 18); glVertex3f(40,FLOOR_Y, 18)
    glVertex3f(40, 22,      18); glVertex3f(-40,22,      18)
    glEnd()
    
    glColor3f(0.10,0.09,0.07)
    for i in range(-20,21,3):
        glBegin(GL_QUADS)
        glNormal3f(0,0,1)
        glVertex3f(i,    FLOOR_Y,17.9); glVertex3f(i+0.18,FLOOR_Y,17.9)
        glVertex3f(i+0.18,22,   17.9); glVertex3f(i,     22,      17.9)
        glEnd()
    
    glColor3f(0.13,0.10,0.08)
    glBegin(GL_QUADS)
    glNormal3f(1,0,0)
    glVertex3f(-38,FLOOR_Y,-40); glVertex3f(-38,FLOOR_Y,18)
    glVertex3f(-38,22,     18);  glVertex3f(-38,22,     -40)
    glEnd()
    
    glBegin(GL_QUADS)
    glNormal3f(-1,0,0)
    glVertex3f(38,FLOOR_Y,18); glVertex3f(38,FLOOR_Y,-40)
    glVertex3f(38,22,    -40); glVertex3f(38,22,      18)
    glEnd()
    
    glColor3f(0.10,0.08,0.06)
    glBegin(GL_QUADS)
    glNormal3f(0,-1,0)
    glVertex3f(-40,14,-40); glVertex3f(40,14,-40)
    glVertex3f(40, 14, 18); glVertex3f(-40,14,18)
    glEnd()


flash_overlay = 0.0   

def update_impact_light(ix, iy, iz, strength):
    glLightfv(GL_LIGHT2, GL_POSITION, (ix,iy,iz,1))
    glLightfv(GL_LIGHT2, GL_DIFFUSE,  (strength*1.2, strength*0.7, strength*0.15, 1))
    glLightfv(GL_LIGHT2, GL_SPECULAR, (strength*1.0, strength*0.5, strength*0.05, 1))

def draw_flash_overlay(alpha):
    if alpha < 0.005: return
    glDisable(GL_LIGHTING)
    glDisable(GL_DEPTH_TEST)
    glMatrixMode(GL_PROJECTION); glPushMatrix(); glLoadIdentity()
    glOrtho(0,1,0,1,-1,1)
    glMatrixMode(GL_MODELVIEW);  glPushMatrix(); glLoadIdentity()
    glColor4f(1.0,0.82,0.40, alpha)
    glBegin(GL_QUADS)
    glVertex2f(0,0); glVertex2f(1,0)
    glVertex2f(1,1); glVertex2f(0,1)
    glEnd()
    glMatrixMode(GL_PROJECTION); glPopMatrix()
    glMatrixMode(GL_MODELVIEW);  glPopMatrix()
    glEnable(GL_DEPTH_TEST)
    glEnable(GL_LIGHTING)


try:
    pygame.display.gl_set_attribute(pygame.GL_STENCIL_SIZE, 8)
except:
    pass

USE_STENCIL = False 

def draw_shadow_blobs(angle, knock_x, knock_y, tilt, body_sway, arm_swing):
    
    glDisable(GL_LIGHTING)
    glDisable(GL_DEPTH_TEST)
    glEnable(GL_BLEND)

    SHADOW_Y = FLOOR_Y + 0.03
    
    LX,LY,LZ = SHADOW_LIGHT

    
    MX = 6.0 + knock_x
    MY = 0.0 + knock_y
    dist = LY - SHADOW_Y
    
    sx_proj = (MX - LX) / dist * (LY - MY) + LX
    sz_proj = (0  - LZ) / dist * (LY - MY) + LZ

    glPushMatrix()
    glTranslatef(sx_proj, SHADOW_Y, sz_proj)
    glScalef(1.0, 0.0, 0.55)
    glRotatef(tilt*0.5, 0,1,0)
    
    glColor4f(0,0,0,0.40)
    glBegin(GL_TRIANGLE_FAN)
    glVertex3f(0,0,0)
    for i in range(33):
        a = 2*math.pi*i/32
        glVertex3f(math.cos(a)*1.3, 0, math.sin(a)*0.45)
    glEnd()
    glPopMatrix()

    
    kx_proj = (0 - LX)/dist*(LY-0)+LX
    kz_proj = (0 - LZ)/dist*(LY-0)+LZ
    glPushMatrix()
    glTranslatef(kx_proj, SHADOW_Y, kz_proj-0.5)
    glScalef(1.0, 0.0, 0.45)
    glRotatef(angle, 0,1,0)
    glColor4f(0,0,0,0.28)
    glBegin(GL_QUADS)
    glVertex3f(-0.12, 0, 0); glVertex3f(0.12, 0, 0)
    glVertex3f(0.12,  0, 6.8); glVertex3f(-0.12, 0, 6.8)
    glEnd()
    glPopMatrix()

    glEnable(GL_DEPTH_TEST)
    glEnable(GL_LIGHTING)

ATTACKS = [
    (1.05, -98,  85, 0.36, 0.52, 1.5),
    (0.85,  85, -90, 0.34, 0.50, 0.8),
    (0.95,-108,  78, 0.38, 0.54, 2.3),
    (0.75,  72,-102, 0.36, 0.52, 0.4),
    (1.15, -82,  88, 0.40, 0.56, 1.5),
    (0.70, -88,  92, 0.32, 0.46, 1.0),  
]
PAUSE_AFTER = 0.40


knock_x=0.0;  vel_x=0.0
knock_y=0.0;  vel_y=0.0
tilt=0.0;     tilt_vel=0.0
body_sway=0.0; sway_vel=0.0
arm_swing=0.0; arm_vel=0.0

atk_idx=0; atk_timer=0.0
in_pause=False; pause_timer=0.0
hit_done=False
angle=float(ATTACKS[0][1])
trail_vel=0.0
impact_flash=0.0
flash_overlay=0.0
last_hit_pos=(6.5,1.5,0.0)

clock = pygame.time.Clock()


while True:
    dt = min(clock.tick(60)/1000.0, 0.05)

    for e in pygame.event.get():
        if e.type==QUIT:
            pygame.quit(); raise SystemExit


    if in_pause:
        pause_timer += dt
        if pause_timer >= PAUSE_AFTER:
            in_pause=False
            atk_idx=(atk_idx+1)%len(ATTACKS)
            atk_timer=0.0; hit_done=False
    else:
        dur,a0,a1,hs,he,hy = ATTACKS[atk_idx]
        atk_timer += dt
        ph = min(atk_timer/dur, 1.0)
        
        if ph<0.5: ease=16*ph**5
        else:      ease=1-(-2*ph+2)**5/2
        prev_angle = angle
        angle = a0 + (a1-a0)*ease
        trail_vel = (angle-prev_angle)/dt if dt>0 else 0

        if hs<=ph<=he and not hit_done:
            hit_done=True
            dir_sign = 1 if a1>0 else -1
            vel_x    = 0.20*dir_sign
            vel_y    = 0.10
            tilt_vel = 4.0*dir_sign
            sway_vel = 2.5
            arm_vel  = 2.2
            hx = 6.0+knock_x
            last_hit_pos=(hx, hy, 0.0)
            spawn_hit(hx, hy, 0.0)
            impact_flash  = 1.0
            flash_overlay = 0.22
            cam_shake_vx  = random.uniform(-0.25,0.25)
            cam_shake_vy  = random.uniform( 0.08,0.20)

        if ph>=1.0: in_pause=True; pause_timer=0.0

    
    vel_x*=0.87;  knock_x+=vel_x;  knock_x*=0.93
    vel_y*=0.84;  knock_y+=vel_y;  knock_y*=0.90
    tilt_vel*=0.86; tilt+=tilt_vel; tilt*=0.94
    sway_vel*=0.87; body_sway+=sway_vel; body_sway*=0.92
    arm_vel*=0.84;  arm_swing+=arm_vel;  arm_swing*=0.90

    impact_flash  = max(0.0, impact_flash  - dt*4.5)
    flash_overlay = max(0.0, flash_overlay - dt*3.5)

    cam_shake_vx *= 0.82; cam_shake_x += cam_shake_vx
    cam_shake_vy *= 0.80; cam_shake_y += cam_shake_vy
    cam_shake_x  *= 0.88; cam_shake_y  *= 0.86

    update_impact_light(*last_hit_pos, impact_flash)

    particles[:] = [p for p in particles if p.update(dt)]

    
    glClearColor(0.03,0.03,0.05,1)
    glClear(GL_COLOR_BUFFER_BIT|GL_DEPTH_BUFFER_BIT)

    set_camera()

    draw_dojo_walls()
    draw_floor()
    draw_shadow_blobs(angle, knock_x, knock_y, tilt, body_sway, arm_swing)
    draw_mannequin(knock_x, knock_y, tilt, body_sway, arm_swing)
    draw_katana(angle, trail_vel)
    draw_particles()
    draw_flash_overlay(flash_overlay)

    pygame.display.flip()
