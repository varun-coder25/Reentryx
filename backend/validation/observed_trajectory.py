import os
import glob

try:
    import h5py
except ImportError:
    h5py = None


DATA_DIR = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "data",
    "falcon9"
)


def find_hdf5_files():

    patterns = [
        "*.h5",
        "*.hdf5",
        "*.H5",
        "*.HDF5"
    ]

    files = []

    for pattern in patterns:

        files.extend(
            glob.glob(
                os.path.join(
                    DATA_DIR,
                    "**",
                    pattern
                ),
                recursive=True
            )
        )

    return sorted(
        list(set(files))
    )


def show_hdf5_structure(
    filename
):

    if h5py is None:

        print(
            "ERROR: h5py is not installed."
        )

        print(
            "Run: pip install h5py"
        )

        return

    print()
    print(
        f"FILE: {os.path.basename(filename)}"
    )

    print("-" * 80)

    try:

        with h5py.File(
            filename,
            "r"
        ) as file:

            def visitor(
                name,
                obj
            ):

                if isinstance(
                    obj,
                    h5py.Dataset
                ):

                    print(
                        f"DATASET: {name}"
                    )

                    print(
                        f"  Shape: {obj.shape}"
                    )

                    print(
                        f"  Type: {obj.dtype}"
                    )

                elif isinstance(
                    obj,
                    h5py.Group
                ):

                    print(
                        f"GROUP:   {name}"
                    )

            file.visititems(
                visitor
            )

    except Exception as error:

        print(
            f"ERROR READING FILE: {error}"
        )


def read_dataset(
    file,
    possible_paths
):

    for path in possible_paths:

        if path in file:

            try:

                return file[path][()]

            except Exception:

                pass

    return None


def load_file(
    filename
):

    result = {

        "file":
            filename,

        "observed":
            [],

        "model":
            [],

        "impact":
            None

    }

    try:

        with h5py.File(
            filename,
            "r"
        ) as file:

            # -------------------------------------------------
            # Print structure so we know exactly what the
            # published files contain.
            # -------------------------------------------------

            dataset_names = []

            def collect(
                name,
                obj
            ):

                if isinstance(
                    obj,
                    h5py.Dataset
                ):

                    dataset_names.append(
                        name
                    )

            file.visititems(
                collect
            )

            # -------------------------------------------------
            # Observed ECEF trajectory
            # -------------------------------------------------

            times = read_dataset(
                file,
                [
                    "times_unix",
                    "observed/times_unix",
                    "trajectory/times_unix"
                ]
            )

            positions = read_dataset(
                file,
                [
                    "pos_ecef",
                    "observed/pos_ecef",
                    "trajectory/pos_ecef"
                ]
            )

            position_errors = read_dataset(
                file,
                [
                    "pos_ecef_err",
                    "observed/pos_ecef_err",
                    "trajectory/pos_ecef_err"
                ]
            )

            if (
                times is not None
                and positions is not None
            ):

                count = min(
                    len(times),
                    len(positions)
                )

                for i in range(
                    count
                ):

                    point = {

                        "time_unix":
                            float(
                                times[i]
                            ),

                        "ecef":
                            positions[i]
                    }

                    if (
                        position_errors
                        is not None
                    ):

                        point[
                            "position_error"
                        ] = position_errors[i]

                    result[
                        "observed"
                    ].append(
                        point
                    )

            # -------------------------------------------------
            # Published fitted model trajectory
            # -------------------------------------------------

            model_lat = read_dataset(
                file,
                [
                    "model/lat_deg",
                    "lat_deg"
                ]
            )

            model_lon = read_dataset(
                file,
                [
                    "model/lon_deg",
                    "lon_deg"
                ]
            )

            model_alt = read_dataset(
                file,
                [
                    "model/hgt_m",
                    "model/altitude_m",
                    "hgt_m"
                ]
            )

            model_time = read_dataset(
                file,
                [
                    "model/times_model",
                    "model/time",
                    "times_model"
                ]
            )

            model_speed = read_dataset(
                file,
                [
                    "model/relative_speed_m_s",
                    "model/speed_m_s",
                    "relative_speed_m_s",
                    "speed_m_s"
                ]
            )

            if (
                model_lat is not None
                and model_lon is not None
                and model_alt is not None
            ):

                count = min(
                    len(model_lat),
                    len(model_lon),
                    len(model_alt)
                )

                for i in range(
                    count
                ):

                    point = {

                        "latitude":
                            float(
                                model_lat[i]
                            ),

                        "longitude":
                            float(
                                model_lon[i]
                            ),

                        "altitude_m":
                            float(
                                model_alt[i]
                            )
                    }

                    if model_time is not None:

                        point[
                            "time"
                        ] = float(
                            model_time[i]
                        )

                    if model_speed is not None:

                        point[
                            "speed_m_s"
                        ] = float(
                            model_speed[i]
                        )

                    result[
                        "model"
                    ].append(
                        point
                    )

            # -------------------------------------------------
            # Published impact solution
            # -------------------------------------------------

            impact_lat = read_dataset(
                file,
                [
                    "impact/impact_lat_deg",
                    "impact_lat_deg"
                ]
            )

            impact_lon = read_dataset(
                file,
                [
                    "impact/impact_lon_deg",
                    "impact_lon_deg"
                ]
            )

            impact_alt = read_dataset(
                file,
                [
                    "impact/impact_hgt_m",
                    "impact_hgt_m"
                ]
            )

            impact_speed = read_dataset(
                file,
                [
                    "impact/impact_speed_m_s",
                    "impact_speed_m_s"
                ]
            )

            if (
                impact_lat is not None
                and impact_lon is not None
            ):

                result[
                    "impact"
                ] = {

                    "latitude":
                        float(
                            impact_lat
                        ),

                    "longitude":
                        float(
                            impact_lon
                        ),

                    "altitude_m":
                        (
                            float(
                                impact_alt
                            )
                            if impact_alt
                            is not None
                            else None
                        ),

                    "speed_m_s":
                        (
                            float(
                                impact_speed
                            )
                            if impact_speed
                            is not None
                            else None
                        )
                }

            # -------------------------------------------------
            # Store structure for diagnostics
            # -------------------------------------------------

            result[
                "datasets"
            ] = dataset_names

    except Exception as error:

        result[
            "error"
        ] = str(error)

    return result


def load_observed_trajectories():

    files = find_hdf5_files()

    trajectories = []

    for filename in files:

        trajectory = load_file(
            filename
        )

        if "error" in trajectory:

            print()
            print(
                f"WARNING: Could not read "
                f"{os.path.basename(filename)}"
            )

            print(
                f"Reason: "
                f"{trajectory['error']}"
            )

            continue

        trajectories.append(
            trajectory
        )

    return trajectories


def get_valid_impact_locations(
    trajectories
):

    impacts = []

    for trajectory in trajectories:

        impact = trajectory.get(
            "impact"
        )

        if impact is None:

            continue

        impacts.append({

            "source_file":
                trajectory["file"],

            "latitude":
                impact["latitude"],

            "longitude":
                impact["longitude"],

            "altitude_m":
                impact["altitude_m"],

            "speed_m_s":
                impact["speed_m_s"]

        })

    return impacts


def print_dataset_summary():

    print(
        "\nFALCON 9 OBSERVED TRAJECTORY DATA"
    )

    print("=" * 90)

    print(
        f"Data directory:"
    )

    print(
        DATA_DIR
    )

    print()

    files = find_hdf5_files()

    print(
        f"HDF5 files found: "
        f"{len(files)}"
    )

    if not files:

        print()
        print(
            "NO HDF5 FILES WERE FOUND."
        )

        print(
            "Check the folder shown above."
        )

        return

    print()

    for filename in files:

        print(
            f"FOUND: "
            f"{os.path.basename(filename)}"
        )

    trajectories = (
        load_observed_trajectories()
    )

    print()

    print(
        f"Trajectory files loaded: "
        f"{len(trajectories)}"
    )

    total_observed = sum(
        len(
            trajectory["observed"]
        )
        for trajectory in trajectories
    )

    total_model = sum(
        len(
            trajectory["model"]
        )
        for trajectory in trajectories
    )

    impacts = (
        get_valid_impact_locations(
            trajectories
        )
    )

    print(
        f"Observed trajectory points: "
        f"{total_observed}"
    )

    print(
        f"Model trajectory points: "
        f"{total_model}"
    )

    print(
        f"Published impact predictions: "
        f"{len(impacts)}"
    )

    # ---------------------------------------------------------
    # Show the datasets actually present in the files.
    # This is important because the published HDF5 structure
    # may differ slightly between files.
    # ---------------------------------------------------------

    print()

    print(
        "DATASET STRUCTURES"
    )

    print("-" * 90)

    for trajectory in trajectories:

        print()

        print(
            os.path.basename(
                trajectory["file"]
            )
        )

        for dataset in trajectory.get(
            "datasets",
            []
        ):

            print(
                f"  {dataset}"
            )

    # ---------------------------------------------------------
    # Published impact locations
    # ---------------------------------------------------------

    if impacts:

        print()

        print(
            "PUBLISHED IMPACT LOCATIONS"
        )

        print("-" * 90)

        print(
            f"{'File':<45}"
            f"{'Latitude':>15}"
            f"{'Longitude':>15}"
        )

        print("-" * 90)

        for impact in impacts:

            filename = os.path.basename(
                impact["source_file"]
            )

            print(
                f"{filename:<45}"
                f"{impact['latitude']:>15.5f}"
                f"{impact['longitude']:>15.5f}"
            )

    print()

    print(
        "NOTE:"
    )

    print(
        "These are published observational/"
        "ballistic-fit products and are not "
        "outputs from our model."
    )


if __name__ == "__main__":

    print_dataset_summary()