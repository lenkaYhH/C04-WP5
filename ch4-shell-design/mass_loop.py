"""WP5 Chapter 6: mass convergence, bounds and sensitivity (Group C04).

Takes the Ch4 spacecraft mass, removes the WP2 allowance for unsized panels and
brackets, adds the panel, bracket and fastener masses from Chapter 5, and resizes
the shell with the AE1222-II method until the total mass converges. Then checks
the design bounds and runs the sensitivity cases.

Mass convention (same as Ch4): WP2 masses are swapped at face value. The WP2
subsystem and system margins on everything else are kept.
"""
import numpy as np
import shell_sizing as s

AL = s.MATERIALS["Al 7075-T6"]

# ----- WP2 allowance removed (WP2 Table 3.1, note b) [kg] -----
M_WP2_STRUCT_PLACEHOLDER = 64.3      # unsized panels and brackets, nominal

# ----- Masses added from Chapter 5 [kg] (group sheet, tab 5.4/5.5) -----
N_FASTENERS = 6*3*4 + 36*4           # 18 panel-shell + 36 closing brackets, 4 bolts each
ADDED = {
    "transverse panels": 4.132 + 3.1986 + 3.1986,   # bottom, middle, top
    "closing panels":    26.169,                    # 6 walls
    "tank brackets":     1.221831,                  # 4 + 4 lugs, WP4 scaling
    "L-brackets":        0.0,                       # TODO: m_a not in the sheet yet (54 brackets)
    "fasteners":         N_FASTENERS*0.001783426,   # mass per bolt from the sheet
    "antenna base":      40.0 - 37.1,               # HGA now 40 kg incl. base; WP2 had 37.1 kg
}

# ----- Bounds and constraints (5.6.1) -----
L_MIN = 1.72          # tank stack, WP2 Table 2.6 (0.850 + 0.87 m), mounts on top
T_MIN = 1.0e-3        # minimum gauge; not active as long as buckling needs more
STRUC_NOMINAL = 109.28  # WP2 Table 3.1, STRUC nominal mass [kg]
M_MECHANISMS = 45.0 - 41.4  # WP2 Table 3.1 note b minus WP2 shell (hinges, drives, hold-downs)


def size_with(m_other, n_lat, h_frac, n_ax=s.N_AX):
    """Thinnest AE1222-II wall (rounded up to 0.1 mm) for a given non-shell mass."""
    ts = np.linspace(0.3e-3, 8e-3, 77001)
    m = m_other + s.shell_mass(ts, AL, False)
    P = m*s.g*n_ax
    M = m*s.g*n_lat*s.L*h_frac
    sa = s.SF_ULT*(P/(2*np.pi*s.R*ts) + M/(np.pi*s.R**2*ts))
    ok = s.ae1222_stress(ts, AL) >= sa
    if not ok.any():
        raise ValueError("No wall up to 8 mm passes AE1222-II buckling")
    t = ts[np.argmax(ok)]
    return max(np.ceil(t*1e4 - 1e-9)/1e4, T_MIN)


def converge(added, n_lat=s.N_LAT, h_frac=0.5, n_ax=s.N_AX, tol=1e-3):
    """Iterate total mass and wall thickness until the mass stops changing."""
    m_other = s.M_OTHER - M_WP2_STRUCT_PLACEHOLDER + sum(added.values())
    t, m_old = 2.5e-3, 0.0
    for i in range(1, 51):
        m = m_other + s.shell_mass(t, AL, False)
        if abs(m - m_old) < tol:
            break
        m_old = m
        t = size_with(m_other, n_lat, h_frac, n_ax)
    return t, m, i


def stresses(t, m, n_lat=s.N_LAT, h_frac=0.5):
    """Applied compressive stress without safety factor [Pa]."""
    P = m*s.g*s.N_AX
    M = m*s.g*n_lat*s.L*h_frac
    return P/(2*np.pi*s.R*t) + M/(np.pi*s.R**2*t)


if __name__ == "__main__":
    print("Added masses [kg]:")
    for k, v in ADDED.items():
        print(f"  {k:18s} {v:7.2f}")
    print(f"  {'total':18s} {sum(ADDED.values()):7.2f}   (WP2 allowance removed: {M_WP2_STRUCT_PLACEHOLDER})")

    t, m, n = converge(ADDED)
    m_shell = s.shell_mass(t, AL, False)
    sig = stresses(t, m)
    print(f"\nConverged in {n} steps: t1 = {t*1e3:.1f} mm, shell = {m_shell:.1f} kg, total = {m:.1f} kg")

    print("\nChecks:")
    ms_buck = s.ae1222_stress(t, AL)/(s.SF_ULT*sig) - 1
    ms_eul = s.euler_stress(AL)/(s.SF_ULT*sig) - 1
    ms_yld = AL["sy"]/(s.SF_YLD*sig) - 1
    m_struc = M_MECHANISMS + m_shell + sum(ADDED.values())
    print(f"  Buckling AE1222-II  MS = {ms_buck:.2f}")
    print(f"  Euler column        MS = {ms_eul:.0f}")
    print(f"  Yield (SF 1.25)     MS = {ms_yld:.2f}")
    print(f"  L = {s.L} m >= L_MIN = {L_MIN} m: {s.L >= L_MIN}")
    print(f"  T_MIN active: {np.isclose(t, T_MIN)}")
    print(f"  STRUC nominal = {m_struc:.1f} kg <= {STRUC_NOMINAL} kg: {m_struc <= STRUC_NOMINAL}")

    print("\nSensitivity:")
    up = {k: 1.2*v for k, v in ADDED.items()}
    dn = {k: 0.8*v for k, v in ADDED.items()}
    for label, kw, added in (
        ("baseline",          {},              ADDED),
        ("lateral load 3g",   {"n_lat": 3.0},  ADDED),
        ("load height 0.6 L", {"h_frac": 0.6}, ADDED),
        ("WP2 loads (6g axial)", {"n_ax": 6.0}, ADDED),
        ("added mass +20%",   {},              up),
        ("added mass -20%",   {},              dn),
    ):
        t, m, _ = converge(added, **kw)
        print(f"  {label:18s}: t1 = {t*1e3:.1f} mm, shell = {s.shell_mass(t, AL, False):.1f} kg, total = {m:.1f} kg")
