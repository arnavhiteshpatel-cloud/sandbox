"""Hume, Thirteen Principal Upanishads (1921, IA OCR) — helper functions on small fixtures, no network."""
from ananta.ingest import hume_upanishads as H


def test_division_headings_tolerate_ocr_debris():
    assert H.heading("FIRST ADHYAYA", "adhyaya", "brahmana") == (1, 1)
    assert H.heading("Third Brahmana", "adhyaya", "brahmana") == (2, 3)
    assert H.heading("\\ » h/V Fourth Khanda", "prapathaka", "khanda") == (2, 4)
    assert H.heading("The first is the Self.", "adhyaya", "brahmana") is None


def test_running_heads_and_number_readings():
    assert H.is_head("BRIHAD-ARANYAKA UPANISHAD")
    assert H.is_head("UFANISHAD [—3.9")
    assert not H.is_head("In the beginning this world was Soul (Atman) alone in the form of a Person.")
    assert H.num_values("I a") == {12}            # OCR 'I a' for 12
    assert H.num_values("S") == {5, 8}
    m, vals = H._strict_num("9 (1). By whom impelled", inner=True)     # Kena: the inner number is the verse
    assert m and vals == {1}
    m, vals = H._strict_num("9 (1). By whom impelled", inner=False)    # Kauṣītaki: the outer number
    assert vals == {9}


def test_compare_counts_maps_deeper_sanskrit_refs_to_hume_depth():
    hume = ["1.1", "1.2", "2.1", "2.2", "2.3"]
    sk = ["1.1", "1.2.1", "1.2.2", "2.1", "2.2"]          # 1.2 subdivided in the Sanskrit edition; 2.3 lacking
    assert H.compare_counts(hume, sk) == ["2: Hume 3 / Sanskrit 2"]
    assert H.compare_counts(["1", "2"], ["1", "2"]) == []
