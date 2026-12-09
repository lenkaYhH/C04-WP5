"""WP5 Chapter 4: main structural shell sizing (Group C04).

Sizes the wall thickness t1 of the main structural shell for buckling under the
launch loads, with and without internal pressure, using the WP5 reader
equations (4.1)-(4.4). The shell mass is fed back into the spacecraft mass until
the thickness converges. The AE1222-II empirical cylinder buckling formula is
included for the comparison in Section 4.4, and sets the final design thickness.
"""
import numpy as np

g = 9.81
R, L = 0.4685, 2.0                 # shell radius and length [m] (Chapter 3)
M_WP2 = 1119.07                    # wet mass with margins, WP2 Table 3.1 [kg]
M_SHELL_WP2 = 2*np.pi*R*0.0025*L*2810   # WP2 shell, 2.5 mm Al 7075-T6 [kg]
M_OTHER = M_WP2 - M_SHELL_WP2      # everything except the shell [kg]
N_AX, N_LAT = 11.0, 7.5            # launch load factors [g] (SHELL-01)
SF_ULT, SF_YLD = 2.0, 1.25         # safety factors (Table 2.2)
P_STRENGTH, P_BUCKLING = 5e5, 4e5  # pressure difference [Pa] (AS-04)

MATERIALS = {   # ASM data sheets
    "Al 7075-T6": dict(E=71.7e9,  nu=0.33,  rho=2810, sy=503e6, su=572e6),
    "Ti-6Al-4V":  dict(E=113.8e9, nu=0.342, rho=4430, sy=880e6, su=950e6),
}

def applied_stress(t, m):
    """Design compressive stress: axial load plus base bending moment (AS-02, AS-10)."""
    P = m*g*N_AX
    M = m*g*N_LAT*L/2
    return SF_ULT*(P/(2*np.pi*R*t) + M/(np.pi*R**2*t))

def euler_stress(mat):
    """Reader eq. 4.1 with I/A = R^2/2 for a thin-walled tube."""
    return np.pi**2*mat["E"]*R**2/(2*L**2)

def shell_buckling_stress(t, mat, p):
    """Reader eqs. 4.2-4.4, with lambda chosen to minimise k."""
    E, nu = mat["E"], mat["nu"]
    Q = p/E*(R/t)**2
    c = 12*L**4*(1-nu**2)/(np.pi**4*R**2*t**2)
    lam = np.sqrt(c)               # minimises k = lam + c/lam
    k = lam + c/lam
    factor = 1.983 - 0.983*np.exp(-23.14*Q)
    return factor*k*np.pi**2*E/(12*(1-nu**2))*(t/L)**2

def ae1222_stress(t, mat):
    """Empirical cylinder buckling stress from AE1222-II (Lecture 2, Tutorial 2)."""
    return mat["E"]*(9*(t/R)**1.6 + 0.16*(t/L)**1.3)

def classical_stress(t, mat):
    """Buckling stress of a perfect cylinder (reader method with the lowest k, no pressure)."""
    return mat["E"]*t/(R*np.sqrt(3*(1-mat["nu"]**2)))

def shell_mass(t, mat, caps):
    m = 2*np.pi*R*t*L*mat["rho"]
    if caps:                       # two hemispherical caps, same thickness (AS-12)
        m += 2*2*np.pi*R**2*t*mat["rho"]
    return m

def size(mat, pressurised, method="reader"):
    ts = np.linspace(0.3e-3, 8e-3, 77001)
    t = 2.5e-3
    for _ in range(50):
        m = M_OTHER + shell_mass(t, mat, pressurised)
        if method == "reader":
            crit = shell_buckling_stress(ts, mat, P_BUCKLING if pressurised else 0.0)
        else:
            crit = ae1222_stress(ts, mat)
        t_new = ts[np.argmax(crit >= applied_stress(ts, m))]
        if pressurised:
            t_new = max(t_new, SF_ULT*P_STRENGTH*R/mat["su"])
        if abs(t_new - t) < 1e-8:
            break
        t = t_new
    return np.ceil(t*1e4 - 1e-9)/1e4   # round up to 0.1 mm

if __name__ == "__main__":
    for name, mat in MATERIALS.items():
        print(f"{name}: Euler stress = {euler_stress(mat)/1e6:.0f} MPa, "
              f"t for 5 bar = {SF_ULT*P_STRENGTH*R/mat['su']*1e3:.2f} mm")
        for pressurised in (False, True):
            t = size(mat, pressurised)
            m = M_OTHER + shell_mass(t, mat, pressurised)
            sa = applied_stress(t, m)
            sc = shell_buckling_stress(t, mat, P_BUCKLING if pressurised else 0.0)
            print(f"  pressurised={pressurised}: t = {t*1e3:.1f} mm, "
                  f"shell = {shell_mass(t, mat, pressurised):.1f} kg, total = {m:.1f} kg, "
                  f"applied = {sa/1e6:.1f} MPa, critical = {sc/1e6:.1f} MPa, MS = {sc/sa-1:.2f}")
        t = size(mat, False, method="ae1222")
        m = M_OTHER + shell_mass(t, mat, False)
        sa, sc = applied_stress(t, m), ae1222_stress(t, mat)
        print(f"  AE1222-II, no pressure: t = {t*1e3:.1f} mm, "
              f"shell = {shell_mass(t, mat, False):.1f} kg, total = {m:.1f} kg, "
              f"applied = {sa/1e6:.1f} MPa, critical = {sc/1e6:.1f} MPa, MS = {sc/sa-1:.2f}")
        t = size(mat, False)                # classical (reader) design thickness
        m = M_OTHER + shell_mass(t, mat, False)
        print(f"  Classical design ({t*1e3:.1f} mm) checked with AE1222-II: MS = "
              f"{ae1222_stress(t, mat)/applied_stress(t, m)-1:.2f}, "
              f"ratio to perfect cylinder = {ae1222_stress(t, mat)/classical_stress(t, mat):.2f}")
