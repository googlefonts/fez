import os

import pytest
from babelfont import load
from fez import FezParser

path, _ = os.path.split(__file__)
fontpath = os.path.join(path, "data", "LibertinusSans-Regular.otf")
font = load(fontpath)


@pytest.fixture
def parser():
    return FezParser(font)


@pytest.mark.parametrize(
    "source,expected_fragments",
    [
        (
            """
            DefineClass @cpspContext = [A V];
            Feature cpsp {
                Position @cpspContext <2 0 4 0> <<latn/dflt>>;
            };
            """,
            ["feature cpsp", "<2 0 4 0>", "script latn;"],
        ),
        (
            """
            DefineClass @cpspContext = [A V];
            Feature cpsp {
                Position @cpspContext <xPlacement=2 xAdvance=4> <<latn/dflt>>;
            };
            """,
            ["feature cpsp", "<2 0 4 0>", "script latn;"],
        ),
        (
            """
            Feature kern {
                Position (A -60) V;
            };
            """,
            ["feature kern", "A'", "-60", "V"],
        ),
        (
            """
            Feature kern {
                Position A (V 200) A <<latn/dflt>>;
            };
            """,
            ["feature kern", "V'", "200", "script latn;"],
        ),
        (
            """
            Feature kern {
                Position A -60 V;
            };
            """,
            ["feature kern", "pos A V -60;"],
        ),
    ],
)
def test_position_verb(parser, source, expected_fragments):
    parser.parseString(source)
    fea = parser.fontfeatures.asFea()
    for fragment in expected_fragments:
        assert fragment in fea
