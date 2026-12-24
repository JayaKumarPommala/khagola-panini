"""Exact search over caller-segmented canonical SLP1 tokens using FTS5.

Hex encoding preserves UTF-8 bytes. Tokens exceeding the FTS5 byte limit are
rejected before indexing and querying. The canonical value is always checked.
"""
import sqlite3

MAX_TOKEN_BYTES = 16384

def encode(token):
    if not isinstance(token,str) or not token:
        raise ValueError("nonempty canonical token required")
    raw = token.encode("utf-8",errors="strict")
    if len(raw) > MAX_TOKEN_BYTES:
        raise ValueError("token exceeds FTS5 safe length")
    return raw.hex()

def install(db):
    db.executescript("""
    CREATE TABLE IF NOT EXISTS canonical_token(
      id INTEGER PRIMARY KEY, witness TEXT NOT NULL, locator TEXT NOT NULL,
      ordinal INTEGER NOT NULL CHECK(ordinal>=0), canonical TEXT NOT NULL COLLATE BINARY,
      hex TEXT NOT NULL, UNIQUE(witness,locator,ordinal));
    CREATE VIRTUAL TABLE IF NOT EXISTS canonical_token_fts USING fts5(
      hex, content='canonical_token', content_rowid='id', tokenize='ascii');
    CREATE TRIGGER IF NOT EXISTS canonical_ai AFTER INSERT ON canonical_token BEGIN
      INSERT INTO canonical_token_fts(rowid,hex) VALUES(new.id,new.hex);
    END;
    CREATE TRIGGER IF NOT EXISTS canonical_ad AFTER DELETE ON canonical_token BEGIN
      INSERT INTO canonical_token_fts(canonical_token_fts,rowid,hex)
      VALUES('delete',old.id,old.hex);
    END;
    CREATE TRIGGER IF NOT EXISTS canonical_au AFTER UPDATE ON canonical_token BEGIN
      INSERT INTO canonical_token_fts(canonical_token_fts,rowid,hex)
      VALUES('delete',old.id,old.hex);
      INSERT INTO canonical_token_fts(rowid,hex) VALUES(new.id,new.hex);
    END;
    """)

def put(db, witness, locator, ordinal, token):
    encoded = encode(token)
    with db:
        db.execute("INSERT INTO canonical_token(witness,locator,ordinal,canonical,hex) VALUES(?,?,?,?,?)",
                   (witness,locator,ordinal,token,encoded))

def find(db, token):
    encoded = encode(token)
    return db.execute("""SELECT t.witness,t.locator,t.ordinal,t.canonical
        FROM canonical_token_fts JOIN canonical_token t ON t.id=canonical_token_fts.rowid
        WHERE canonical_token_fts MATCH ? AND t.canonical = ? COLLATE BINARY
        ORDER BY t.witness,t.locator,t.ordinal""",('"'+encoded+'"',token)).fetchall()

def rebuild(db):
    with db:
        db.execute("INSERT INTO canonical_token_fts(canonical_token_fts) VALUES('rebuild')")
