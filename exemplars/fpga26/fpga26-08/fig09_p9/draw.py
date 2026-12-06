"""Rebuild the LSQ benchmark table and its two normalized scatterplots."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#ffffff", "ink": "#000000", "band": "#c0c0c0",
    "axis": "#262626", "grid": "#e3e3e3", "frame": "#cfcfcf",
    "series": ("#1f77b4", "#ff7f0e", "#ffbb78", "#2ca02c", "#d62728",
               "#9467bd", "#8c564b", "#c49c94", "#e377c2", "#bcbd22", "#17becf"),
}
FONTS = {"serif": "Nimbus Roman", "sans": "Liberation Sans"}
LAYOUT = {
    "width": 2136, "height": 1384,
    "edges": (20.2,194.8,285.5,385.3,472.6,559.8,647,719.6,794.5,865.9,
              947.2,1028.6,1109.7,1189.2,1264.7,1340.4,1415.8,1495.4,1570.7,
              1653.9,1729.4,1809.1,1884.6,1960.3,2035.8,2115.6),
    "row_height": 40.4, "body_top": 166.7, "first_baseline": 195.0,
    "plots": (159.9,1199.1), "plot_width": 885.75, "plot_bottom": 1243.7,
    "y_scale": 1.951, "upper_bottom": 809.8, "upper_min": 580,
}
# Each row contains name, (load, store), best N, then metrics in column order.
DATA = """
bicg 5,6 0 2024 2024 1877 3.70 3.70 4.20 7.49 7.49 7.88 36% 334 334 938 95% 881 881 2949 30% 892 892 1795 50%
gaussian 4,2 1 12336 20528 17476 3.91 3.70 3.51 48.23 75.95 61.34 79% 550 396 465 118% 1744 1198 1345 130% 1256 909 1076 117%
matrix_power 8,11 4 1057 2670 797 4.97 2.99 4.90 5.25 7.98 3.91 135% 700 256 1055 66% 2182 688 3564 61% 1838 579 1438 128%
get_tanh 2,5 0 3197 3197 5010 6.63 6.63 6.80 21.20 21.20 34.07 62% 859 859 1044 82% 2542 2542 3352 76% 1399 1399 1814 77%
histogram 7,17 7 1054 8011 1058 7.67 5.26 6.70 8.08 42.14 7.09 114% 700 298 1461 48% 2229 861 4909 45% 1622 701 1955 83%
atax 6,6 3 3265 3353 3320 6.92 7.14 7.07 22.59 23.94 23.47 96% 1415 1000 1613 88% 3902 2749 5048 77% 2879 2021 2737 105%
jacobi_1d 8,8 2 1345 2359 1182 6.13 3.70 5.09 8.24 8.73 6.02 137% 1068 299 1621 66% 3159 878 5432 58% 2368 676 1982 119%
triangular 6,6 3 130 269 176 7.70 3.74 5.70 1.00 1.00 1.00 100% 791 508 850 93% 2338 1447 2557 91% 1745 1311 1540 113%
mvt_float 8,8 1 10444 10471 10446 7.02 7.05 7.25 73.32 73.82 75.73 97% 1016 994 2185 46% 2889 2775 6843 42% 1982 1925 3339 59%
kernel_2mm 8,8 0 4613 4613 4437 4.70 4.70 4.91 21.68 21.68 21.79 100% 1146 1146 2112 54% 3345 3345 7069 47% 2668 2668 3223 83%
kernel_3mm 8,8 0 6463 6463 5809 4.70 4.70 5.70 30.38 30.38 33.11 92% 1120 1120 2721 41% 3394 3394 8939 38% 2439 2439 3661 67%
"""
ROWS = [line.split() for line in DATA.strip().splitlines()]
MEAN = "GeoMean - - 2408 3720 2518 5.64 4.65 5.49 13.60 17.30 13.83 98% 825 559 1311 63% 2436 1599 4193 58% 1818 1236 2085 87%".split()
BEST_CYCLES, BEST_PERIOD, BEST_TIME, BEST_SLICES = 3, 6, 9, 13
GROUPS = [(3,6,"Clock Cycles"),(6,9,"CP (ns)"),(9,13,"Execution time (µs)"),
          (13,17,"Slices"),(17,21,"LUTs"),(21,25,"FFs")]

def node(g, tag, **attrs):
    return ET.SubElement(g, tag, {k.replace("_","-"): f"{v:.4f}" if isinstance(v,float)
                                  else str(v) for k,v in attrs.items()})

def group(g, name, **attrs):
    return node(g, "g", id=name, **attrs)

def rect(g,x,y,w,h,color,**attrs):
    return node(g,"rect",x=x,y=y,width=w,height=h,fill=color,**attrs)

def line(g,x,y,x2,y2,color,width=1,**attrs):
    return node(g,"line",x1=x,y1=y,x2=x2,y2=y2,stroke=color,stroke_width=width,**attrs)

def label(g,x,y,value,size,anchor="middle",**attrs):
    t=node(g,"text",x=x,y=y,font_size=size,text_anchor=anchor,**attrs)
    t.text=value
    return t

def math_label(g,x,y,value,size,**attrs):
    t=label(g,x,y,"",size,**attrs)
    before,after=value.split("N")
    t.text=before
    span=node(t,"tspan",font_style="italic",font_weight="normal")
    span.text="N"
    span.tail=after

def table(svg):
    t=group(svg,"benchmark-table",font_family=FONTS["serif"])
    e=LAYOUT["edges"]
    bg=group(t,"column-bands")
    for i,j in [(1,3),(6,9),(13,17),(21,25)]:
        if i!=1:
            rect(bg,e[i],29.8,e[j]-e[i],40.4,PALETTE["band"])
        for k in range(i,j):
            for y,h in [(83,71),(617.2,40.6)]+[(LAYOUT["body_top"]+r*LAYOUT["row_height"],40.37) for r in range(len(ROWS))]:
                rect(bg,e[k],y,e[k+1]-e[k],h,PALETTE["band"])
    header=group(t,"column-headings")
    heads=["Benchmark","LSQ","Best N"]
    for i,j,name in GROUPS:
        label(header,(e[i]+e[j])/2,58,name,25.5)
        heads+=["Best","N=0","LSQ"]+(["ratio"] if j-i==4 else [])
    for i,h in enumerate(heads):
        x=(e[i]+e[i+1])/2
        if h=="ratio":
            label(header,x,116,"Best",20)
            line(header,x-18,119,x+18,119,PALETTE["ink"],1.3)
            label(header,x,142,"LSQ",20)
        elif "N" in h:
            math_label(header,x,126,h,25)
        else:
            label(header,x,126,h,25.5)
    for r,row in enumerate(ROWS+[MEAN]):
        avg=row is MEAN
        g=group(t,"row-"+row[0])
        y=646 if avg else LAYOUT["first_baseline"]+r*LAYOUT["row_height"]
        for i,s in enumerate(row):
            if i==1 and not avg:
                s="("+s.replace(",",", ")+")"
            size = 26.35 if i == 0 else 23.55
            baseline = y + (0.25 if i == 0 else -0.22)
            x = (e[i]+e[i+1])/2
            value = label(g,x,baseline,s,size,
                  font_weight="bold" if avg and (i==0 or "%" in s) else "normal")
            if s.endswith("%"):
                value.text = s[:-1]
                node(value, "tspan", font_size=20.0).text = "%"
    rules=group(t,"table-rules")
    for y,h in [(20.6,2.15),(74.6,1.3),(158.4,1.35),(615.33,2),(662.2,2.1)]:
        rect(rules,e[0],y,e[-1]-e[0],h,PALETTE["ink"])

def marker(g,x,y,symbol,size,color):
    r=size/2
    if symbol=="circle":
        node(g,"circle",cx=x,cy=y,r=r,fill=color)
    elif symbol=="square":
        rect(g,x-r,y-r,size,size,color)
    else:
        node(g,"polygon",points=f"{x},{y-r} {x+r},{y+r} {x-r},{y+r}",fill=color)

def ratio(row, metric, configuration):
    """Return percent of LSQ for a (Best, N=0, LSQ) column triplet."""
    return 100 * float(row[metric + configuration]) / float(row[metric + 2])

def plot(svg,index):
    best=index==1
    g=group(svg,("best-n" if best else "zero-n"),font_family=FONTS["sans"],fill=PALETTE["axis"])
    x0=LAYOUT["plots"][index]
    def X(p): return x0+LAYOUT["plot_width"]*p/150
    def Y(p):
        if p>=LAYOUT["upper_min"]:
            return LAYOUT["upper_bottom"]-(p-LAYOUT["upper_min"])*LAYOUT["y_scale"]
        return LAYOUT["plot_bottom"]-p*LAYOUT["y_scale"]
    axis=PALETTE["axis"]
    grid=group(g,"grid-"+str(index))
    for low,high in [(0,210),(580,620)]:
        for p in range(0,151,10):
            line(grid,X(p),Y(high),X(p),Y(low),PALETTE["grid"],1,stroke_dasharray="1.7 0.9")
        for p in range(low,high+1,10):
            line(grid,X(0),Y(p),X(150),Y(p),PALETTE["grid"],1,stroke_dasharray="1.7 0.9")
            if p%20==0:
                line(g,x0-6,Y(p),x0,Y(p),axis)
                label(g,x0-10,Y(p)+6.1,f"{p}%",18.2,"end")
        for p in (0,150):
            line(g,X(p),Y(low),X(p),Y(high),PALETTE["frame"],1.2)
    for p in (0,620):
        line(g,x0,Y(p),X(150),Y(p),PALETTE["frame"],1.2)
    for x in (x0,X(150)):
        for p,dy in [(580,1.2),(210,6.4)]:
            line(g,x-13.5,Y(p)+dy,x+13.5,Y(p)-dy,axis,1.2)
    for p in range(0,151,10):
        line(g,X(p),Y(0),X(p),Y(0)+6,axis)
        label(g,X(p),1267.1,f"{p}%",18.2)
    label(g,X(75),1292.3,"Normalized Number of Slices",24.57)
    label(g,0,0,"Normalized Execution Time",24.57,transform=f"translate({x0-65},1007.7) rotate(-90)")
    points=group(g,"benchmark-points-"+str(index))
    line(points,x0,Y(100),X(100),Y(100),axis,1.4)
    line(points,X(100),Y(100),X(100),Y(0),axis,1.4)
    def symbol(row):
        return "circle" if best and row[2]!="0" else "square"
    off=0 if best else 1
    for row,c in zip(ROWS,PALETTE["series"]):
        px = ratio(row, BEST_SLICES, off)
        py = ratio(row, BEST_TIME, off)
        # Rounded table entries obscure sub-percent variation in short runs.
        if row[0] == "triangular":
            py = ratio(row, BEST_CYCLES, off) * ratio(row, BEST_PERIOD, off) / 100
        point = group(points, f"point-{index}-{row[0]}")
        marker(point,X(px),Y(py),symbol(row),11.7,c)
    def mean_point(off,shape):
        marker(points,X(ratio(MEAN, BEST_SLICES, off)),
               Y(ratio(MEAN, BEST_TIME, off)),shape,20,PALETTE["ink"])
    marker(points,X(100),Y(100),"triangle",24,PALETTE["ink"])
    mean_point(1,"square")
    if best: mean_point(0,"circle")
    legend=group(g,"legends-"+str(index))
    def box(x,y,w,h):
        rect(legend,x,y,w,h,PALETTE["paper"],fill_opacity=.9,stroke=PALETTE["frame"],stroke_width=.6,rx=2)
    lx=X(150)-144.2
    box(lx,841.4,137.1,228)
    for i,(row,c) in enumerate(zip(ROWS,PALETTE["series"])):
        y=853.5+i*20.36
        marker(legend,lx+19.9,y,symbol(row),11.5,c)
        label(legend,lx+45.6,y+4,row[0],14.36,"start")
    lx=X(150)-(104.5 if best else 96.4)
    box(lx,1087.5,X(150)-lx-7.2,81.6 if best else 54.2)
    keys=[("triangle","LSQ")]+([("circle","Best N")] if best else [])+[("square","N = 0")]
    for i,(shape,name) in enumerate(keys):
        y=1100.8+i*27.1
        marker(legend,lx+21.8,y,shape,24 if i==0 else 19.8,PALETTE["ink"])
        label(legend,lx+47.6,y+3.5,name,14.2,"start")
    math_label(svg,x0+391,1357,"(b) Best N" if best else "(a) N = 0",34,
               font_family=FONTS["serif"],font_weight="bold")

def main():
    w,h=LAYOUT["width"],LAYOUT["height"]
    svg=ET.Element("svg",xmlns="http://www.w3.org/2000/svg",width=str(w),height=str(h),viewBox=f"0 0 {w} {h}")
    rect(svg,0,0,w,h,PALETTE["paper"])
    table(svg)
    for i in range(2): plot(svg,i)
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"),encoding="utf-8",xml_declaration=True)

if __name__=="__main__":
    main()
