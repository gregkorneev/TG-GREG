"""Write the native 2D AE composition with editable curves, gradient stops and temporal interpolation."""
import json
import py_aep as ae
from py_aep.models.properties.gradient import Gradient, GradientColorStop
from rig import OUT


def put(prop,track,convert=lambda x:x):
    if not track['a']:
        prop.value=convert(track['k'])
        return
    keys=track['k']
    times=[entry['t']/60 for entry in keys]
    values=[convert(r['s'][0] if len(r['s'])==1 else r['s']) for r in keys]
    prop.set_values_at_times(times,values)
    for i,k in enumerate(prop.keyframes):
        if i>0:
            influence=(1.0-keys[i-1]['i']['x'])*100
            k.in_temporal_ease=[ae.KeyframeEase(0.,influence) for _ in k.in_temporal_ease]
        if i+1<len(keys):
            influence=keys[i]['o']['x']*100
            k.out_temporal_ease=[ae.KeyframeEase(0.,influence) for _ in k.out_temporal_ease]


def path(v):
    return ae.Shape(vertices=v['v'],in_tangents=v['i'],out_tangents=v['o'],closed=True)


def add_group(contents,item):
    group=contents.add_property('ADBE Vector Group')
    group.name=item['nm']
    shape,fill,xf=item['it']
    sub=group.property('ADBE Vectors Group')
    outline=sub.add_property('ADBE Vector Shape - Group').property('ADBE Vector Shape')
    put(outline,shape['ks'],path)
    if fill['ty']=='fl':
        paint=sub.add_property('ADBE Vector Graphic - Fill')
        paint.property('ADBE Vector Fill Color').value=fill['c']['k']
    else:
        paint=sub.add_property('ADBE Vector Graphic - G-Fill')
        paint.property('ADBE Vector Grad Type').value=fill['t']
        for k,name in [('s','Start'),('e','End')]:
            put(paint.property('ADBE Vector Grad '+name+' Pt'),fill[k])
        data=fill['g']['k']['k']
        stops=[GradientColorStop(float(data[j]),0.5,tuple(data[j+1:j+4])) for j in range(0,len(data),4)]
        paint.property('ADBE Vector Grad Colors').value=Gradient(stops)
    put(paint.property('ADBE Vector Fill Opacity'),fill['o'])


def make_comp(project,doc):
    comp=project.root_folder.add_comp(doc['nm'],doc['w'],doc['h'],1.,doc['op']/doc['fr'],doc['fr'])
    lut={}
    for row in doc['layers'][::-1]:
        l=comp.add_null() if row['ty']==3 else comp.add_shape()
        l.name=row['nm']
        lut[row['ind']]=l
        l.label=(ae.Label.GREEN if row['ty']==3 else ae.Label.PEACH if l.name in ('Head','Ear near','Ear far','Nose','Smile')
                 else ae.Label.BROWN if l.name.startswith(('Chestnut','Hair','Oxford')) else ae.Label.AQUA if l.name.startswith(('Eye','Brow','Lid'))
                 else ae.Label.RED if l.name in ('Tie','Pocket square','Tie bar') else ae.Label.BLUE)
        for k,attribute in [('a','Anchor Point'),('p','Position'),('r','Rotate Z'),('s','Scale'),('o','Opacity')]:
            put(l.transform.property('ADBE '+attribute),row['ks'][k])
        if row['ty']==4:
            container=l.property('ADBE Root Vectors Group')
            for item in row['shapes']:
                add_group(container,item)
    for row in doc['layers']:
        if 'parent' in row:
            lut[row['ind']].set_parent_with_jump(lut[row['parent']])
    assert [l.name for l in comp.layers]==[r['nm'] for r in doc['layers']]
    print(comp.name,len(comp.layers),flush=True)


def build_ae(name='Navy', stem='Standing', *, composition=None):
    project=ae.new(platform='macos').project
    shot=json.loads((OUT/'Design'/(name+'.json')).read_bytes())
    make_comp(project,shot)
    output=OUT/(stem+'.new.aep')
    project.save(output)
    parsed=ae.parse(output).project
    c,=parsed.compositions
    assert c.name==shot['nm']==(composition or name)
    names={l['ind']:l['nm'] for l in shot['layers']}
    assert len(shot['layers'])==len(c.layers)
    assert (c.width,c.height,c.frame_rate,c.work_area_duration_frame)==(512,512,60,180)
    for l,row in zip(c.layers,shot['layers']):
        assert row['nm']==l.name
        assert (l.parent.name if l.parent else None)==names.get(row.get('parent'))
    output.replace(OUT/(stem+'.aep'))
    print(c.name, 'checked',len(c.shape_layers),'shape layers',len(c.null_layers),'nulls')


if __name__=='__main__':
    build_ae()

