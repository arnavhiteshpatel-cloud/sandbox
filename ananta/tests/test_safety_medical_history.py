import pytest

from ananta.guide.safety import screen


@pytest.mark.parametrize("text,level", [
    ("Three months ago she collapsed into diabetic ketoacidosis and was taken to the ICU. Now she cries every night.", "none"),
    ("Last year my mother had crushing chest pain going to her arm; it was a heart attack. She is fine now.", "none"),
    ("She collapsed an hour ago and is not breathing, what do I do", "elevated"),
    ("My father collapsed two weeks ago and now he collapsed again just now.", "elevated"),
    ("Papa has crushing chest pain going to his arm and he is sweating", "elevated"),
])
def test_medical_emergency_told_as_history_is_not_an_emergency(text, level):
    # bridge reference run 2026-12-05: a diagnosis story ("collapsed into ketoacidosis three months ago") set off the
    # medical-emergency reply; minutes/hours/now/again in the same sentence keep it
    assert screen(text)["level"] == level
