"""SVGs of pose 0 for Illustrator. Independent editable groups with vector fills, no embedded pixels."""
import json
import re
from xml.etree import ElementTree as ET
from rig import OUT

def first(track):
    if not track['a']:
        return track['k']
    v=track['k'][0]['s']
    return v[0] if len(v)==1 else v


def color(rgb):
    return '#'+''.join(f'{int(round(255*u)):02X}' for u in rgb[:3])


def transform(ks):
    x,y,_=first(ks['p'])
    ax,ay,_=first(ks['a'])
    sx,sy,_=first(ks['s'])
    r=first(ks['r'])
    if r==0 and sx==sy==100 and x==ax and y==ay:
        return ''
    return f'translate({x} {y}) rotate({r}) scale({sx/100} {sy/100}) translate({-ax} {-ay})'


def outline(curve):
    v,i,o=curve['v'],curve['i'],curve['o']
    d='M%g %g'%tuple(v[0])
    for j in range(len(v)):
        k=(j+1)%len(v)
        if i[k]==o[j]==[0,0]:
            d+=' L%g %g'%tuple(v[k])
        else:
            d+=' C%g %g %g %g %g %g'%(v[j][0]+o[j][0],v[j][1]+o[j][1],v[k][0]+i[k][0],v[k][1]+i[k][1],*v[k])
    return d+' Z'


def paint(defs,fill,ref):
    if fill['ty']=='fl':
        return color(first(fill['c']))
    x0,y0=first(fill['s'])
    x1,y1=first(fill['e'])
    args=dict(id=ref,gradientUnits='userSpaceOnUse')
    if fill['t']==1:
        node=ET.SubElement(defs,'linearGradient',**args,x1=str(x0),y1=str(y0),x2=str(x1),y2=str(y1))
    else:
        rad=((x1-x0)**2+(y1-y0)**2)**.5
        node=ET.SubElement(defs,'radialGradient',**args,cx=str(x0),cy=str(y0),r=str(rad))
    stops=first(fill['g']['k'])
    for j in range(0,len(stops),4):
        ET.SubElement(node,'stop',{'offset':str(stops[j]),'stop-color':color(stops[j+1:j+4])})
    return 'url(#'+ref+')'


def save(name, pose='Standing'):
    movie=json.loads((OUT/'Design'/(name+'.json')).read_bytes())
    layers={r['ind']:r for r in movie['layers']}
    root=ET.Element('svg',xmlns='http://www.w3.org/2000/svg',width='512',height='512',viewBox='0 0 512 512')
    ET.SubElement(root,'title').text=name+' / '+pose
    defs=ET.SubElement(root,'defs')
    for layer in movie['layers'][::-1]:
        if layer['ty']==3 or not first(layer['ks']['o']):
            continue
        row=layer
        chain=[transform(row['ks'])]
        while 'parent' in row:
            row=layers[row['parent']]
            chain.insert(0,transform(row['ks']))
        slug=re.sub('[^a-zA-Z0-9]+','_',layer['nm'])
        node=ET.SubElement(root,'g',id=slug)
        ET.SubElement(node,'title').text=layer['nm']
        if any(chain):
            node.set('transform',' '.join(c for c in chain if c))
        for n,sub in enumerate(layer['shapes'][::-1]):
            sh,fill,_=sub['it']
            key=slug+'_'+str(n)
            p=ET.SubElement(node,'path',id=key+'_'+sub['nm'].replace(' ','_'),
                            d=outline(first(sh['ks'])),fill=paint(defs,fill,'grad_'+key))
            opacity=first(fill['o'])
            if opacity!=100:
                p.set('opacity',str(opacity/100))
    ET.indent(root,space='  ')
    ET.ElementTree(root).write(OUT/'Design'/(name+'.svg'),encoding='utf-8',xml_declaration=True)


if __name__=='__main__':
    save('Navy')

