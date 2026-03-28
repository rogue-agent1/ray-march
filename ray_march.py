#!/usr/bin/env python3
"""ray_march - SDF ray marching renderer."""
import argparse, math, sys

def length(v): return math.sqrt(sum(x*x for x in v))
def normalize(v):
    l = length(v)
    return tuple(x/l for x in v) if l > 0 else v
def sub(a,b): return tuple(ai-bi for ai,bi in zip(a,b))
def add(a,b): return tuple(ai+bi for ai,bi in zip(a,b))
def mul(v,s): return tuple(x*s for x in v)
def dot(a,b): return sum(ai*bi for ai,bi in zip(a,b))

def sd_sphere(p, r=1.0): return length(p) - r
def sd_box(p, b):
    q = tuple(abs(x)-bx for x,bx in zip(p,b))
    return length(tuple(max(x,0) for x in q)) + min(max(q[0],max(q[1],q[2])),0)

def scene(p):
    s1 = sd_sphere(sub(p, (-1,0,0)), 0.8)
    s2 = sd_sphere(sub(p, (1,0,0)), 0.8)
    b = sd_box(sub(p, (0,-1.2,0)), (3,0.2,3))
    return min(s1, s2, b)

def normal(p, eps=0.001):
    d = scene(p)
    nx = scene(add(p,(eps,0,0))) - d
    ny = scene(add(p,(0,eps,0))) - d
    nz = scene(add(p,(0,0,eps))) - d
    return normalize((nx,ny,nz))

def march(ro, rd, max_steps=64, max_dist=20, eps=0.001):
    t = 0
    for _ in range(max_steps):
        p = add(ro, mul(rd, t))
        d = scene(p)
        if d < eps: return t, p
        t += d
        if t > max_dist: break
    return -1, None

def main():
    p = argparse.ArgumentParser(description="SDF ray marcher")
    p.add_argument("-W","--width", type=int, default=80)
    p.add_argument("-H","--height", type=int, default=40)
    a = p.parse_args()
    light = normalize((1,1,-1))
    chars = " .:-=+*#%@"
    cam = (0, 0.5, -4)
    for y in range(a.height):
        line = ""
        for x in range(a.width):
            u = (2*x/a.width - 1) * a.width/a.height
            v = -(2*y/a.height - 1)
            rd = normalize((u, v, 1.5))
            t, hit = march(cam, rd)
            if t > 0:
                n = normal(hit)
                diff = max(0, dot(n, light))
                amb = 0.15
                brightness = min(1, amb + diff * 0.85)
                ci = min(len(chars)-1, int(brightness * (len(chars)-1)))
                line += chars[ci]
            else:
                line += " "
        print(line)

if __name__ == "__main__": main()
