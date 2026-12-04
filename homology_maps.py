"""Synthetic finite F2 chain maps and persistence ranks.

No automatic map inference from evidence edits; every map is explicit.
"""
import complex_certificates as cc
import matrix_certificates as mc
import palace

MAX_STAGES=8


def _validate(source,target,maps):
    sd,sa=source;td,ta=target
    cc._validate(sd,sa);cc._validate(td,ta)
    palace.require(len(sd)==len(td),"complexes must have matching degree inventory")
    palace.require(type(maps) is list and len(maps)==len(sd),"invalid chain map inventory")
    for k,f in enumerate(maps):
        mc._shape(f,td[k],sd[k])
        if k:
            palace.require(mc._multiply(ta[k-1],f,sd[k])==
                mc._multiply(maps[k-1],sa[k-1],sd[k]),"chain map does not commute")


def build(source,target,maps):
    _validate(source,target,maps)
    sc=cc.build(*source);tc=cc.build(*target)
    induced=[];ranks=[]
    for k,f in enumerate(maps):
        j=sc["degrees"][k]["representatives"]
        q=tc["degrees"][k]["quotient_coordinates"]
        h=sc["betti"][k]
        matrix=mc._multiply(q,mc._multiply(f,j,h),h)
        induced.append(matrix)
        ranks.append(mc.build(matrix,h)["rank"])
    out={"source":sc,"target":tc,"induced":induced,"ranks":ranks}
    check(source,target,maps,out)
    return out


def check(source,target,maps,c):
    _validate(source,target,maps)
    palace.require(type(c) is dict and set(c)=={"source","target","induced","ranks"},
                   "invalid homology map certificate")
    sc,tc=c["source"],c["target"]
    cc.check(*source,sc);cc.check(*target,tc)
    sd,_=source;td,_=target
    palace.require(type(c["induced"]) is list and len(c["induced"])==len(sd) and
                   type(c["ranks"]) is list and len(c["ranks"])==len(sd) and
                   all(type(r) is int for r in c["ranks"]),"invalid induced inventory")
    for k,f in enumerate(maps):
        j=sc["degrees"][k]["representatives"]
        q=tc["degrees"][k]["quotient_coordinates"]
        h=sc["betti"][k];ht=tc["betti"][k]
        matrix=c["induced"][k]
        mc._shape(matrix,ht,h)
        palace.require(matrix==mc._multiply(q,mc._multiply(f,j,h),h),
                       "induced map mismatch")
        palace.require(c["ranks"][k]==mc.build(matrix,h)["rank"],"induced rank mismatch")
        # Explicitly test the factorization on the entire source cycle basis.
        ker=sc["degrees"][k]["cycle_split"]["kernel"]
        z=sc["degrees"][k]["cycle_split"]["nullity"]
        qs=sc["degrees"][k]["quotient_coordinates"]
        palace.require(mc._multiply(q,mc._multiply(f,ker,z),z)==
            mc._multiply(matrix,mc._multiply(qs,ker,z),z),"cycle coordinate mismatch")
    return {"ranks":c["ranks"][:],"certificate_checked":True,
            "python_formally_refined":False,"scientific_status":"UNASSURED"}


def _sequence(stages,links):
    palace.require(type(stages) is list and 1<=len(stages)<=MAX_STAGES and
                   type(links) is list and len(links)==len(stages)-1,"invalid sequence inventory")
    for stage in stages:
        palace.require(type(stage) in (tuple,list) and len(stage)==2,"invalid stage")
        cc._validate(*stage)
        palace.require(len(stage[0])==len(stages[0][0]),"degree inventory mismatch")
    for i,f in enumerate(links):
        _validate(stages[i],stages[i+1],f)


def persistence(stages,links):
    _sequence(stages,links)
    steps=[build(stages[i],stages[i+1],f) for i,f in enumerate(links)]
    betti=[cc.build(*s)["betti"] for s in stages]
    rows=[]
    for i,(dims,_) in enumerate(stages):
        f=[mc._identity(d) for d in dims]
        h=[mc._identity(b) for b in betti[i]]
        for j in range(i,len(stages)):
            if j>i:
                f=[mc._multiply(u,v,dims[k]) for k,(u,v) in enumerate(zip(links[j-1],f))]
                h=[mc._multiply(u,v,betti[i][k]) for k,(u,v) in enumerate(zip(steps[j-1]["induced"],h))]
            direct=build(stages[i],stages[j],f)
            palace.require(h==direct["induced"],"induced composition mismatch")
            rows.append({"start":i,"end":j,"ranks":direct["ranks"]})
    return {"betti":betti,"steps":steps,"rank_table":rows}


def verify_persistence(stages,links,certificate):
    palace.require(type(certificate) is dict and
                   palace.encode(certificate)==palace.encode(persistence(stages,links)),
                   "persistence replay mismatch")
    return {"certificate_checked":True,"scientific_status":"UNASSURED"}


def fixture():
    a=[[True,True,False],[True,False,True],[False,True,True]]
    stages=[([3,3,0],[a,[[],[],[]]]),
            ([3,3,1],[a,[[True],[True],[True]]]),
            ([3,3,2],[a,[[True,True],[True,True],[True,True]]])]
    links=[[mc._identity(3),mc._identity(3),[[]]],
           [mc._identity(3),mc._identity(3),[[True],[False]]]]
    return stages,links
