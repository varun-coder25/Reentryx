from dataclasses import dataclass


@dataclass
class ComponentEstimate:
    name: str
    category: str

    nominal_mass_kg: float
    minimum_mass_kg: float
    maximum_mass_kg: float

    material: str

    # Geometry
    characteristic_length_m: float | None
    effective_aerodynamic_area_m2: float | None
    wall_thickness_m: float | None
    shape: str

    # Material properties
    density_kg_m3: float | None
    melting_point_k: float | None

    # Failure limits
    structural_limit_pa: float | None
    thermal_limit_w_m2: float | None

    confidence: str

    basis: str
    source: str

    notes: str


FALCON9_STAGE2_DATABASE = [

    ComponentEstimate(
        name="LOX Tank",
        category="Propellant Tank",

        nominal_mass_kg=900.0,
        minimum_mass_kg=750.0,
        maximum_mass_kg=1050.0,

        material="AA 2198 aluminum-lithium alloy",

        characteristic_length_m=5.0,
        effective_aerodynamic_area_m2=19.63,
        wall_thickness_m=0.0047,
        shape="Cylindrical tank with domes",

        density_kg_m3=2600.0,
        melting_point_k=933.0,

        structural_limit_pa=None,
        thermal_limit_w_m2=None,

        confidence="MEDIUM",

        basis=(
            "Falcon-specific tank wall thickness and "
            "Al-Li material information combined with "
            "public vehicle geometry."
        ),

        source=(
            "Communications Earth & Environment 2025; "
            "SpaceX Falcon User's Guide"
        ),

        notes=(
            "The 4.7 mm wall thickness is from published "
            "Falcon 9 re-entry analysis. Exact component "
            "mass remains an estimate."
        )
    ),

    ComponentEstimate(
        name="RP-1 Fuel Tank",
        category="Propellant Tank",

        nominal_mass_kg=850.0,
        minimum_mass_kg=700.0,
        maximum_mass_kg=1000.0,

        material="AA 2198 aluminum-lithium alloy",

        characteristic_length_m=5.0,
        effective_aerodynamic_area_m2=19.63,
        wall_thickness_m=0.0047,
        shape="Cylindrical tank with domes",

        density_kg_m3=2600.0,
        melting_point_k=933.0,

        structural_limit_pa=None,
        thermal_limit_w_m2=None,

        confidence="MEDIUM",

        basis=(
            "Falcon tank construction and published "
            "Falcon upper-stage material analysis."
        ),

        source=(
            "Communications Earth & Environment 2025; "
            "SpaceX Falcon User's Guide"
        ),

        notes=(
            "Mass remains an engineering estimate."
        )
    ),

    ComponentEstimate(
        name="Merlin Vacuum Engine",
        category="Propulsion",

        nominal_mass_kg=550.0,
        minimum_mass_kg=500.0,
        maximum_mass_kg=600.0,

        material="Nickel/copper alloy engine assembly",

        characteristic_length_m=3.0,
        effective_aerodynamic_area_m2=10.52,
        wall_thickness_m=None,
        shape="Complex engine assembly",

        density_kg_m3=None,
        melting_point_k=None,

        structural_limit_pa=None,
        thermal_limit_w_m2=None,

        confidence="MEDIUM",

        basis=(
            "Published Falcon upper-stage composition "
            "analysis and public Merlin engine information."
        ),

        source=(
            "Falcon upper-stage composition study"
        ),

        notes=(
            "Effective aerodynamic area is a model "
            "reference based on the Falcon upper-stage "
            "diameter, not a measured post-breakup "
            "engine frontal area."
        )
    ),

    ComponentEstimate(
        name="Engine Nozzle",
        category="Propulsion",

        nominal_mass_kg=75.0,
        minimum_mass_kg=55.0,
        maximum_mass_kg=100.0,

        material="C-103 niobium alloy",

        characteristic_length_m=2.0,
        effective_aerodynamic_area_m2=0.79,
        wall_thickness_m=None,
        shape="Conical nozzle",

        density_kg_m3=8600.0,
        melting_point_k=2740.0,

        structural_limit_pa=None,
        thermal_limit_w_m2=None,

        confidence="LOW",

        basis=(
            "C-103 niobium material and published "
            "Falcon upper-stage composition analysis."
        ),

        source=(
            "Falcon upper-stage composition study"
        ),

        notes=(
            "Exact nozzle mass and geometry are not "
            "publicly specified."
        )
    ),

    ComponentEstimate(
        name="COPV / Pressure Vessels",
        category="Pressure System",

        nominal_mass_kg=80.0,
        minimum_mass_kg=50.0,
        maximum_mass_kg=120.0,

        material="Composite overwrapped pressure vessel",

        characteristic_length_m=1.5,
        effective_aerodynamic_area_m2=1.77,
        wall_thickness_m=None,
        shape="Cylindrical pressure vessel",

        density_kg_m3=None,
        melting_point_k=None,

        structural_limit_pa=None,
        thermal_limit_w_m2=None,

        confidence="LOW",

        basis=(
            "Comparable aerospace COPV geometry and "
            "Falcon re-entry debris observations."
        ),

        source=(
            "ESA recovered-debris records; "
            "comparable aerospace COPV data"
        ),

        notes=(
            "A Falcon 9 second-stage pressure vessel "
            "has previously been recovered after re-entry."
        )
    ),

    ComponentEstimate(
        name="GN2 ACS Hardware",
        category="Attitude Control",

        nominal_mass_kg=35.0,
        minimum_mass_kg=20.0,
        maximum_mass_kg=55.0,

        material="Metallic and composite assemblies",

        characteristic_length_m=0.5,
        effective_aerodynamic_area_m2=0.25,
        wall_thickness_m=None,
        shape="Distributed control hardware",

        density_kg_m3=None,
        melting_point_k=None,

        structural_limit_pa=None,
        thermal_limit_w_m2=None,

        confidence="LOW",

        basis=(
            "Comparable spacecraft cold-gas attitude-"
            "control systems."
        ),

        source=(
            "SpaceX Falcon User's Guide; "
            "comparable aerospace ACS systems"
        ),

        notes=(
            "Exact Falcon second-stage ACS component "
            "mass and geometry are not publicly specified."
        )
    ),

    ComponentEstimate(
        name="Avionics and Electrical Systems",
        category="Avionics",

        nominal_mass_kg=80.0,
        minimum_mass_kg=50.0,
        maximum_mass_kg=120.0,

        material="Electronic assemblies / structural housings",

        characteristic_length_m=0.5,
        effective_aerodynamic_area_m2=0.25,
        wall_thickness_m=None,
        shape="Enclosed electronic assemblies",

        density_kg_m3=None,
        melting_point_k=None,

        structural_limit_pa=None,
        thermal_limit_w_m2=None,

        confidence="LOW",

        basis=(
            "Comparable launch-vehicle avionics "
            "mass and geometry."
        ),

        source=(
            "Comparable launch-vehicle systems; "
            "ESA recovered Falcon debris records"
        ),

        notes=(
            "Vehicle-specific avionics mass and "
            "thermal limits are not publicly specified."
        )
    ),

    ComponentEstimate(
        name="Primary Tank Structure / Remaining Hardware",
        category="Primary Structure",

        nominal_mass_kg=1000.0,
        minimum_mass_kg=800.0,
        maximum_mass_kg=1200.0,

        material="Aluminum-lithium / aluminum structure",

        characteristic_length_m=13.8,
        effective_aerodynamic_area_m2=149.57,
        wall_thickness_m=0.0047,
        shape="Cylindrical primary stage structure",

        density_kg_m3=2600.0,
        melting_point_k=933.0,

        structural_limit_pa=None,
        thermal_limit_w_m2=None,

        confidence="MEDIUM",

        basis=(
            "Residual structural mass budget based on "
            "public Falcon dimensions, materials and "
            "upper-stage composition modelling."
        ),

        source=(
            "SpaceX Falcon User's Guide; "
            "published Falcon upper-stage analysis"
        ),

        notes=(
            "Residual category. The mass is an estimate "
            "rather than an official SpaceX component value."
        )
    )
]


def get_components():
    return FALCON9_STAGE2_DATABASE


def total_nominal_mass():
    return sum(
        component.nominal_mass_kg
        for component in FALCON9_STAGE2_DATABASE
    )


def total_mass_range():

    minimum = sum(
        component.minimum_mass_kg
        for component in FALCON9_STAGE2_DATABASE
    )

    maximum = sum(
        component.maximum_mass_kg
        for component in FALCON9_STAGE2_DATABASE
    )

    return minimum, maximum


if __name__ == "__main__":

    components = get_components()

    print("\nFALCON 9 SECOND-STAGE COMPONENT MODEL")
    print("=" * 75)

    for component in components:

        print(f"\n{component.name}")

        print(
            f"  Category: {component.category}"
        )

        print(
            f"  Nominal mass: "
            f"{component.nominal_mass_kg:.1f} kg"
        )

        print(
            f"  Mass range: "
            f"{component.minimum_mass_kg:.1f}"
            f" - "
            f"{component.maximum_mass_kg:.1f} kg"
        )

        print(
            f"  Material: {component.material}"
        )

        print(
            f"  Characteristic length: "
            f"{component.characteristic_length_m}"
        )

        print(
            f"  Effective aerodynamic area: "
            f"{component.effective_aerodynamic_area_m2} m²"
        )

        print(
            f"  Wall thickness: "
            f"{component.wall_thickness_m}"
        )

        print(
            f"  Density: "
            f"{component.density_kg_m3}"
        )

        print(
            f"  Melting point: "
            f"{component.melting_point_k}"
        )

        print(
            f"  Structural limit: "
            f"{component.structural_limit_pa or 'UNKNOWN'}"
        )

        print(
            f"  Thermal limit: "
            f"{component.thermal_limit_w_m2 or 'UNKNOWN'}"
        )

        print(
            f"  Confidence: "
            f"{component.confidence}"
        )

        print(
            f"  Basis: "
            f"{component.basis}"
        )

    minimum, maximum = total_mass_range()

    print("\n" + "=" * 75)

    print(
        f"Nominal component mass: "
        f"{total_nominal_mass():.1f} kg"
    )

    print(
        f"Estimated mass range: "
        f"{minimum:.1f} - {maximum:.1f} kg"
    )