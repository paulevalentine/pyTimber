# module to calculate the capacity of timber sections
# Revisions to module
# 15 March 24 udl bending / shear deflection added.


import math
import analysis # beam analysis module


# General class that forms a timber element

class TimberElement:
    ''' General timber class to define common properties '''

    def __init__(self, grade, b, h):

        # assign the material properties of the grade 
        match grade:
            case 'C16':
                self.fmk = 16
                self.ft0k = 8.5
                self.ft90k = 2.2
                self.fc0k = 17
                self.fc90k = 2.2
                self.fvk = 3.2
                self.E0m = 8000
                self.E05 =  5400
                self.Gm = 500

            case 'C24':
                self.fmk = 24
                self.ft0k = 14.5
                self.ft90k = 2.5
                self.fc0k = 21
                self.fc90k = 2.5
                self.fvk= 4
                self.E0m = 11000
                self.E05 = 7400
                self.Gm = 690

            case 'LVL':
                self.fmk = 44
                self.ft0k = 35
                self.ft90k = 0.80
                self.fc0k = 36
                self.fc90k = 6
                self.fvk= 4.1
                self.E0m = 13800
                self.E05 = 11600
                self.Gm = 600


        # assign the geometric properties for the element
        self.b = b
        self.h = h
        self.grade = grade
        self.ival = isec(self.b, self.h)
        self.area = asec(self.b, self.h)
        self.rval = rsec(self.b, self.h)
        self.zval = zsec(self.b, self.h)


        self.gm = 1.3 # assigned as solid timber and the worst case for now


# ---- a class to deal with compression members ------

class strut(TimberElement):
    ''' class to define the axial capacity of an element '''

    def __init__(self, grade, b, h, le, duration, ksys):
        super().__init__(grade, b, h)

        # set the partial factor to 1 if fire condition and modify the strength and stiffness properties to 20%
        if duration == 'fire':
            self.gm = 1
            self.fc0k = 1.25 * self.fc0k
            self.E05 = 1.25 * self.E05 


        self.le = le # effective lenght of the element
        lamy = self.le / self.rval
        lamRel = (lamy / math.pi) * (self.fc0k/self.E05)**0.50
        
        # calculate the strength reduction factor for slenderness
        beta = 0.20 # value adopted for solid timber
        ky = 0.50*(1 + beta*(lamRel - 0.30)+lamRel**2)
        kcy = 1 / (ky + (ky**2 - lamRel**2)**0.50)
        self.kcy = kcy
        self.ksys = ksys

        self.kmod = kmod(duration,self.grade)

        # calculate the axial capacity of the element
        self.Fc0d = (self.kmod * self.fc0k * self.kcy * ksys / self.gm) * self.area * 10**-3

    def bearingCap(self, a):
        ''' calculate the bearing on a strut on the sole plate '''
        self.lef = a + self.b + a
        self.aef = self.lef * self.h
        self.kc90 = 1.25
        self.capBearing = self.fc90k * self.kmod * self.kc90 * self.ksys * self.aef *10**-3 / self.gm
        return self.capBearing
    
    def getAxialCap(self):
        ''' function to return the design axial capacity '''

        print(f'The design axial capacity of the strut = {self.Fc0d:.2f} kN')

    def getBearingCap(self, a):
        f = self.bearingCap(a)
        print(f"The design bearing capacity of the member on the plate = {f:.2f} kN")


# ---- Class to deal with I joists ----

class iStrut(TimberElement):
    ''' class to calculate the axial capacity of an I-Joist '''

    def __init__(self, grade, b,h,hd,le,duration,ksys):
        super().__init__(grade,b,h)

        # amend the standard section properties
        # consider only the properties of the flanges
        self.ival = 2* self.b*self.h**3/12 + 2*self.b*self.h*(hd/2 - h/2)**2
        self.area = 2*self.b*self.h
        self.rval = (self.ival/self.area)**0.50

        self.le = le # effective lenght of the element
        lamy = self.le / self.rval
        lamRel = (lamy / math.pi) * (self.fc0k/self.E05)**0.50
        
        # calculate the strength reduction factor for slenderness
        beta = 0.20 # value adopted for solid timber
        ky = 0.50*(1 + beta*(lamRel - 0.30)+lamRel**2)
        kcy = 1 / (ky + (ky**2 - lamRel**2)**0.50)
        self.kcy = kcy
        self.ksys = ksys

        self.kmod = kmod(duration, self.grade)

        # calculate the axial capacity of the element
        self.Fc0d = (self.kmod * self.fc0k * self.kcy * ksys / self.gm) * self.area * 10**-3

    def bearingCap(self, a, grade):
        ''' calculate the bearing on a strut on the sole plate '''
        self.bearing = TimberElement(grade,self.b,self.h) # propoerties of the bearing member
        self.lef = a + self.b + a
        self.aef = self.lef * (self.h*2)
        self.kc90 = 1.25
        self.capBearing = self.bearing.fc90k * self.kmod * self.kc90 * self.ksys * self.aef *10**-3 / self.gm
        return self.capBearing
       
    def getAxialCap(self):
        ''' function to return the design axial capacity '''

        print(f'The design axial capacity of the strut = {self.Fc0d:.2f} kN')

    def getBearingCap(self, a, grade):
        f = self.bearingCap(a, grade)
        print(f"The design bearing capacity of the member on the {grade} plate = {f:.2f} kN")

# --- CLASS TO DEAL WITH JOIST CALCULATIONS ---

class joist(TimberElement):
    ''' class to design a floor joist '''

    def __init__(self, grade, b, h, le, ksys, kcr):
        super().__init__(grade, b, h)
        
        self.khmod = kh(self.h)
        self.kcrc = kcr
        self.ksys = ksys

    # calculate the bending and shear capacity of a joist
       
    def joistCap(self,duration):
        ''' calculate the bending and shear capacity of the joist '''
        # assuming the joist is fully restrained for the sheathing
        self.kmod = kmod(duration)
        self.mCap = self.zval * self.kmod * self.khmod * self.fmk * self.ksys/ self.gm * 10**-6 # kNm
        self.vCap = (self.area)/1.5 * self.fvk * self.ksys * self.kmod / self.gm * 10**-3 # kN

    # calculation to return ULS loading on a joist
    
    def ulsJoistLoading(self,gk, qk,  psi, cc):
        ''' calculate the uls loading conditions for the joist '''
        self.ulsUdlMed = (1.35*gk + 1.5*qk)*cc
        self.ulsUdlPerm = (1.35 * gk + 1.5 * psi * qk)*cc

    # calculation for the UDL deflection of a joist

    def joistUDLdeflection(self, w, l):
        ''' l is in m, w is in kN/m '''
        ls = l * 10**3

        # bending deflecttion
        dm = (5 * w * ls**4) / (384 * self.E0m * self.ival)
        print(f"Bending deflection = {dm:.2f} mm")

        # shear deflection
        kform = 1.20
        dv = 5 * w * ls**2 / (8 * self.Gm * self.area)
        print(f"Shear deflection = {dv:.2f} mm")

        # total final deflection

        dt = dm + dv
        print(f"Total deflection = {dt:.2f} mm")
        return dt


    def slsJoistLoading(self, gk, qk, psi, kdef, cc):
        ''' calculate the sls including creep '''
        self.instw = (gk + qk) * cc
        self.creepw = (gk + psi * qk)*kdef*cc
        self.finalw = self.instw + self.creepw

    def pointLoadCheck(self, span, winst, cc):
        ''' vibration check for the joist '''

        if span*10**3 <= 4000:
            aLim = 1.8
        else:
            aLim = 16500 / (span*10**3)**1.1

        EIb = 3000 * 1000 * 22**3 / 12 + 2000 * 1000 * 10**3 / 12
        self.kDist = max(0.38 - 0.08 * math.log(14 * EIb / (cc*10**3)**4),0.30)
        self.kamp = 1.05 # for solid timber
        self.winsq = (1000 * self.kDist * (span*10**3)**3 * self.kamp) / (48 * self.E0m * self.ival)

        beam = analysis.beam(span)
        d = beam.ssUdlDeflection(winst, self.ival,self.area,self.E0m,self.Gm)
        f1 = 18 / d**0.5

        print(f"The unit load distribution factor is taken as {self.kDist:.2f}")
        print(f"The unit load deflection limit = {aLim:.2f} mm")
        print(f"The unit load deflection = {self.winsq:.2f} mm")
        print(f"The estimated natural frequency = {f1:.2f} Hz")


# -------------------------------
# --- Print functions ---
    
   
    def getJoistCap(self,duration):
        
        self.joistCap(duration)

        print(f"Design bending capacity from a {self.b}x{self.h} joist = {self.mCap:.2f} kNm")

        print(f"Design shear capacity from a {self.b}x{self.h} joist = {self.vCap:.2f} kN")

# ---- internal functions for factors ------

def kmod(duration, grade='C24'):
    ''' assign the kmod factor for the load duration '''
    ''' Solid timber only defined at present '''

    kmod = 0 # assign a conservative default parameter
    
    match grade:
        case 'C16':
            match duration:
                case 'permanent':
                    kmod = 0.60
                case 'long':
                    kmod = 0.70
                case 'medium':
                    kmod = 0.80
                case 'short':
                    kmod = 0.90
                case 'instant':
                    kmod = 1.1
                case 'fire':
                    kmod = 1
        case 'C24':
            match duration:
                case 'permanent':
                    kmod = 0.60
                case 'long':
                    kmod = 0.70
                case 'medium':
                    kmod = 0.80
                case 'short':
                    kmod = 0.90
                case 'instant':
                    kmod = 1.1
                case 'fire':
                    kmod = 1
        case 'LVL':
            match duration:
                case 'permanent':
                    kmod = 0.60
                case 'long':
                    kmod = 0.70
                case 'medium':
                    kmod = 0.80
                case 'short':
                    kmod = 0.90
                case 'instant':
                    kmod = 1.1
    return kmod

# ---- internal functions for geometric properties ----

def isec (b,h):
    ''' calculate the second moment of area for a section ''' 
    val = b*h**3/12
    return val

def zsec(b,h):
    ''' calculate the section modulus of a rectangular section '''
    val = b*h**2/6
    return val

def asec (b,h):
    ''' calculate the area of the section '''
    val = b*h
    return val

def rsec(b,h):
    ''' calculate the radius of gyration '''
    a = isec(b,h)
    b = asec(b,h)
    val = (a/b)**0.50
    return val

# --- Internal functions for k factors ---

def kh(h):
    ''' calculate kh for solid timber '''
    k = min((150/h)**0.20,1.3)
    return k
