
# ---- basic functions ----
# ---- For use where openings do not occur ----

def opendingReduction(openingLength, opengingHeight):
    ''' 
    function to calcualte the reduction factors for
    a panel with an opening '''

    print("This does nothing yet")

def diaphragmCapacity(fixCap1, fixSpace1, fixCap2, fixSpace2, kComb):
    ''' in kN/m for cap and spacing in kN and m '''
    fpd1 = 1.2 * fixCap1 * (1 + 2.5 * fixSpace1) / fixSpace1
    fpd2 = 1.2 * fixCap2 * (1 + 2.5 * fixSpace2) / fixSpace2
    fpdt = fpd1 + kComb * fpd2
    return fpdt

def fixAxialCap (faxk, fheadk, d, dh, t2, kmod, gm):
    f1 = faxk * d * t2
    f2 = fheadk * dh**2
    fk = min(f1,f2)
    fd = fk * kmod * 10**-3 / gm
    return fk, fd

def fixShearCap(t1,t2,d, MyRk, FaxRk, a, pk, nef, preDrill, kmod, gm):
    ''' calculate the lateral capacity of the base fixings '''
    if preDrill == 0:
        fhk = 0.082 * pk *  d**-0.30
    else:
        fhk = 0.082*(1-0.01*d)*pk

    fhk1 = fhk # assumes the same material for the two timber elements
    fhk2 = fhk
    b = fhk2 / fhk1

    FvRk1 = fhk1 * t1 * d
    FvRk2 = fhk2 * t2 * d

    FvRk3 = (fhk1 * t1 * d)/(1+b) * (b + 2*b**2 * (1 + t2 / t1 + (t2 / t1)**2) + b**3 * (t2 / t1)**2)**0.5 - b * (1 + t2 / t1)
    FvRk4 = 1.05 * (fhk1 * t1 * d) / (2 + b) * ((2 * b * (1 + b) + (4 * b * (2 + b) * MyRk)/(fhk1 * d * t1**2))**0.50 -b)
    FvRk5 = 1.05 * (fhk1 * t2 * d) / (1 + 2 * b) * ((2 * b**2 * (1 + b) + (4 * b * (1 + 2 * b) * MyRk)/(fhk1 * d * t2**2))**0.50 -b)
    FvRk6 = 1.15 * ((2 * b) / (1 + b))**0.50 * (2 * MyRk * fhk1 * d)**0.50

    FvRk7 = min(FvRk3, FvRk4, FvRk5, FvRk6)

    Rope = FaxRk / 4

    if Rope > a * FvRk7:
        Rp = a * FvRk7
    else:
        Rp = Rope

    FvRk8 = FvRk7 + Rp

    FvRkCap = min(FvRk1, FvRk2, FvRk8)
    FvRd = FvRkCap * kmod / gm

    return FvRkCap, FvRd



def baseAxialCap (faxk, fheadk, d, t2, kmod, gm, space):
    ''' calculate the withdrawal capacity of the base fixing per m '''
    fk, fd = fixAxialCap (faxk, fheadk, d, t2, kmod, gm)
    Fk = fk / space
    Fd = fd / space
    return Fk. Fd

def baseShearCap(t1,t2,d, dh, MyRk, faxk, fheadk, a, pk, nef, preDrill, kmod, gm, space):
    ''' calcualte the design shear strength per m for the diaphragm '''
    FaxRk, FaxRd = fixAxialCap(faxk, fheadk, d, dh, t2, kmod, gm)
    fk, fd = fixShearCap(t1,t2,d,MyRk,FaxRk,a,pk,nef,preDrill,kmod,gm)
    f = fd * 1/space * 10**-3
    return f

def kwi(selfWeight, length, height, loadAbove, holdDownForce, topMoment, fwd, fpdt):
    ''' calcualte the overturning reduction factor '''
    udl = selfWeight * length + loadAbove
    stabMoment = udl * length**2/2 + length * holdDownForce
    Mdstbn = stabMoment - topMoment
    
    u = min (1, 1.1 * fwd / fpdt)

    kiwBasic = (1 +(height/(u*length))**2 + (2*Mdstbn)/(u*fpdt*length**2))**0.50 - height/(u*length)
    
    if kiwBasic > 1:
        kiw = 1
    else:
        kiw = kiwBasic
    return kiw

def shearCap(length, height, kiw, fpdt, kComb):
    ''' calculate the shear capacity of a racking panel '''
    fwLim = 8*(1+kComb) * (length/height)
    fwa = kiw * fpdt
    fw = min(fwa,fwLim)
    cap = length * fw
    return cap


def leeStudForce(shear, length, height, w, holdDownForce):
    ''' calculate the axial force in a leeward stud in the panel '''
    baseMoment = shear * height
    stabMoment = w * length**2/2 +  holdDownForce * length
    verticalLoad = w * length + holdDownForce
    Flee = 0.80 * verticalLoad * ((baseMoment / stabMoment) + 0.6 / length)
    return Flee
