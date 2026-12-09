import numpy as np
import math

# ----- Inputs -----
a = np.array([29.43, 29.43, 83.385])          # a_x, a_y, a_z
m_fixed = {"bottom": 63.932, "middle": 68.5086, "top": 48.3486}
n_br    = {"bottom": 6,      "middle": 6,       "top": 6}      # brackets per panel

# Fasteners 
D_hole = 0.0042857          
D_head = 0.00597           
m_fastener = 0.002         
fastener_areas = np.full(4, math.pi / 4 * D_hole**2)

# Bracket geometry
w = 0.02                    # bracket width [m]
leg = 0.03                  # leg length [m]  (placeholder)
rho_br = 2810               # Al 7075-T6 [kg/m^3]
arm = 0.01                  # lever arm F_y -> M_z [m] (placeholder)

# Shell wall thickness from 5.3 
t_shell = 0.002

# Strengths [Pa]  (placeholders?)
bearing_br, yield_br = 1.4 * 503e6, 503e6
bearing_sh, yield_sh = 1.4 * 503e6, 503e6