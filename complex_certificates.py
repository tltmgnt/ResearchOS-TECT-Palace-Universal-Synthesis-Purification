"""Finite bounded F2 chain complexes, synthetic evidence algebra only."""
import chain_certificates as cc
import matrix_certificates as mc
import palace

MAX_DEGREES = 16
MAX_TOTAL_DIMENSION = 256


def _validate(dimensions, maps):
    palace.require(type(dimensions) is list and 1 <= len(dimensions) <= MAX_DEGREES
        and all(type(d) is int and 0 <= d <= mc.MAX_DIMENSION for d in dimensions)
        and sum(dimensions) <= MAX_TOTAL_DIMENSION, "invalid complex dimensions")
    palace.require(type(maps) is list and len(maps)==len(dimensions)-1,
        "invalid boundary inventory")
    for k, a in enumerate(maps, 1):
        mc._shape(a, dimensions[k-1], dimensions[k])
    for k in range(1,len(maps)):
        palace.require(not any(any(row) for row in mc._multiply(maps[k-1],maps[k],dimensions[k+1])),
            "nonzero consecutive boundary composition")


def pair(dimensions,maps,k):
    m=dimensions[k]
    a=maps[k-1] if k else []
    p=dimensions[k+1] if k+1<len(dimensions) else 0
    d=maps[k] if k<len(maps) else [[] for _ in range(m)]
    return a,m,d,p


def build(dimensions,maps):
    _validate(dimensions,maps)
    degrees=[cc.build(*pair(dimensions,maps,k)) for k in range(len(dimensions))]
    betti=[c["betti"] for c in degrees]
    ranks=[c["cycle_split"]["rank"] for c in degrees]+[0]
    out={"degrees":degrees,"betti":betti,"ranks":ranks,
         "euler_chain":sum((-1)**k*d for k,d in enumerate(dimensions)),
         "euler_homology":sum((-1)**k*b for k,b in enumerate(betti))}
    check(dimensions,maps,out)
    return out


def check(dimensions,maps,c):
    _validate(dimensions,maps)
    palace.require(type(c) is dict and set(c)=={"degrees","betti","ranks","euler_chain","euler_homology"},
        "invalid complex certificate fields")
    ds=c["degrees"]
    palace.require(type(ds) is list and len(ds)==len(dimensions),"invalid degree certificate inventory")
    rows=[cc.check(*pair(dimensions,maps,k),v) for k,v in enumerate(ds)]
    ranks=[dimensions[k]-v["cycle_dimension"] for k,v in enumerate(rows)]+[0]
    betti=[v["betti"] for v in rows]
    palace.require(type(c["ranks"]) is list and type(c["betti"]) is list and
        all(type(x) is int for x in c["ranks"]+c["betti"]) and
        c["ranks"]==ranks and c["betti"]==betti,"complex summary mismatch")
    palace.require(ranks[0]==ranks[-1]==0,"nonzero endpoint rank")
    for k,v in enumerate(rows):
        palace.require(v["boundary_dimension"]==ranks[k+1],"adjacent boundary rank mismatch")
        palace.require(dimensions[k]==ranks[k]+ranks[k+1]+betti[k],"degree rank balance mismatch")
    chi=sum((-1)**k*d for k,d in enumerate(dimensions))
    hb=sum((-1)**k*b for k,b in enumerate(betti))
    palace.require(type(c["euler_chain"]) is int and type(c["euler_homology"]) is int and
        chi==hb==c["euler_chain"]==c["euler_homology"],"Euler mismatch")
    return {"betti":betti,"ranks":ranks,"euler":chi,"certificate_checked":True,
            "python_formally_refined":False,"scientific_status":"UNASSURED"}


def fixtures():
    a=[[True,True,False],[True,False,True],[False,True,True]]
    return [("circle",[3,3],[a]),
            ("disk",[3,3,1],[a,[[True],[True],[True]]]),
            ("double_face",[3,3,2],[a,[[True,True],[True,True],[True,True]]]),
            ("empty",[0],[])]
