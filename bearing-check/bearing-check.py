import numpy as np
import math
import pandas as pd

# ----- Inputs -----
df = pd.read_excel(r"C:\Users\lenka\Documents\C04-WP5\bearing-check\bearing-check.xlsx", sheet_name="Inputs", engine="openpyxl")

print(df)

# forces
F_x = df.iloc[0, 2]
F_y = df.iloc[0, 3]
F_z = df.iloc[0, 4]
M_z = df.iloc[0, 5]

# fasteners
D_fi = df.iloc[0, 6]
D_fo = df.iloc[0, 7]

# geometry
thickness = df.iloc[0, 8]
hole_diam = df.iloc[0, 9]

x_coord = np.array(df["x-coordinate [m]"])
z_coord = np.array(df["z-coordinate [m]"])

# fastener pos
fastener_pos = np.column_stack((x_coord.ravel(), z_coord.ravel()))
n_fasteners = len(fastener_pos)
fastener_areas = math.pi * ((D_fi / 2)**2) # Fastener area [m^2]

# Bearing strength of backup plate
bearing_strength = 1.4*506000000
yield_stress= 503000000

safety_factor = 1.5

# ----- Analysis calculation functions -----

# ----- Bearing check -----
# 4.5 - Calculate fastener cg
def calc_cg():
    x_cg = np.sum(np.multiply(fastener_areas, x_coord)) / np.sum(fastener_areas)
    z_cg = np.sum(np.multiply(fastener_areas, z_coord)) / np.sum(fastener_areas)
    print("CG position of the fasteners is ", x_cg, z_cg)
    return (x_cg, z_cg)


# 4.6 - Calculate resultant moment when force vector on backup plate centroid is moved to fastener cg
def calc_M_y(x_cg, z_cg):
    M_y = -(F_x * z_cg) + (F_z * x_cg)

    print("M_y is ", M_y, "Nm")
    return M_y


# 4.6 - Find forces on fasteners from net forces and moment
def calc_in_plane_forces(M_y, x_cg, z_cg):
    # Force from in-plane applied forces
    F_fx = F_x / n_fasteners # incorrect if different areas of fasteners
    F_fz = F_z / n_fasteners

    # Force from moment M_y
    cg_pos = np.array([x_cg, z_cg])
    pos = fastener_pos - cg_pos
    moment_arm = np.linalg.norm(pos, axis=1)
    F_M_magnitude = M_y * ((fastener_areas * moment_arm) / np.sum(fastener_areas * np.square(moment_arm)))
    F_M_unit_vector = np.flip(pos / moment_arm[:, np.newaxis], 1)
    F_M_unit_vector[:, 1] *= -1

    # Combine magnitude and direction of the force vector
    F_M = F_M_magnitude[:, np.newaxis] * F_M_unit_vector

    # Add up the forces
    F_f_tot = F_M.copy()
    F_f_tot[:,0] += F_fx
    F_f_tot[:,1] += F_fz

    for i, F in enumerate(F_f_tot):
            print(f'Fastener {i}: F_in_plane = {np.linalg.norm(F_f_tot[i]):.2f} N')
    print('\n')
    
    return F_f_tot


# 4.7 - Calculate bearing stress
def calc_bearing_stress(F_f, D, t):
    return np.linalg.norm(F_f, axis=1) / (D * t)

# 4.7 - Bearing strength check
def check_bearing(s_bear, bearing_strength):
    return s_bear <= bearing_strength

# ----- Pull through check -----
# 4.8 - Calculate forces on fasteners from net forces and moment
def calc_out_plane_forces(M_z,x_cg):
    F_fy = F_y / n_fasteners # incorrect with different fastener areas
    x_delta_pos = fastener_pos[:,0] - x_cg
    F_M_z = ((M_z * fastener_areas * x_delta_pos) / np.sum(fastener_areas * np.square(x_delta_pos)))
    F_f_tot = F_fy + F_M_z

    in_tension = F_f_tot > 0
    F_tension = np.where(in_tension, F_f_tot, 0.0)

    for i, F in enumerate(F_f_tot):
        print(f'Fastener {i}: F_y = {F:.2f} N, {'tension' if in_tension[i] else 'compression (no pull-through)'}')

    return F_tension


# 4.9 - Calculate shear stress due to pull forces
def calc_pull_through_stress(F_pull_f, D_fi, D_fo, t):
    #A_contact = (math.pi / 4) * ( (D_fo ** 2) - (D_fi ** 2) )
    #normal_stress = F_f / contact_area
    A_shear = math.pi * D_fi * t
    A_contact = (math.pi / 4) * (D_fo**2 - D_fi**2)
    tau = F_pull_f / A_shear
    sigma = F_pull_f / A_contact

    return tau, sigma


# 4.9 - Von Mises criterion check
def check_von_mises(tau, sigma, sigma_yield):
    Y = np.sqrt(np.square(sigma) + 3 * (tau**2))
    return Y, Y <= sigma_yield

# ----- Analysis program -----

def multiple_dfs(df_list, file_name, spaces):
    writer = pd.ExcelWriter(file_name,engine='xlsxwriter')   
    col = 0
    for dataframe in df_list:
        dataframe.to_excel(writer,startrow=0 , startcol=col, index=False, sheet_name="Outputs")   
        col += len(dataframe.columns) + spaces
    writer._save()

def output_excel(cols, col_title, excel_file_path="./bearing-check.xlsx"):
    all_df = []

    for i in range(len(cols)):
        all_df.append(pd.DataFrame(cols[i], columns=list(col_title[i])))

    multiple_dfs(all_df, excel_file_path, 0)


if __name__ == "__main__":
    np.set_printoptions(precision=2)
    print("\n")
    x_cg, z_cg = calc_cg()
    M_y = calc_M_y(x_cg=x_cg, z_cg=z_cg)
    F_plane_f = calc_in_plane_forces(M_y, x_cg, z_cg)
    s_bear= calc_bearing_stress(F_plane_f, hole_diam, thickness)
    F_pull_f = calc_out_plane_forces(M_z, x_cg)
    s_shear, s_normal = calc_pull_through_stress(F_pull_f, D_fi, D_fo, thickness)

    # output_excel(cols=[np.array([x_cg, z_cg]), np.array([s_bear]),np.array([s_shear]), np.array([s_normal])], col_title=["cg", "s_bear", "s_shear", "s_normal"])

    print('\n----------------------- Analysis results -----------------------\n')
    print(f'Bearing stresses: {s_bear}')
    print(f'Bearing strength check: {check_bearing(s_bear, bearing_strength)}')
    print(f'Von Mises: {check_von_mises(s_shear, s_normal, yield_stress)}')
    print('\n----------------------------------------------------------------')