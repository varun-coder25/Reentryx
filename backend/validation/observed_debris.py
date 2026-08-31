"""
Observed Falcon 9 debris locations.

Reference event:
February 19, 2025 Falcon 9 second-stage re-entry.

These coordinates represent reported/recovered debris
locations used for model validation.

They are observational reference points, not model outputs.
"""


OBSERVED_DEBRIS = [

    {
        "id": "D1",
        "type": "Pressure vessel",
        "latitude": 52.353,
        "longitude": 16.828,
        "location": "Poland",
        "confidence": "OBSERVED"
    },

    {
        "id": "D2",
        "type": "Pressure vessel",
        "latitude": 52.314,
        "longitude": 16.871,
        "location": "Poland",
        "confidence": "OBSERVED"
    },

    {
        "id": "D3",
        "type": "Pressure vessel",
        "latitude": 52.428,
        "longitude": 16.363,
        "location": "Poland",
        "confidence": "OBSERVED"
    },

    {
        "id": "D4",
        "type": "Pressure vessel",
        "latitude": 52.415,
        "longitude": 16.462,
        "location": "Poland",
        "confidence": "OBSERVED"
    }
]


def get_observed_debris():

    return OBSERVED_DEBRIS


def print_observed_debris():

    print(
        "\nFALCON 9 OBSERVED DEBRIS DATA"
    )

    print("=" * 85)

    print(
        f"{'ID':<8}"
        f"{'Type':<25}"
        f"{'Latitude':>15}"
        f"{'Longitude':>15}"
        f"  Confidence"
    )

    print("-" * 85)

    for debris in OBSERVED_DEBRIS:

        print(
            f"{debris['id']:<8}"
            f"{debris['type']:<25}"
            f"{debris['latitude']:>15.4f}"
            f"{debris['longitude']:>15.4f}"
            f"  {debris['confidence']}"
        )


if __name__ == "__main__":

    print_observed_debris()