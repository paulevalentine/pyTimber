
import math

class TimberConnection:
    """ 
    class to calculation the lateral and axial capacity of timber connections
    """
    
    def __init__(self, pk, d, dh, MyRk, faxk, fheadk, t_head, t_point, kmod, nef, gm):
        self.pk = pk
        self.d = d
        self.dh= dh 
        self.MyRk = MyRk
        self.faxk = faxk
        self.fheadk = fheadk
        self.t_head = t_head
        self.t_point = t_point
        self.kmod = kmod
        self.nef = nef
        self.gm = gm
        
        self.fhk1 = 0.082 * pk * d**-0.30
        self.fhk2 = self.fhk1


class Nail_Connection(TimberConnection):
    def __init__(self, pk, d, dh, MyRk, faxk, fheadk, t_head, t_point, kmod, nef, gm):
        """ Design of nailed connection """
        super().__init__(pk, d, dh, MyRk, faxk, fheadk, t_head, t_point, kmod, nef, gm)

          

    def withdrawl_capacity(self):
        """ axial capacity of a nail """
        # f1 and f2 made an property of the class in 22/08/23

        self.f1 = self.faxk * self.d * self.t_point 
        self.f2 = self.fheadk * self.dh**2
        FaxRk = min(self.f1,self.f2)
        print(f'Characteristic withdrawal capacity of nail = {FaxRk:.2f} N')
        Faxd = FaxRk * self.kmod * self.nef / self.gm
        print(f"Design withdrawal capacity of nail = {Faxd:.2f} N")
        return FaxRk, Faxd

    def lateral_capacity(self, a):
        """ lateral capacity of a nail """ 
        b = self.fhk2 / self.fhk1
        FvRk1 = self.fhk1 * self.t_head * self.d
        FvRk2 = self.fhk2 * self.t_point * self.d

        FvRk3 = (self.fhk1 * self.t_head * self.d)/(1+b) * (b + 2*b**2 * (1 + self.t_point / self.t_head + (self.t_point / self.t_head)**2) + b**3 * (self.t_point / self.t_head)**2)**0.5 - b * (1 + self.t_point / self.t_head)
        FvRk4 = 1.05 * (self.fhk1 * self.t_head * self.d) / (2 + b) * ((2 * b * (1 + b) + (4 * b * (2 + b) * self.MyRk)/(self.fhk1 * self.d * self.t_head**2))**0.50 -b)
        FvRk5 = 1.05 * (self.fhk1 * self.t_point * self.d) / (1 + 2 * b) * ((2 * b**2 * (1 + b) + (4 * b * (1 + 2 * b) * self.MyRk)/(self.fhk1 * self.d * self.t_point**2))**0.50 -b)
        FvRk6 = 1.15 * ((2 * b) / (1 + b))**0.50 * (2 * self.MyRk * self.fhk1 * self.d)**0.50

        FvRk7 = min(FvRk3, FvRk4, FvRk5, FvRk6)

        # calcualte the axial withdrawl capacity
        
        Faxk, Faxd = self.withdrawl_capacity()
        Rope = Faxk / 4

        if Rope > a * FvRk7:
            Rp = a * FvRk7
        else:
            Rp = Rope

        FvRk8 = FvRk7 + Rp

        FvRkCap = min(FvRk1, FvRk2, FvRk8)
        FvRd = FvRkCap * self.kmod / self.gm

        print(f'Chatacteristic shear capacity of fixing = {FvRkCap:.2f} N')
        print(f"Design shear capacity of fixing = {FvRd:.2f} N")
        return FvRkCap, FvRd

    def lateral_capacity_steel(self, a):
        """ lateral capacity for a thin steel plate """
        Faxk, Faxd = self.withdrawl_capacity()
       
        FvRk1 = 0.4 * self.fhk2 * self.t_point * self.d
        FvRk2 = 1.15 * (2 * self.MyRk * self.fhk2 * self.d)**0.50        
        Rope = Faxk / 4

        if Rope > a * FvRk2:
            Rp = a * FvRk7
        else:
            Rp = Rope

        FvRk3 = FvRk2 + Rp

        FvRk = min(FvRk1, FvRk3)
        FvRd = FvRk * self.kmod / self.gm

        print(f'Chatacteristic shear capacity of steel plate fixing = {FvRk:.2f} N')
        print(f"Design shear capacity of steel plate fixing = {FvRd:.2f} N")
        return FvRk, FvRd



class Screw_Connection(TimberConnection):
    def __init__(self, pk, d, dh, MyRk, fheadk, t_head, t_point, kmod, nef, gm):
        """ Design of nailed connection """
        super().__init__(pk, d, dh, MyRk, 0, fheadk, t_head, t_point, kmod, nef, gm)

        """ axial capacity of a nail """
        self.faxk = 0.52 * self.d**-0.5 * self.t_point**-0.1 * self.pk**0.80 
 
    def withdrawl_capacity(self, alpha):
        """ axial capacity of a nail """
        """ the module currently assumes that the densities are the same """
        a = alpha * math.pi / 180 # conver angle to the grain to radians
        f1 = (self.nef * self.faxk * self.d * self.t_point * 1)/(1.2 * (math.cos(a))**2 + (math.sin(a))**2)
        f2 = self.fheadk * self.dh**2
        FaxRk = min(f1,f2)
        Faxd = FaxRk * self.kmod * self.nef / self.gm
        Fpsd = f1 * self.kmod * self.nef / self.gm # design withdrawal of pointside 
        return FaxRk, Faxd, Fpsd

    def get_axial_capacity(self, alpha):
        ''' print function to give the lateral capacity of the fixing '''
        FaxRk, Faxd, Fpsd = self.withdrawl_capacity(alpha)
        print(f'Characteristic withdrawal capacity of screw = {FaxRk:.2f} N')
        print(f"Design withdrawal capacity of screw = {Faxd:.2f} N")


    def lateral_capacity(self, a):
        """ lateral capacity of a nail """ 
        b = self.fhk2 / self.fhk1
        FvRk1 = self.fhk1 * self.t_head * self.d
        FvRk2 = self.fhk2 * self.t_point * self.d

        FvRk3 = (self.fhk1 * self.t_head * self.d)/(1+b) * (b + 2*b**2 * (1 + self.t_point / self.t_head + (self.t_point / self.t_head)**2) + b**3 * (self.t_point / self.t_head)**2)**0.5 - b * (1 + self.t_point / self.t_head)
        FvRk4 = 1.05 * (self.fhk1 * self.t_head * self.d) / (2 + b) * ((2 * b * (1 + b) + (4 * b * (2 + b) * self.MyRk)/(self.fhk1 * self.d * self.t_head**2))**0.50 -b)
        FvRk5 = 1.05 * (self.fhk1 * self.t_point * self.d) / (1 + 2 * b) * ((2 * b**2 * (1 + b) + (4 * b * (1 + 2 * b) * self.MyRk)/(self.fhk1 * self.d * self.t_point**2))**0.50 -b)
        FvRk6 = 1.15 * ((2 * b) / (1 + b))**0.50 * (2 * self.MyRk * self.fhk1 * self.d)**0.50

        FvRk7 = min(FvRk3, FvRk4, FvRk5, FvRk6)

        # calcualte the axial withdrawl capacity
        
        Faxk, Faxd, Fpsd = self.withdrawl_capacity(a)
        Rope = Faxk / 4

        if Rope > a * FvRk7:
            Rp = a * FvRk7
        else:
            Rp = Rope

        FvRk8 = FvRk7 + Rp

        FvRkCap = min(FvRk1, FvRk2, FvRk8)
        FvRd = FvRkCap * self.kmod / self.gm

        print(f'Chatacteristic shear capacity of fixing = {FvRkCap:.2f} N')
        print(f"Design shear capacity of fixing = {FvRd:.2f} N")
        return FvRkCap, FvRd

    def lateral_capacity_steel(self, a, alpha, thickParameter):
        # the thick parameter deterimines the equations to be used
        if thickParameter ==1:
            """ lateral capacity for a thin steel plate """
            Faxk, Faxd, Fpsd = self.withdrawl_capacity(alpha)
       
            FvRk1 = 0.4 * self.fhk2 * self.t_point * self.d
            FvRk2 = 1.15 * (2 * self.MyRk * self.fhk2 * self.d)**0.50        
            Rope = Faxk / 4

            if Rope > a * FvRk2:
                Rp = a * FvRk7
            else:
                Rp = Rope

            FvRk3 = FvRk2 + Rp

            FvRk = min(FvRk1, FvRk3)
            FvRd = FvRk * self.kmod / self.gm

            print(f'Chatacteristic shear capacity of steel plate fixing = {FvRk:.2f} N')
            print(f"Design shear capacity of steel plate fixing = {FvRd:.2f} N")
            return FvRk, FvRd
        
        if thickParameter ==0:
            Faxk, Faxd, Fpsd = self.withdrawl_capacity(alpha)
       
            FvRk1 = self.fhk2 * self.t_point * self.d
            FvRk2 = 2.3 * (2 * self.MyRk * self.fhk2 * self.d)**0.50


            Rope = Faxk / 4

            if Rope > a * FvRk2:
                Rp = a * FvRk7
            else:
                Rp = Rope

            FvRk3 = FvRk2 + Rp

            FvRk4 = FvRk1 * ((2 + (4*self.MyRk/(self.fhk2*self.d*self.t_point**2)))**0.50 - 1) + Rp

            FvRk = min(FvRk1, FvRk3, FvRk4)
            FvRd = FvRk * self.kmod / self.gm

            print(f'Chatacteristic shear capacity of steel plate fixing = {FvRk:.2f} N')
            print(f"Design shear capacity of steel plate fixing = {FvRd:.2f} N")
            return FvRk, FvRd


 # ----- General functions -------

 # book properties for nails

def nail_faxk(pk):
        faxk = 20*10**-6*pk**2
        return faxk

def nail_fheadk(pk):
        fheadk = 70*10**-6*pk**2
        return fheadk
