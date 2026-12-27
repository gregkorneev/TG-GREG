"""Check the organizer's AEP against the adjacent TGS. Metadata-only test in a temporary directory."""
import json, tempfile, collections, sys
from pathlib import Path
import numpy as np
import py_aep
from inspect_pack import S,A,csvout,sha
from overlap import paths


def tree(node, visible=True):
    active=visible and getattr(node,'enabled',True)!=False
    yield node,active
    for child in getattr(node,'properties',[]):
        yield from tree(child,active)


def layout(c):
    return [[i+1,l.name,l.parent.index+1 if l.parent is not None else None,l.frame_in_point,l.frame_out_point]
            for i,l in enumerate(c.layers)]


def composition(c):
    return dict(name=c.name, w=c.width,h=c.height,fr=c.frame_rate,seconds=c.duration,
                start=c.work_area_start_frame,work_frames=c.work_area_duration_frame,
                renderer=c.renderer,layers=len(c.layers),shapes=len(c.shape_layers),nulls=len(c.null_layers),
                cameras=len(c.camera_layers),light=len(c.light_layers),three_d=len(c.three_d_layers),
                model=len(c.three_d_model_layers),file_layers=len(c.file_layers),text=len(c.text_layers),
                precomp=len(c.composition_layers),adjustments=len(c.adjustment_layers),motion_blur=c.motion_blur)


def coords(a):
    return np.array([a.vertices,a.in_tangents,a.out_tangents],dtype=float)


def bisect_first(src):
    """de Casteljau at 1/2. Both endpoint tangent vectors must change as well."""
    v,i,o=src.copy()
    a,b,c,d=v[0],v[0]+o[0],v[1]+i[1],v[1]
    e,f,g=(a+b)/2,(b+c)/2,(c+d)/2
    h,k=(e+f)/2,(f+g)/2
    m=(h+k)/2
    o[0],i[1]=e-a,g-d
    return np.array([np.insert(arr,1,x,axis=0) for arr,x in [(v,m),(i,h-m),(o,k-m)]])


def compare(j,path,layer,ind):
    a=[(k.time*60,k.value) for k in path.keyframes] if path.keyframes else [(None,path.value)]
    b=[(key['t'],key['s'][0]) for key in j['k']] if j['a'] else [(None,j['k'])]
    assert len(a)==len(b)
    for (t,source),(f,dst) in zip(a,b):
        src=coords(source)
        arr=np.array([dst['v'],dst['i'],dst['o']],dtype=float)
        err=float(abs(src-arr).max()) if src.shape==arr.shape else None
        test=bisect_first(src) if arr.shape[1]==src.shape[1]+1 else src
        normalized=float(abs(test-arr).max()) if test.shape==arr.shape else None
        time_error=abs(t-f) if t is not None and f is not None else None
        yield dict(layer=layer,path=ind,source_frame=t,frame=f,error_frame=time_error,
                   ae_vertices=src.shape[1],tgs_vertices=arr.shape[1],closed_match=source.closed==dst['c'],
                   normalized_error=normalized,max_abs_error=err,matched=err is not None and err<=0.001 and source.closed==dst['c'])


def audit():
    original=S/'PD.aep'
    before=sha(original.read_bytes())
    app=py_aep.parse(original)
    project=app.project
    comp,=project.compositions
    d=json.loads((S/'pack/contest435.json').read_bytes())
    layout_tgs=[[l['ind'],l['nm'],l.get('parent'),l['ip'],l['op']] for l in d['layers']]
    assert layout(comp)==layout_tgs
    info=dict(sha256=before,bytes=original.stat().st_size,comp=composition(comp),footages=[
        [f.name,type(f.main_source).__name__] for f in project.footages],effects=project.effect_names,
        expressions=sum(bool(getattr(i,'expression',None)) for l in comp.layers for i,vis in tree(l)),
        photoshop_in_xmp=any('Adobe Photoshop' in (el.text or '') for el in project.xmp_packet.iter()),
        matches_layer_names_parents_in_out=True)
    rows=[]
    groups=[]
    for l,tgs in zip(comp.layers,d['layers']):
        props=list(tree(l))
        tot=collections.Counter(p.match_name for p,v in props)
        shown=collections.Counter(p.match_name for p,v in props if v)
        groups.append(dict(index=l.index+1,name=l.name,parent=l.parent.name if l.parent else '',
               paths=tot['ADBE Vector Shape'],visible=shown['ADBE Vector Shape'],
               gf=tot['ADBE Vector Graphic - G-Fill'],enabled_gf=shown['ADBE Vector Graphic - G-Fill'],
               gs=tot['ADBE Vector Graphic - G-Stroke'],enabled_gs=shown['ADBE Vector Graphic - G-Stroke'],
               gradient_animated=sum(v and p.match_name=='ADBE Vector Grad Colors' and bool(p.keyframes) for p,v in props),
               disabled_groups=' | '.join(p.name for p,v in props if not v and p.match_name=='ADBE Vector Group')))
        pa=[p for p,v in props if v and p.match_name=='ADBE Vector Shape']
        pb=list(paths(tgs.get('shapes',[])))
        assert len(pa)==len(pb)
        for i,(a,b) in enumerate(zip(pa,pb),1):
            rows.extend(compare(b,a,l.name,i))
    csvout('aep_geometry.csv', rows)
    csvout('aep_layers.csv',groups)
    info.update(total_samples=len(rows),matches=sum(r['matched'] for r in rows),
                after_bisection=sum(r['normalized_error'] is not None and r['normalized_error']<=0.001 and r['closed_match'] for r in rows),
                max_normalized_error=max(r['normalized_error'] or 0 for r in rows),max_frame_delta=max(r['error_frame'] or 0 for r in rows),
                max_coordinate_delta_same_size=max(r['max_abs_error'] or 0 for r in rows),
                mismatches=[r for r in rows if not r['matched']],
                totals={k:sum(g[k] for g in groups) for k in ('paths','visible','gf','enabled_gf','gs','enabled_gs','gradient_animated')})
    # No animation or art is altered. Only the control layer's internal label in a disposable copy.
    with tempfile.TemporaryDirectory() as tmp:
        dest=Path(tmp)/'metadata-test.aep'
        comp.layers[-1].name='LAB_ROOT'
        project.save(dest)
        after=py_aep.parse(dest).project.compositions[0]
        if '--save-copy' in sys.argv:
            output=S.parent/'experiments/adobe/metadata-test.aep'
            if not output.exists():
                output.write_bytes(dest.read_bytes())
            else:
                print('Existing copy left in place:', output.name)
        info['metadata_test']=dict(new_label=after.layers[-1].name,layout_matches=layout(comp)==layout(after),
                                   copy_bytes=dest.stat().st_size,original_unchanged=sha(original.read_bytes())==before)
    (A/'aep.json').write_text(json.dumps(info,ensure_ascii=False,indent=2))
    print(json.dumps({k:v for k,v in info.items() if k not in ['mismatches','footages']},ensure_ascii=False))


if __name__=='__main__':
    audit()
