"""
Position
========

Positioning rules are created using the ``Position`` verb. There are two
forms of this verb:

- a simple positioning, which simply has one or more glyph selectors each
  optionally followed by a value record.
- a contextual positioning, which wraps the main glyphs and value records in
  brackets, and optionally surrounds them with prefix and/or suffix glyphs.

A value record can be specified either as a bare integer, in which case it
represents an X advance adjustment, or a tuple of four integers surrounded by
angle brackets, representing X position, Y position, X advance and Y advance,
or as a dictionary-like structure surrounded by angle brackets, taking the form::

    '<' ( ("xAdvance"| "xPlacement" | "yAdvance" | "yPlacement") '=' integer)+ '>'

Here are examples of each form of the positioning verb::

    # Above nuktas followed by GAF or KAF glyphs should drop down
    # and to the right
    Position @above_nuktas <30 -70 0 0> /^[KG]AF/;

    # Initial forms will get more space if they have consecutive dotted glyphs
    # and appear after a word-final glyph.
    Position @endofword ( @inits 200 ) @below_dots @medis @below_dots;
    # Equivalent to AFDKO:
    #   pos @endofword @inits' 200 @below_dots' @medis' @below_dots';

    # Move marks back and up.
    Position @marks <xPlacement=-50 yPlacement=10>;
    # Equivalent to AFDKO:
    #   pos @marks <-50 10 0 0>;

Positioning rules, as with any "basic" (substitute/position/attach/chain) rule,
can be optionally followed by a list of script/language pairs in double angle brackets.

"""

from fontFeatures import Positioning, ValueRecord
from .Substitute import BASE_GRAMMAR, Substitute_GRAMMAR, Substitute
from .util import extend_args_until

PARSEOPTS = dict(use_helpers=True)

Position_GRAMMAR = Substitute_GRAMMAR

GRAMMAR = BASE_GRAMMAR + """
gspos: glyphselector valuerecord?
gsposes: gspos+
normal_action: gsposes languages?
contextual_action: pre "(" gsposes ")" post languages?
"""

VERBS = ["Position"]


def makeValueRecord(valuerecord):
    if isinstance(valuerecord, dict):
        v = ValueRecord()
        for k in valuerecord["members"]:
            setattr(v, k["dimension"], k["position"].resolve_as_integer())
        return v
    if isinstance(valuerecord, list):
        valuerecord = [v.resolve_as_integer() for v in valuerecord]
        return ValueRecord(*valuerecord)  # Traditional -> list
    return ValueRecord(xAdvance=valuerecord.resolve_as_integer())


class Position(Substitute):
    def contextual_action(self, args):
        args = extend_args_until(args, 4)
        pre, gsposes, post, languages = args
        return [gsposes, languages, pre, post]

    def normal_action(self, args):
        return args

    def valuerecord(self, args):
        return args[0]

    fea_value_record = normal_action
    gsposes = normal_action

    def fez_value_record(self, args):
        ret = []
        while len(args) > 0:
            verb = args.pop(0)
            value = args.pop(0)
            ret.append({"dimension": verb, "position": value})

        return {"members": ret}

    def gspos(self, args):
        # If no valuerecord, append a None
        if len(args) == 1:
            args.append(None)
        return args

    def action(self, args):
        args = args[0]
        args = extend_args_until(args, 4)
        l, languages, pre, post = args
        inputs = []
        valuerecords = []
        pre = [g.resolve(self.parser.fontfeatures, self.parser.font) for g in pre]
        post = [g.resolve(self.parser.fontfeatures, self.parser.font) for g in post]
        for pair in l:
            glyphselector, valuerecord = pair
            inputs.append(
                glyphselector.resolve(self.parser.fontfeatures, self.parser.font)
            )
            if valuerecord:
                valuerecords.append(makeValueRecord(valuerecord))
            else:
                valuerecords.append(None)
        return [
            Positioning(
                inputs,
                valuerecords,
                precontext=None if not pre else pre,
                postcontext=None if not post else post,
                languages=languages,
            )
        ]
