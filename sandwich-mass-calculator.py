# CONSTANTS --- all SI units
thickness_fabric = 1.9805e-4 
density_fabric = 1611
thickness_core = 0.015
density_core = 48.2

def calculate_sandwich_mass_per_sqmeter(aim_thickness:float):
    """Given target thickness, calculates how many layers of sandwich needed and its mass per sqm"""

    # Stacked layers look like: FABRIC - CORE - FABRIC -  ... - CORE - FABRIC


    tot_thickness = 2*thickness_fabric + thickness_core #fab-core-fab combo
    n_fabric = 2
    n_core = 1

    while tot_thickness < aim_thickness:
        # add layers in sandwich while it's not thick enough
        tot_thickness += thickness_fabric + thickness_core # add core-fab to the existing combo
        n_fabric += 1
        n_core += 1

    # per square meter
    mass_fabric = n_fabric * thickness_fabric * density_fabric
    mass_core = n_core * thickness_core * density_core
    tot_mass = mass_core + mass_fabric

    print(f"""
        Thickness aim: {aim_thickness}
        Resultant thickness: {tot_thickness}m
        Number of fabric layers: {n_fabric}
        Number of core layers: {n_core}
        Total mass per square meter: {tot_mass} kg
    """)

    return tot_mass

def calculate_sandwich_mass(aim_thickness=15.3961e-3, area=1):
    """by default, aim thickness is one layer"""

    tot_mass = calculate_sandwich_mass_per_sqmeter(aim_thickness) * area

    print(f"Total mass of full {area}m^2 panel: {tot_mass} kg")
    return tot_mass

if __name__ == "__main__":
    calculate_sandwich_mass(area=2.35) # middle & top floor
    calculate_sandwich_mass(area=2.35+0.686) # bottom floor
    