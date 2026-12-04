"""Bounded, polynomial-size GF(2) split certificates for synthetic evidence matrices.

Producer and independent algebraic checker use different representations.
This is not a verified extraction of the Lean proof or a physical model.
"""
import palace

MAX_DIMENSION = 128


def _shape(rows, height, width):
    palace.require(type(rows) is list and len(rows) == height and
                   all(type(row) is list and len(row) == width and
                       all(type(v) is bool for v in row) for row in rows),
                   "invalid Boolean matrix shape")


def _dimensions(a, width):
    palace.require(type(width) is int and 0 <= width <= MAX_DIMENSION and
                   type(a) is list and len(a) <= MAX_DIMENSION,
                   "matrix dimension exceeds bounds")
    _shape(a, len(a), width)
    return len(a), width


def _rows(columns, height):
    return [[bool(col & (1 << i)) for col in columns] for i in range(height)]


def _identity(n):
    return [[i == j for j in range(n)] for i in range(n)]


def _multiply(a, b, width):
    # Checker: direct scalar GF(2) dot products, not the producer's bitset elimination.
    return [[bool(sum(x and row[j] for x, row in zip(left, b)) % 2)
             for j in range(width)] for left in a]


def build(a, width):
    """Select original independent columns, with an explicit split certificate."""
    n, m = _dimensions(a, width)
    columns = [sum(int(a[i][j]) << i for i in range(n)) for j in range(m)]
    pivots = {}
    selected = []
    free = []
    coeffs = []
    relations = []
    for j, col in enumerate(columns):
        value, coeff = col, 0
        while value:
            bit = value.bit_length() - 1
            if bit not in pivots:
                pivots[bit] = (value, coeff ^ (1 << j))
                selected.append(j)
                coeff = 1 << j
                break
            v, c = pivots[bit]
            value ^= v
            coeff ^= c
        if not value:
            free.append(j)
            relations.append((1 << j) ^ coeff)
        coeffs.append(coeff)
    r, k = len(selected), len(free)
    b = [[row[j] for j in selected] for row in a]
    c = [[bool(coeff & (1 << j)) for coeff in coeffs] for j in selected]
    s = [[i == j for j in selected] for i in range(m)]
    kernel = _rows(relations, m)
    q = [[i == j for i in range(m)] for j in free]
    # Row-reduce the selected independent columns while retaining row operations.
    aug = [sum(int(x) << j for j, x in enumerate(row)) | (1 << (r+i))
           for i, row in enumerate(b)]
    for j in range(r):
        pivot = next((i for i in range(j, n) if aug[i] & (1 << j)), None)
        palace.require(pivot is not None, "selected columns are dependent")
        aug[j], aug[pivot] = aug[pivot], aug[j]
        for i in range(n):
            if i != j and aug[i] & (1 << j):
                aug[i] ^= aug[j]
    l = [[bool(aug[i] & (1 << (r+j))) for j in range(n)] for i in range(r)]
    cert = {"rank": r, "nullity": k, "selected": selected, "free": free,
            "basis": b, "coordinates": c, "left_inverse": l, "section": s,
            "kernel": kernel, "kernel_read": q,
            "decode": [u+v for u,v in zip(s,kernel)],
            "encode": c+q, "boundary_blocks": [row+[False]*k for row in b]}
    check(a, m, cert)
    return cert


def check(a, width, cert):
    """Verify the full split using exact identities, without re-running elimination."""
    n, m = _dimensions(a, width)
    keys = {"rank","nullity","selected","free","basis","coordinates","left_inverse",
            "section","kernel","kernel_read","decode","encode","boundary_blocks"}
    palace.require(type(cert) is dict and set(cert) == keys, "invalid split certificate fields")
    r,k = cert["rank"],cert["nullity"]
    palace.require(type(r) is int and type(k) is int and 0 <= r <= min(n,m)
                   and k == m-r, "invalid rank/nullity")
    selected,free=cert["selected"],cert["free"]
    palace.require(type(selected) is list and type(free) is list and
                   len(selected)==r and len(free)==k and
                   all(type(j) is int for j in selected+free) and
                   selected==sorted(selected) and free==sorted(free) and
                   sorted(selected+free)==list(range(m)), "invalid pivot partition")
    for key,h,w in (("basis",n,r),("coordinates",r,m),("left_inverse",r,n),
                    ("section",m,r),("kernel",m,k),("kernel_read",k,m),
                    ("decode",m,m),("encode",m,m),("boundary_blocks",n,m)):
        _shape(cert[key],h,w)
    b,c,l,s,ker,q,t,u,bb=(cert[key] for key in ("basis","coordinates","left_inverse",
        "section","kernel","kernel_read","decode","encode","boundary_blocks"))
    palace.require(b==[[row[j] for j in selected] for row in a], "basis selection mismatch")
    palace.require(s==[[i==j for j in selected] for i in range(m)], "section mismatch")
    palace.require(q==[[i==j for i in range(m)] for j in free], "kernel reader mismatch")
    palace.require(t==[x+y for x,y in zip(s,ker)] and u==c+q and
                   bb==[row+[False]*k for row in b], "split block mismatch")
    for left,right,w,target,label in (
        (b,c,m,a,"factorization"),(l,b,r,_identity(r),"left inverse"),
        (c,s,r,_identity(r),"right inverse"),
        (a,ker,k,[[False]*k for _ in range(n)],"kernel"),
        (q,ker,k,_identity(k),"kernel coordinates"),
        (t,u,m,_identity(m),"decode encode"),(u,t,m,_identity(m),"encode decode"),
        (a,t,m,bb,"boundary blocks")):
        palace.require(_multiply(left,right,w)==target, label+" mismatch")
    return {"rank":r,"nullity":k,"certificate_checked":True,
            "python_formally_refined":False,"scientific_status":"UNASSURED"}
