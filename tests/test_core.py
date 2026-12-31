from envdiff import diff_envs, parse_env


def test_parse():
    env = parse_env('# c\nA=1\nexport B="two words"\nC=3 # note\n\nbad line\n')
    assert env == {"A": "1", "B": "two words", "C": "3"}


def test_quoted_values_before_comments():
    text = r"""
A="foo" # comment
B='bar'  # note
C="a # b" # another "quote"
D='  spaced  ' # preserve spaces
E=plain # note
F="say \"hi\" # ok" # note
G="" # empty
"""
    assert parse_env(text) == {
        "A": "foo", "B": "bar", "C": "a # b", "D": "  spaced  ",
        "E": "plain", "F": r'say \"hi\" # ok', "G": "",
    }


def test_diff():
    d = diff_envs({"A": "1", "B": "2", "C": "3"}, {"B": "2", "C": "x", "D": "4"})
    assert d == {"only_a": ["A"], "only_b": ["D"], "changed": ["C"]}
