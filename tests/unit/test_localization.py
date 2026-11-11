from locusq.core.localization import LocalizationIndex, RegionEstimate


def test_observation_updates_density_and_ranking() -> None:
    index = LocalizationIndex()
    index.upsert(RegionEstimate("dense", 0, 100))
    index.upsert(RegionEstimate("sparse", 100, 200))
    index.observe("dense", 20, 25)
    index.observe("sparse", 1, 25)
    assert index.get("dense").estimated_matches == 80
    assert index.ranked()[0].region_id == "dense"

