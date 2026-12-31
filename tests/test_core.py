from envdiff import diff_envs, parse_env


def test_parse():
    env = parse_env('# c\nA=1\nexport B="two words"\nC=3 # note\n\nbad line\n')
    assert env == {"A": "1", "B": "two words", "C": "3"}


def test_parse_quoted_values_with_inline_comments():
    env = parse_env(
        'A="foo" # comment\nB=\'bar\' # comment\n'
        'C="a # b" # comment\nD=plain # note\n'
    )
    assert env == {"A": "foo", "B": "bar", "C": "a # b", "D": "plain"}


def test_quoted_comment_does_not_extend_value():
    text = r"""
A="foo" # use "bar" # later
B='  spaced  ' # was 'old' # note
C="say \"hi\" # ok" # ignored
D="" # empty
"""
    assert parse_env(text) == {
        "A": "foo", "B": "  spaced  ", "C": r'say \"hi\" # ok', "D": "",
    }


def test_diff():
    d = diff_envs({"A": "1", "B": "2", "C": "3"}, {"B": "2", "C": "x", "D": "4"})
    assert d == {"only_a": ["A"], "only_b": ["D"], "changed": ["C"]}
