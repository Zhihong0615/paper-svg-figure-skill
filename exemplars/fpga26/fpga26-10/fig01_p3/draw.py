"""Draw the FSM/datapath abstraction with editable SVG geometry."""
from math import hypot
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = dict(paper="#ffffff", ink="#000000", fsm="#0000ff",
               datapath="#008000", condition="#d40000")
FONTS = dict(family="DejaVu Sans", label=21.68, heading=27.53)
LAYOUT = dict(width=541, height=424, radius=22.13, stroke=4.17,
              frames=[(21.82, 48.73), (284.32, 48.73)],
              frame_width=178.42, frame_height=318.36)
STATES = {"S1": (88.36, 175.94), "S2": (169.59, 176.38),
          "S3": (168.37, 256.22), "S4": (87.73, 255.96)}
OPERATORS = [(309.97, 84.36), (353.46, 130.72), (309.96, 176.12),
             (398.65, 256.73), (399.42, 320.53)]
TRANSITIONS = [
    [(88.21,41.7),(88.21,151.4)], [(109,175.31),(144.7,175.31)],
    [(88.33,198),(88.33,231.6)], [(169.01,198),(169.01,231.6)],
    [(147,257),(112.34,257)],
    [(67,256.66),(42.62,256.66),(42.62,177.24),(63.65,177.24)],
    [(88.33,278),(88.33,380.1)]]
DATA_EDGES = [
    [(310.84,40.64),(310.84,60.9)], [(310.16,106),(310.16,152.04)],
    [(323.8,99.7),(335.7,111.9)], [(338.1,146.8),(327.4,157.6)],
    [(310,198),(310,214.1)], [(398.84,279),(398.84,295.4)],
    [(398.84,342),(398.84,379.8)], [(415,337),(425.5,347.9)],
    [(312.44,356.7),(312.44,379.72)], [(351.56,356.7),(351.56,379.72)],
    [(470.9,147.53),(451.4,147.53)], [(453.45,185.37),(473.02,185.37)]]
# Condition paths follow signal direction from the producer to the consumer.
CONDITIONS = [
    ("Cdata", [(285.6,86.03),(194,86.03),(104.6,156.73)], (207.2,80)),
    ("Cfsm", [(197,175.31),(284.35,175.31)], (207,169.94)),
    ("Cfsm", [(194,256.67),(372.95,256.67)], (207,250.86)),
    ("Cdata", [(372.9,323.51),(153.1,323.51),(105.6,276.15)], (207,317.12))]


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace('_','-'):str(v) for k,v in attrs.items()})


def group(parent, name):
    return element(parent, 'g', id=name)


def line(parent, points, color='ink', width=None, dash=None, **attrs):
    if dash:
        attrs['stroke_dasharray'] = dash
    return element(parent, 'polyline', points=' '.join(f'{x:.3f},{y:.3f}' for x,y in points),
                   fill='none', stroke=PALETTE[color],
                   stroke_width=width or LAYOUT['stroke'], **attrs)


def arrow(parent, points, color='ink', dash=None, head_direction=None):
    line(parent, points, color, dash=dash)
    (sx,sy),(x,y) = points[-2:]
    dx,dy = head_direction or (x-sx, y-sy)
    length = hypot(dx, dy)
    dx,dy = dx/length, dy/length
    wing = 8.6
    line(parent, [(x-wing*(dx-dy),y-wing*(dy+dx)),(x,y),
                  (x-wing*(dx+dy),y-wing*(dy-dx))], color, 2.78)


def label(parent, value, x, y, color='ink', size='label', rotation=0):
    attrs = dict(transform=f'rotate({rotation} {x} {y})') if rotation else {}
    element(parent, 'text', x=x, y=y, fill=PALETTE[color], font_family=FONTS['family'],
            font_size=FONTS[size], **attrs).text = value


def node(parent, center, color):
    element(parent, 'circle', cx=center[0], cy=center[1], r=LAYOUT['radius'],
            fill=PALETTE['paper'], stroke=PALETTE[color], stroke_width=LAYOUT['stroke'])


def build():
    w,h = LAYOUT['width'], LAYOUT['height']
    root = ET.Element('svg', xmlns='http://www.w3.org/2000/svg', width=str(w),
                      height=str(h), viewBox=f'0 0 {w} {h}')
    element(root, 'title').text = 'Datapath and FSM abstraction in the RTL netlist'
    element(root, 'rect', width=w, height=h, fill=PALETTE['paper'])
    frames = group(root, 'subsystem-boundaries')
    for x,y in LAYOUT['frames']:
        element(frames, 'rect', x=x,y=y,width=LAYOUT['frame_width'],height=LAYOUT['frame_height'],
                fill='none',stroke=PALETTE['ink'],stroke_width=2.78,stroke_dasharray='2.78 5.558')
    transitions = group(root, 'fsm-transitions')
    for points in TRANSITIONS:
        arrow(transitions, points)
    data = group(root, 'datapath-connections')
    for points in DATA_EDGES:
        arrow(data, points)
    for start,end in [((310,219),(310,234)),((312.44,340),(312.44,356)),
                      ((351.56,340),(351.56,356)),((427,350),(439.5,362.5)),
                      ((434.3,147.53),(450,147.53)),((437.9,185.37),(453,185.37))]:
        line(data, [start,end], width=2.78, dash='2.78 2.78')
    signals = group(root, 'condition-exchange')
    for i,(name,points,at) in enumerate(CONDITIONS):
        signal = group(signals, f'{name}-{i+1}')
        direction = (-1, 1) if i == 0 else None
        arrow(signal, points, 'condition', '4.17 4.166', direction)
        label(signal, name, *at, 'condition')
    fsm = group(root, 'fsm-states')
    for name,center in STATES.items():
        state = group(fsm, name)
        node(state, center, 'fsm')
        label(state, name, center[0]-12.99, center[1]+7,'fsm')
    ops = group(root, 'datapath-operators')
    for center in OPERATORS:
        node(ops, center, 'datapath')
    titles = group(root, 'port-and-subsystem-labels')
    label(titles,'FSM',23.6,74,'fsm','heading')
    label(titles,'Datapath',333.27,72.06,'datapath','heading')
    for value,x,y in [('Start',64.7,36.1),('End',67,397.97),('Data Inputs',286.77,36.1),
                      ('Data Outputs',287.03,399.15)]:
        label(titles,value,x,y)
    label(titles,'Memory',504.9,123.61,rotation=90)
    label(titles,'Ins/Outs',478.02,123.61,rotation=90)
    ET.indent(root)
    return ET.ElementTree(root)


if __name__ == '__main__':
    build().write(Path(__file__).with_name('replica.svg'), encoding='utf-8', xml_declaration=True)
