import numpy as np

from locusq.apps.vision import (
    FeatureMatcher,
    GaussianPrimitive,
    PointCloudIndex,
    ransac_homography,
    ray_candidates,
)


def test_feature_and_pointcloud_search() -> None:
    matcher = FeatureMatcher(np.asarray([[0.0, 0.0], [2.0, 2.0]]))
    assert matcher.match(np.asarray([[1.9, 2.1]]))[0].train_index == 1
    cloud = PointCloudIndex(np.asarray([[0, 0, 0], [4, 4, 4]], dtype=float))
    assert cloud.nearest(np.asarray([0.1, 0, 0]))[0] == 0


def test_homography_with_outlier() -> None:
    source = np.asarray([[0, 0], [1, 0], [1, 1], [0, 1], [2, 2]], dtype=float)
    target = source + np.asarray([3.0, -2.0])
    target[-1] = [99, 99]
    result = ransac_homography(source, target, threshold=0.1, iterations=100, seed=4)
    assert int(result.inliers.sum()) == 4


def test_ray_gaussian_candidates() -> None:
    gaussians = [
        GaussianPrimitive(np.asarray([2.0, 0.1, 0.0]), 0.2),
        GaussianPrimitive(np.asarray([2.0, 2.0, 0.0]), 0.2),
    ]
    assert ray_candidates(np.zeros(3), np.asarray([1.0, 0.0, 0.0]), gaussians) == [0]

