"""Finite F2 chain-pair coordinates and reversible row-operation traces.

Rectangular matrices only, with explicit widths, at most 128 per dimension.
The chain pair is abstract synthetic algebra, not a physical topology model.
"""
import matrix_certificates as mc
import palace


def _sum(a,b):
    return [[x != y for x,y in zip(u,v)] for u,v in zip(a,b)]


def _zero(n,m):
    return [[False]*m for _ in range(n)]


def _row_op(a, op):
    kind,i,j=op
    if kind=="swap":
        a[i],a[j]=a[j],a[i]
    else:
        a[i]=[x != y for x,y in zip(a[i],a[j])]


def row_trace(a,width):
    """Produce a reduced row form and a reversible elementary-operation witness."""
    n,m=mc._dimensions(a,width)
    rows=[row[:] for row in a]
    p=mc._identity(n)
    ops=[]
    pivots=[]
    for j in range(m):
        i=len(pivots)
        if i==n:
            break
        pivot=next((s for s in range(i,n) if rows[s][j]),None)
        if pivot is None:
            continue
        if pivot!=i:
            op=["swap",i,pivot]
            ops.append(op)
            _row_op(rows,op)
            _row_op(p,op)
        for s in range(n):
            if s!=i and rows[s][j]:
                op=["xor",s,i]
                ops.append(op)
                _row_op(rows,op)
                _row_op(p,op)
        pivots.append(j)
    inv=mc._identity(n)
    for op in reversed(ops):
        _row_op(inv,op)
    result={"operations":ops,"reduced":rows,"transform":p,"inverse":inv,"pivots":pivots}
    check_row_trace(a,m,result)
    return result


def check_row_trace(a,width,trace):
    n,m=mc._dimensions(a,width)
    palace.require(type(trace) is dict and set(trace)==
        {"operations","reduced","transform","inverse","pivots"},"invalid row trace fields")
    ops=trace["operations"]
    palace.require(type(ops) is list and len(ops)<=n*min(n,m),"row trace exceeds operation bound")
    for op in ops:
        palace.require(type(op) is list and len(op)==3 and op[0] in ("swap","xor") and
            type(op[1]) is int and type(op[2]) is int and 0<=op[1]<n and
            0<=op[2]<n and op[1]!=op[2],"invalid row operation")
    r,p,v=(trace[key] for key in ("reduced","transform","inverse"))
    mc._shape(r,n,m);mc._shape(p,n,n);mc._shape(v,n,n)
    rows=[row[:] for row in a];expected=mc._identity(n);inverse=mc._identity(n)
    for op in ops:
        _row_op(rows,op);_row_op(expected,op)
    for op in reversed(ops):
        _row_op(inverse,op)
    palace.require((rows,expected,inverse)==(r,p,v),"row operation replay mismatch")
    mul=mc._multiply
    palace.require(mul(p,a,m)==r and mul(v,r,m)==a and
        mul(p,v,n)==mc._identity(n) and mul(v,p,n)==mc._identity(n),"row equivalence mismatch")
    pivots=trace["pivots"]
    palace.require(type(pivots) is list and all(type(j) is int for j in pivots) and
        pivots==sorted(set(pivots)) and len(pivots)<=n and
        all(0<=j<m for j in pivots),"invalid pivot list")
    for i,row in enumerate(r):
        if i<len(pivots):
            j=pivots[i]
            palace.require(next((k for k,b in enumerate(row) if b),None)==j and
                all(r[t][j]==(t==i) for t in range(n)),"invalid reduced pivot")
        else:
            palace.require(not any(row),"nonzero row after pivots")
    return len(pivots)


def build(a,m,d,p):
    """For A:C_k->C_(k-1), D:C_(k+1)->C_k, certify ker A / im D."""
    n,m=mc._dimensions(a,m)
    dm,p=mc._dimensions(d,p)
    palace.require(dm==m,"chain dimension mismatch")
    mul=mc._multiply
    palace.require(mul(a,d,p)==_zero(n,p),"boundary composition is nonzero")
    ca=mc.build(a,m)
    k=ca["nullity"]
    f=mul(ca["kernel_read"],d,p)
    cf=mc.build(f,p)
    s=cf["rank"];h=k-s
    # Complement image columns in the kernel coordinate space. The augmented
    # matrix can have up to 2*k columns, so extend by scanning unit vectors
    # with a bounded bitset independence test instead of calling build on it.
    basis=[sum(int(row[j])<<i for i,row in enumerate(cf["basis"])) for j in range(s)]
    pivots={}
    def insert(col):
        while col:
            j=col.bit_length()-1
            if j not in pivots:
                pivots[j]=col
                return True
            col ^= pivots[j]
        return False
    palace.require(all(insert(col) for col in basis),"dependent boundary coordinates")
    extra=[1<<i for i in range(k) if insert(1<<i)]
    w=mc._rows(basis+extra,k)
    cw=mc.build(w,k)
    palace.require(cw["rank"]==k,"complement failed")
    winv=cw["left_inverse"]
    comp=[row[s:] for row in w]
    j=mul(ca["kernel"],comp,h)
    q=mul(winv[s:],ca["kernel_read"],m)
    lift=mul(mul(cf["section"],winv[:s],k),ca["kernel_read"],m)
    g=mul(ca["section"],ca["left_inverse"],n)
    out={"cycle_split":ca,"boundary_split":cf,"complement":w,"complement_inverse":winv,
         "boundary_coordinates":f,"representatives":j,"quotient_coordinates":q,
         "boundary_lift":lift,"noncycle_lift":g,"betti":h,
         "row_trace":row_trace(a,m)}
    check(a,m,d,p,out)
    return out


def check(a,m,d,p,c):
    n,m=mc._dimensions(a,m)
    dm,p=mc._dimensions(d,p)
    palace.require(dm==m,"chain dimension mismatch")
    palace.require(type(c) is dict and set(c)=={"cycle_split","boundary_split","complement",
        "complement_inverse","boundary_coordinates","representatives","quotient_coordinates",
        "boundary_lift","noncycle_lift","betti","row_trace"},"invalid chain certificate fields")
    mul=mc._multiply
    palace.require(mul(a,d,p)==_zero(n,p),"boundary composition is nonzero")
    ca=c["cycle_split"];mc.check(a,m,ca)
    k=ca["nullity"]
    f=c["boundary_coordinates"];mc._shape(f,k,p)
    palace.require(f==mul(ca["kernel_read"],d,p),"boundary coordinate mismatch")
    cf=c["boundary_split"];mc.check(f,p,cf)
    s=cf["rank"];h=c["betti"]
    palace.require(type(h) is int and h==k-s and h>=0,"invalid homology dimension")
    w,v=c["complement"],c["complement_inverse"]
    mc._shape(w,k,k);mc._shape(v,k,k)
    palace.require([row[:s] for row in w]==cf["basis"] and
        mul(w,v,k)==mc._identity(k) and mul(v,w,k)==mc._identity(k),"invalid complement")
    j,q,l,g=(c[key] for key in ("representatives","quotient_coordinates","boundary_lift","noncycle_lift"))
    for mat,r,col in ((j,m,h),(q,h,m),(l,p,m),(g,m,n)):
        mc._shape(mat,r,col)
    # Bind the output to the split witnesses, then check its independent
    # algebraic identities. This accepts valid certificates, not only one producer.
    palace.require(j==mul(ca["kernel"],[row[s:] for row in w],h) and
        q==mul(v[s:],ca["kernel_read"],m) and
        l==mul(mul(cf["section"],v[:s],k),ca["kernel_read"],m) and
        g==mul(ca["section"],ca["left_inverse"],n),"chain split binding mismatch")
    palace.require(mul(a,j,h)==_zero(n,h) and mul(q,d,p)==_zero(h,p) and
        mul(q,j,h)==mc._identity(h),"homology coordinate identity mismatch")
    palace.require(_sum(_sum(mul(d,l,m),mul(j,q,m)),mul(g,a,m))==mc._identity(m),
        "chain decomposition identity mismatch")
    palace.require(check_row_trace(a,m,c["row_trace"])==ca["rank"],"row and column rank mismatch")
    return {"cycle_dimension":k,"boundary_dimension":s,"betti":h,
            "certificate_checked":True,"python_formally_refined":False,"scientific_status":"UNASSURED"}


def fixtures():
    """Abstract triangle edge cycle, with and without a filling face, and empty pair."""
    a=[[True,True,False],[True,False,True],[False,True,True]]
    return [("unfilled_triangle",a,3,[[],[],[]],0),
            ("filled_triangle",a,3,[[True],[True],[True]],1),
            ("empty_pair",[],0,[],0)]
