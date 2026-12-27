"""An original, bounded wardrobe test for the supplied avatar. No imported paths or motion."""
import gzip, json
from pathlib import Path
from render import ROOT,load

OUT=ROOT/'experiments'
COLORS=OUT/'wardrobe.json'
ZERO=[0,0]


def static(value):
    return {'a':0,'k':value}


def rgb(code):
    return [round(x/255,5) for x in bytes.fromhex(code.lstrip('#'))]


def key(values):
    def wrap(v):
        return v if isinstance(v,list) else [v]
    rows=[]
    for idx,(t,val) in enumerate(values):
        row=dict(t=t,s=wrap(val))
        if idx+1<len(values):
            row.update(e=wrap(values[idx+1][1]),i=dict(x=[.6],y=[1]),o=dict(x=[.4],y=[0]))
        rows.append(row)
    return dict(a=1,k=rows)


def bez(points):
    """Move, line, or cubic as absolute coordinates, converted to Lottie's relative handles."""
    v=[list(points[0])]
    i=[ZERO]
    o=[ZERO]
    for seq in points[1:]:
        if len(seq)==6:
            a,b,c,d,x,y=seq
            o[-1]=[a-v[-1][0],b-v[-1][1]]
            incoming=[c-x,d-y]
        else:
            x,y=seq
            incoming=ZERO
        if [x,y]==v[0]:
            i[0]=incoming
            break
        v.append([x,y])
        i.append(incoming)
        o.append(ZERO)
    return dict(v=v,i=i,o=o,c=True)


def grad(p0,p1,*stops):
    values=[]
    for pos,color in stops:
        values.extend([pos,*rgb(color)])
    return dict(ty='gf',nm='tone',r=1,t=1,o=static(100),s=static(p0),e=static(p1),
                g=dict(p=len(stops),k=static(values)))


def piece(name,paint,pts,alternate=None):
    faces=static(bez(pts))
    if alternate:
        faces=key([(0,bez(pts)),(30,bez(alternate)),(68,bez(pts)),(120,bez(pts))])
    fill=paint if isinstance(paint,dict) else dict(ty='fl',nm='pigment',r=1,c=static(rgb(paint)+[1]),o=static(100))
    return dict(ty='gr',nm=name,it=[dict(ty='sh',nm=name+' path',ks=faces),fill,
                dict(ty='tr',p=static(ZERO),a=static(ZERO),s=static([100,100]),r=static(0),o=static(100))])


def part(index,name,items,pivot=(0,0),angle=None):
    pos=[*pivot,0]
    transform=dict(p=static(pos),a=static(pos),s=static([100]*3),r=angle or static(0),o=static(100))
    result=dict(ind=index,nm=name,ty=4,ip=0,op=120,st=0,sr=1,ddd=0,ks=transform,shapes=items[::-1])
    if index!=9:
        result['parent']=9
    return result


def make(style):
    dark='070E1D'
    body=part(9,'coat',[
      piece('silhouette',dark,[(157,75),(208,61),(294,62),(347,76),(442,127),(481,147,486,196,486,236),
        (486,319),(486,359,469,381,431,397),(286,456),(271,463,242,464,221,457),(72,403),
        (36,390,25,367,25,332),(25,231),(25,177,41,147,77,128),(157,75)]),
      piece('wool',grad([32,198],[465,344],(0,'263750'),(.32,'142239'),(.64,'101622'),(1,'202F47')),
        [(159,87),(343,85),(435,138),(467,155,474,193,474,233),(474,317),(474,351,458,372,426,385),(284,443),
         (259,452,241,452,221,443),(78,391),(49,379,37,360,37,330),(37,230),(37,182,55,152,84,139)]),
      piece('left shoulder','334561',[(38,226),(38,185,53,156,82,140),(154,90),(136,123),(81,157,55,177,38,226)]),
      piece('sleeve L',grad([45,323],[110,320],(0,'1C2941'),(.44,'293B55'),(1,'0D1527')),
        [(37,324),(40,267,54,205,86,184),(110,239,107,352,88,394),(49,381,37,361,37,324)]),
      piece('seam L','0A1120',[(85,184),(119,213,112,304,107,400),(88,394),(105,296,101,233,85,184)]),
      piece('sleeve R',grad([395,200],[472,330],(0,'334763'),(.5,'22334F'),(1,'0C1425')),
        [(388,399),(394,266,415,195,443,171),(463,176,474,204,474,240),(474,318),(474,356,456,374,425,385)]),
      piece('seam R',dark,[(391,398),(370,269,412,187,446,165),(411,199,385,266,402,394)]),
      piece('waist sheen','202E46',[(228,418),(289,405,347,378,388,335),(380,371,332,394,228,418)]),
      piece('shirt shadow',dark,[(162,81),(330,73),(275,316),(221,369),(177,247)]),
      piece('poplin',grad([192,121],[299,142],(0,'A1ADC3'),(.38,'FCFCF6'),(.7,'EDF2F9'),(1,'BFCADB')),
        [(177,78),(326,73),(281,268),(224,347),(181,208)]),
    ],(250,393),key([(0,0),(32,2.2),(67,-1.6),(94,.6),(120,0)]))
    body['ks']['p']=key([(0,[250,393,0]),(32,[253,385,0]),(67,[247,391,0]),(94,[250,389,0]),(120,[250,393,0])])
    tie=part(8,'tie',[
      piece('silk edge',dark,[(223,142),(256,143),(261,240),(254,307),(224,347),(192,315),(203,222)]),
      piece('silk',grad([202,204],[255,215],(0,'0B234E'),(.34,style['tie']),(.69,'143F7B'),(1,'091D3E')),
            [(229,150),(249,149),(253,234),(245,309),(224,337),(200,309),(212,219)]),
      piece('fold','071B3E',[(239,152),(248,155),(239,207),(235,191)]),
      piece('fold light','3C75B6',[(228,165),(222,216),(218,224),(221,189)]),
      piece('bar shade','08162E',[(201,237),(258,240),(259,257),(199,253)]),
      piece('tie pin',grad([240,233],[239,247],(0,'798BA2'),(.45,'F9FCFF'),(1,'7A8BA3')),
            [(200,234),(259,237),(258,248),(199,245)]),
      piece('pin glint','FFFFFF',[(209,236),(224,236),(217,242),(206,241)])
    ],(239,142),key([(0,0),(20,-2.2),(38,4),(65,1.4),(79,-3.3),(98,1),(120,0)]))
    collar=part(7,'collar',[
      piece('back edge',dark,[(148,96),(175,66,184,43,200,43),(253,52,283,50,313,41),(330,39,342,68,351,90),(280,174),(235,128),(191,174)]),
      piece('inner satin',grad([223,49],[222,119],(0,'465571'),(1,'B9C4D1')),[(193,57),(246,65,278,63,318,51),(284,111),(224,118)]),
      piece('knot shadow',dark,[(206,109),(222,96,249,89,269,103),(281,114),(258,166),(219,163)]),
      piece('knot',grad([212,122],[264,134],(0,'0C2958'),(.5,style['tie']),(1,'071F48')),
            [(213,110),(225,101,255,99,265,108),(251,153),(226,153)]),
      piece('knot highlight','4884BC',[(218,113),(228,105,243,105,255,106),(240,111,228,116,224,125)]),
      piece('collar L',grad([175,81],[220,139],(0,'F9FAFD'),(.7,'F6F7F7'),(1,'969EB4')),
            [(159,92),(174,75,185,56,194,56),(199,72,211,85,232,94),(215,104,205,124,192,150)]),
      piece('collar R',grad([277,89],[311,145],(0,'FFFFFF'),(.65,'EAF1FA'),(1,'ACB9D0')),
            [(250,92),(269,88,303,65,319,51),(341,85),(282,153),(270,116,267,99,250,92)]),
    ])
    lapels=part(6,'lapels',[
      piece('left inset',dark,[(166,62),(124,95),(122,135),(145,147),(121,168),(147,253,165,299,228,365),(233,337),(195,275,177,158,166,62)]),
      piece('left face',grad([135,154],[217,241],(0,'263952'),(.5,'1D2B42'),(1,'101C30')),
            [(157,83),(136,102),(134,126),(167,144),(136,172),(161,255,178,290,216,334),(190,261,168,167,157,83)]),
      piece('left piping','465976',[(137,172),(170,144),(147,174),(172,256,192,292,210,325),(178,282,158,246,137,172)]),
      piece('right inset',dark,[(331,52),(385,94),(384,137),(350,145),(378,179),(339,215,250,327,221,392),(208,360),(223,310,283,200,303,134)]),
      piece('right face',grad([352,121],[270,308],(0,'30425D'),(.47,'1C2B44'),(1,'121D31')),
            [(338,74),(373,100),(370,127),(328,139),(361,178),(313,222,259,293,221,360),(237,291,304,182,338,74)]),
      piece('right piping','445B7C',[(338,74),(344,85),(311,191,250,268,223,354),(234,285,307,173,338,74)]),
      piece('right facet','344965',[(329,139),(361,178),(291,251),(349,177)]),
      piece('button edge',dark,[(218,392),(220,373,250,372,251,393),(249,415,218,415,218,392)]),
      piece('button',grad([229,382],[237,403],(0,'4F627C'),(1,'0D182C')),[(224,392),(225,378,245,380,245,393),(244,406,223,407,224,392)])
    ])
    base=style['square']
    if style['cut']=='peak':
        folds=[(295,286),(321,264),(340,268),(366,248),(375,275),(366,294)]
        lifted=[(295,286),(319,259),(339,265),(364,240),(375,275),(366,294)]
        edge=[(335,271),(366,248),(343,273)]
    else:
        folds=[(295,286),(305,268),(336,260),(371,257),(375,275),(366,294)]
        lifted=[(295,286),(306,264),(337,257),(371,252),(375,275),(366,294)]
        edge=[(313,272),(365,259),(340,268)]
    square=part(5,'pocket square',[
      piece('cloth',grad([324,255],[330,285],(0,base[0]),(.48,base[1]),(1,base[2])),folds,lifted),
      piece('edge',base[0],edge),
      piece('welt outer',dark,[(288,279),(384,267),(382,296),(285,307)]),
      piece('welt face',grad([343,279],[345,296],(0,'344A67'),(1,'122138')),
            [(294,284),(377,274),(376,289),(293,300)])
    ])
    return dict(tgs=1,v='5.5.2',fr=60,ip=0,op=120,w=512,h=512,nm='Wardrobe swatch',ddd=0,
                assets=[],layers=[square,lapels,collar,tie,body])


def build():
    styles=json.loads(COLORS.read_text())
    for name,palette in styles.items():
        doc=make(palette)
        raw=load(doc)
        compressed=gzip.compress(raw,compresslevel=9,mtime=0)
        assert gzip.decompress(compressed)==raw and len(compressed)<=65536
        (OUT/(name+'.tgs')).write_bytes(compressed)
        (OUT/(name+'.json')).write_bytes(raw)
        print(name,len(compressed))


if __name__=='__main__':
    build()
