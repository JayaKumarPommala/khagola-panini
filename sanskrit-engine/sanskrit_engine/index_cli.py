"""Command-line access to the lossless source index."""
import argparse
import json
from pathlib import Path
from . import text_index as index


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    ingest = sub.add_parser('ingest')
    ingest.add_argument('database')
    ingest.add_argument('file', type=Path)
    for name in ('work', 'witness', 'locator'):
        ingest.add_argument('--' + name, required=True)
    ingest.add_argument('--profile', choices=('devanagari', 'itrans53-core'), required=True)
    restore = sub.add_parser('restore')
    restore.add_argument('database')
    restore.add_argument('source_id', type=int)
    restore.add_argument('output', type=Path)
    query = sub.add_parser('class')
    query.add_argument('database')
    query.add_argument('start', help='SLP1 start symbol')
    query.add_argument('end_row', type=int, help='zero-based Māheśvara row')
    query.add_argument('--savarna', action='store_true')
    args = parser.parse_args()
    db = index.open_db(args.database)
    try:
        if args.command == 'ingest':
            print(index.ingest(db, args.file.read_bytes(), work=args.work,
                  witness=args.witness, locator=args.locator, profile=args.profile))
        elif args.command == 'restore':
            raw = index.reconstruct(db, args.source_id)
            with args.output.open('xb') as out:
                out.write(raw)
        else:
            mask = index.pratyahara(args.start, args.end_row, savarna=args.savarna)
            print(json.dumps(index.find_class(db, mask)))
    finally:
        db.close()


if __name__ == '__main__':
    main()
