"""Finite forward persistence barcode rank certificates over F2.

Closed discrete intervals [birth, last] are multiplicity summaries, not
certificates of interval-module basis isomorphisms. No physical inference.
"""
import homology_maps as hm
import complex_certificates as cc
import palace


def _table(betti, rows):
    palace.require(type(betti) is list and 1<=len(betti)<=hm.MAX_STAGES,
                   "invalid stage inventory")
    n=len(betti)
    palace.require(type(betti[0]) is list and 1<=len(betti[0])<=cc.MAX_DEGREES,
                   "invalid degree inventory")
    d=len(betti[0])
    palace.require(all(type(b) is list and len(b)==d and
        all(type(v) is int and 0<=v<=128 for v in b) for b in betti),
        "invalid Betti inventory")
    palace.require(type(rows) is list and len(rows)==n*(n+1)//2,"invalid rank inventory")
    table={}
    expected=[(i,j) for i in range(n) for j in range(i,n)]
    for row,(i,j) in zip(rows,expected):
        palace.require(type(row) is dict and set(row)=={"start","end","ranks"} and
            type(row["start"]) is int and type(row["end"]) is int and
            (row["start"],row["end"])==(i,j),"invalid rank row")
        ranks=row["ranks"]
        palace.require(type(ranks) is list and len(ranks)==d and
            all(type(r) is int and 0<=r<=min(betti[i][k],betti[j][k])
                for k,r in enumerate(ranks)),"rank outside dimensions")
        if i==j:
            palace.require(ranks==betti[i],"rank diagonal mismatch")
        table[i,j]=ranks
    return n,d,table


def _rho(table,n,k,i,j):
    return 0 if i<0 or j>=n else table[i,j][k]


def reconstruct(betti,rows):
    n,d,table=_table(betti,rows)
    intervals=[]
    for k in range(d):
        for i in range(n):
            for j in range(i,n):
                count=(_rho(table,n,k,i,j)-_rho(table,n,k,i-1,j)
                       -_rho(table,n,k,i,j+1)+_rho(table,n,k,i-1,j+1))
                palace.require(count>=0,"negative interval multiplicity")
                if count:
                    intervals.append({"degree":k,"birth":i,"last":j,"multiplicity":count})
    check(betti,rows,intervals)
    return intervals


def check(betti,rows,intervals):
    n,d,table=_table(betti,rows)
    palace.require(type(intervals) is list and len(intervals)<=d*n*(n+1)//2,
                   "invalid interval inventory")
    previous=(-1,-1,-1)
    for row in intervals:
        palace.require(type(row) is dict and set(row)=={"degree","birth","last","multiplicity"} and
                       all(type(v) is int for v in row.values()),"invalid interval fields")
        k,i,j,c=(row[key] for key in ("degree","birth","last","multiplicity"))
        palace.require(0<=k<d and 0<=i<=j<n and 1<=c<=128 and
                       previous<(k,i,j),"invalid interval bounds or order")
        previous=(k,i,j)
    # Independently sum interval coverage, rather than reuse the mixed difference.
    for (i,j),ranks in table.items():
        observed=[0]*d
        for row in intervals:
            if row["birth"]<=i and j<=row["last"]:
                observed[row["degree"]]+=row["multiplicity"]
        palace.require(observed==ranks,"interval rank reconstruction mismatch")
    return {"rank_roundtrip_checked":True,"interval_basis_isomorphism_checked":False}


def build(stages,links):
    persistence=hm.persistence(stages,links)
    intervals=reconstruct(persistence["betti"],persistence["rank_table"])
    return {"persistence":persistence,"intervals":intervals,
            "endpoint_convention":"closed_discrete_observation_window",
            "scientific_status":"UNASSURED"}


def verify(stages,links,c):
    palace.require(type(c) is dict and set(c)=={"persistence","intervals",
        "endpoint_convention","scientific_status"},"invalid barcode certificate")
    palace.require(c["endpoint_convention"]=="closed_discrete_observation_window"
                   and c["scientific_status"]=="UNASSURED","invalid barcode status")
    hm.verify_persistence(stages,links,c["persistence"])
    p=c["persistence"]
    result=check(p["betti"],p["rank_table"],c["intervals"])
    palace.require(c["intervals"]==reconstruct(p["betti"],p["rank_table"]),
                   "noncanonical barcode")
    return {**result,"scientific_status":"UNASSURED"}
