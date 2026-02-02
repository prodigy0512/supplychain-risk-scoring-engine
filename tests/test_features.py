from core.features import sanitize_features, FEATURE_COLUMNS

def test_sanitize_features_has_all_columns():
    feats = sanitize_features({"fill_rate": None, "below_safety_flag": None})
    assert set(feats.keys()) == set(FEATURE_COLUMNS)
    assert 0 <= feats["fill_rate"] <= 1.0
