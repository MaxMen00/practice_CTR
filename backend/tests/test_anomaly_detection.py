from app.utils.statistics_utils import compute_case_cost_stats, percentile, z_score


def test_percentile():
    values = [10.0, 20.0, 30.0, 40.0, 50.0]
    assert percentile(values, 50) == 30.0
    assert percentile(values, 95) >= 45.0


def test_compute_case_cost_stats():
    costs = [100.0, 200.0, 300.0, 400.0, 10000.0]
    stats = compute_case_cost_stats(costs)
    assert stats["median"] == 300.0
    assert stats["percentile_95"] > 400.0
    assert stats["iqr_upper_bound"] < 10000.0


def test_z_score_detects_outlier():
    costs = [100.0, 110.0, 120.0, 130.0, 5000.0]
    stats = compute_case_cost_stats(costs)
    score = z_score(5000.0, stats["mean"], stats["stdev"])
    assert score > 3.0
