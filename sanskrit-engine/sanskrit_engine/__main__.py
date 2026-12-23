import argparse
import json
from . import join, RULES, inflect, conjugate
from .nominals import CASES, NUMBERS
from .verbs import AFFIX_ENDINGS as VERB_ENDINGS

def main():
    parser = argparse.ArgumentParser(description="Bounded Pāṇinian vowel sandhi")
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("join")
    p.add_argument("left")
    p.add_argument("right")
    p.add_argument("--script", choices=("iast","devanagari"), default="iast")
    p.add_argument("--protected", action="store_true")
    p.add_argument("--boundary", choices=("unspecified","internal","external"), default="unspecified")
    sub.add_parser("rules")
    n = sub.add_parser("inflect", help="regular masculine a-stem surface forms")
    n.add_argument("stem")
    n.add_argument("case", choices=CASES)
    n.add_argument("number", choices=NUMBERS)
    n.add_argument("--script", choices=("iast","devanagari"), default="iast")
    z = sub.add_parser("inflect-neuter", help="regular neuter a-stem forms")
    z.add_argument("stem")
    z.add_argument("case", choices=CASES)
    z.add_argument("number", choices=NUMBERS)
    z.add_argument("--script", choices=("iast","devanagari"), default="iast")
    v = sub.add_parser("conjugate", help="regular class-1 present active surface forms")
    v.add_argument("root")
    v.add_argument("person", choices=tuple(VERB_ENDINGS))
    v.add_argument("number", choices=NUMBERS)
    v.add_argument("--script", choices=("iast","devanagari"), default="iast")
    args = parser.parse_args()
    if args.command == "rules":
        print(json.dumps(RULES, ensure_ascii=False, indent=2))
        return 0
    if args.command == "conjugate":
        try:
            result = conjugate(args.root, args.person, args.number, script=args.script)
        except ValueError as e:
            parser.error(str(e))
        print(json.dumps(result.as_dict(), ensure_ascii=False, indent=2))
        return 0
    if args.command == "inflect-neuter":
        from .neuter import inflect_neuter
        try:
            result = inflect_neuter(args.stem,args.case,args.number,script=args.script)
        except ValueError as e:
            parser.error(str(e))
        print(json.dumps(result.as_dict(),ensure_ascii=False,indent=2))
        return 0
    if args.command == "inflect":
        try:
            result = inflect(args.stem, args.case, args.number, script=args.script)
        except ValueError as e:
            parser.error(str(e))
        print(json.dumps(result.as_dict(), ensure_ascii=False, indent=2))
        return 0
    try:
        result = join(args.left, args.right, script=args.script, protected=args.protected, boundary=args.boundary)
    except ValueError as e:
        parser.error(str(e))
    print(json.dumps(result.as_dict(), ensure_ascii=False, indent=2))
    return 0 if result.status == "applied" else 1

if __name__ == "__main__":
    raise SystemExit(main())
