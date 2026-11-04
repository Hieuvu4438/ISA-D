"""Orthogonal grid router with classifier obstacles and explicit label bounds."""
import heapq

def route_diagram(diagram):
    nodes={r[1]:tuple(map(int,r[4:8])) for r in diagram.rows if r[0]=='N'}
    edges=[r for r in diagram.rows if r[0]=='R']
    step=20
    maxx=max(x+w for x,y,w,h in nodes.values())+200
    maxy=max(y+h for x,y,w,h in nodes.values())+200
    def blocked(point):
        px,py=point
        return any(x-10<px<x+w+10 and y-10<py<y+h+10 for x,y,w,h in nodes.values())
    used=set();used_ports=set()
    def ports(rect):
        x,y,w,h=rect;cx=round((x+w/2)/step)*step;cy=round((y+h/2)/step)*step
        result=[]
        for offset in (-60,0,60):
            result += [((cx+offset,y),(cx+offset,y-step)),((cx+offset,y+h),(cx+offset,y+h+step)),
                       ((x,cy+offset),(x-step,cy+offset)),((x+w,cy+offset),(x+w+step,cy+offset))]
        return result
    for edge in edges:
        options=[]
        for a,sa in ports(nodes[edge[3]]):
            for b,sb in ports(nodes[edge[4]]):
                if a in used_ports or b in used_ports:continue
                options.append((abs(sa[0]-sb[0])+abs(sa[1]-sb[1]),a,sa,b,sb))
        best=None
        for _,a,start,b,target in sorted(options)[:8]:
            queue=[(0,0,start)];dist={start:0};prev={}
            while queue:
                _,cost,p=heapq.heappop(queue)
                if cost!=dist[p]:continue
                if p==target:
                    path=[p]
                    while p!=start:p=prev[p];path.append(p)
                    path=[a]+list(reversed(path))+[b]
                    if best is None or cost<best[0]:best=(cost,path)
                    break
                for dx,dy in [(step,0),(-step,0),(0,step),(0,-step)]:
                    q=(p[0]+dx,p[1]+dy)
                    if q[0]<0 or q[1]<0 or q[0]>maxx or q[1]>maxy or blocked(q):continue
                    extra=step+(160 if q in used else 0)
                    if p in prev:
                        before=prev[p]
                        if (p[0]-before[0],p[1]-before[1])!=(dx,dy):extra+=25
                    new=cost+extra
                    if new<dist.get(q,float('inf')):
                        dist[q]=new;prev[q]=p
                        heapq.heappush(queue,(new+abs(q[0]-target[0])+abs(q[1]-target[1]),new,q))
        if best is None:raise RuntimeError('No route for '+str(edge))
        path=best[1];used.update(path[1:-1]);used_ports.update((path[0],path[-1]))
        simplified=[path[0]]
        for i in range(1,len(path)-1):
            a,p,b=path[i-1:i+2]
            if not (a[0]==p[0]==b[0] or a[1]==p[1]==b[1]):simplified.append(p)
        simplified.append(path[-1])
        edge[9]=';'.join(f'{x},{y}' for x,y in simplified)
        # Place compact relation ID on a long segment, never inside a classifier.
        segments=sorted(zip(simplified,simplified[1:]),key=lambda ab:abs(ab[0][0]-ab[1][0])+abs(ab[0][1]-ab[1][1]),reverse=True)
        for a,b in segments:
            mx=(a[0]+b[0])//2;my=(a[1]+b[1])//2
            if not blocked((mx,my)):
                edge[10]=f'{mx-35},{my-20},70,18';break
    return diagram
