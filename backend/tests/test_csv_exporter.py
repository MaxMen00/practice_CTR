from app.utils.csv_exporter import rows_to_csv


def test_rows_to_csv_adds_bom_and_header():
    content = rows_to_csv(["a", "b"], [[1, 2], [3, 4]])

    assert content.startswith("\ufeff")
    assert "a,b" in content
    assert "1,2" in content
    assert "3,4" in content
