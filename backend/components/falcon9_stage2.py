from dataclasses import dataclass


@dataclass
class Component:
    name: str
    category: str

    # Physical properties
    mass_kg: float | None
    area_m2: float | None
    drag_coefficient: float | None

    # Material / thermal information
    material: str | None
    thermal_limit_w_m2: float | None

    # Structural information
    structural_limit_pa: float | None

    # Evidence classification
    mass_source: str
    material_source: str
    geometry_source: str

    notes: str


FALCON9_STAGE2_COMPONENTS = [

    Component(
        name="LOX Tank",
        category="Propellant Tank",

        mass_kg=None,
        area_m2=None,
        drag_coefficient=1.2,

        material="Aluminum-lithium alloy",
        thermal_limit_w_m2=None,

        structural_limit_pa=None,

        mass_source="Not publicly specified",
        material_source="SpaceX Falcon User's Guide",
        geometry_source="SpaceX Falcon User's Guide",

        notes=(
            "Second-stage LOX tank uses the Falcon tank "
            "architecture. Exact component mass and "
            "structural failure limit are not publicly "
            "specified."
        )
    ),

    Component(
        name="RP-1 Fuel Tank",
        category="Propellant Tank",

        mass_kg=None,
        area_m2=None,
        drag_coefficient=1.2,

        material="Aluminum-lithium alloy",
        thermal_limit_w_m2=None,

        structural_limit_pa=None,

        mass_source="Not publicly specified",
        material_source="SpaceX Falcon User's Guide",
        geometry_source="SpaceX Falcon User's Guide",

        notes=(
            "Second-stage fuel tank uses skin-and-stringer "
            "construction. Exact component mass is not "
            "publicly specified."
        )
    ),

    Component(
        name="Merlin Vacuum Engine",
        category="Propulsion",

        mass_kg=490.0,
        area_m2=None,
        drag_coefficient=1.0,

        material="Metallic engine assembly",
        thermal_limit_w_m2=None,

        structural_limit_pa=None,

        mass_source="Public engineering reference",
        material_source="Public engineering references",
        geometry_source="Public engineering references",

        notes=(
            "Approximate dry mass. Treat as an engineering "
            "estimate rather than a current certified SpaceX "
            "component mass."
        )
    ),

    Component(
        name="Engine Nozzle",
        category="Propulsion",

        mass_kg=None,
        area_m2=None,
        drag_coefficient=1.0,

        material="Niobium alloy",
        thermal_limit_w_m2=None,

        structural_limit_pa=None,

        mass_source="Not publicly specified",
        material_source="Historical/public Falcon documentation",
        geometry_source="ESA recovered-debris record",

        notes=(
            "A Falcon 9 second-stage Merlin 1D engine nozzle "
            "has been identified among recovered re-entry debris."
        )
    ),

    Component(
        name="Pressure Vessel / COPV",
        category="Pressure System",

        mass_kg=None,
        area_m2=None,
        drag_coefficient=0.8,

        material="Composite overwrapped pressure vessel",
        thermal_limit_w_m2=None,

        structural_limit_pa=None,

        mass_source="Not publicly specified",
        material_source="Public re-entry studies",
        geometry_source="Public re-entry studies",

        notes=(
            "Pressure vessels are particularly important "
            "survivability candidates because composite "
            "pressure vessels have survived previous rocket "
            "body re-entries."
        )
    ),

    Component(
        name="Nitrogen ACS Hardware",
        category="Attitude Control",

        mass_kg=None,
        area_m2=None,
        drag_coefficient=1.0,

        material="Metallic / composite assemblies",
        thermal_limit_w_m2=None,

        structural_limit_pa=None,

        mass_source="Not publicly specified",
        material_source="SpaceX Falcon User's Guide",
        geometry_source="Not publicly specified",

        notes=(
            "Second stage uses a cold nitrogen gas attitude "
            "control system for pointing and roll control."
        )
    ),

    Component(
        name="Tank / Structural Shell",
        category="Primary Structure",

        mass_kg=None,
        area_m2=None,
        drag_coefficient=1.2,

        material="Aluminum-lithium alloy",
        thermal_limit_w_m2=None,

        structural_limit_pa=None,

        mass_source="Not publicly specified",
        material_source="SpaceX Falcon User's Guide",
        geometry_source="SpaceX Falcon User's Guide",

        notes=(
            "Represents the remaining primary structural "
            "shell around the tank system."
        )
    )
]


def get_falcon9_stage2_components():
    """
    Return the public-data Falcon 9 second-stage
    component database.
    """

    return FALCON9_STAGE2_COMPONENTS


if __name__ == "__main__":

    components = get_falcon9_stage2_components()

    print("\nFALCON 9 SECOND-STAGE COMPONENT DATABASE")
    print("-" * 70)

    for component in components:

        print(
            f"\n{component.name}"
        )

        print(
            f"Category: {component.category}"
        )

        print(
            f"Mass: "
            f"{component.mass_kg if component.mass_kg is not None else 'UNKNOWN'} kg"
        )

        print(
            f"Material: "
            f"{component.material or 'UNKNOWN'}"
        )

        print(
            f"Mass evidence: "
            f"{component.mass_source}"
        )

        print(
            f"Notes: "
            f"{component.notes}"
        )