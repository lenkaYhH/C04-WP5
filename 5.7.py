import math

def penetration_cm(d_um, rho=2.5, v=17.0, K=0.7):
    d = d_um * 1e-4                      # um -> cm
    m = rho * math.pi / 6 * d**3         # mass [g]
    t = K * m**0.352 * v**0.875 * rho**0.167
    return m, t                          # g, cm

for d_um in (0.9, 9, 91):
    m, t = penetration_cm(d_um)
    print(f"{d_um:3f} um  m = {m:.2e} g  t = {t*10:.2f} mm")