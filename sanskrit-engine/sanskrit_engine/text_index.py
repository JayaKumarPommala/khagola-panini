"""Lossless source indexing and Sanskrit phoneme IR. Python 3.11+."""
from dataclasses import dataclass
import hashlib
import sqlite3
import unicodedata

# SLP1 is used as a stable internal symbol alphabet; IDs are versioned.
V = 'aiufxeoE OAIUFX'.replace(' ', '')
C = 'kKgGNcCjJYwWqQR tTdDnpPbBmyrlvSzshL'.replace(' ', '')
SYMBOLS = V + C + 'MH~'
assert len(set(SYMBOLS)) == len(SYMBOLS) <= 64
IDS = {s:i for i,s in enumerate(SYMBOLS)}
DV = 'अइउऋऌएओऐऔआईऊॠॡ'
assert len(DV)==len(V)
DC = 'कखगघङचछजझञटठडढणतथदधनपफबभमयरलवशषसहळ'
assert len(DC)==len(C)
MAT = dict(zip(V, ['', 'ि','ु','ृ','ॢ','े','ो','ै','ौ','ा','ी','ू','ॄ','ॣ']))
VOW = dict(zip(DV,V))
CON = dict(zip(DC,C))
MATR = {v:k for k,v in MAT.items() if v}
MOD = {'ं':'M','ः':'H','ँ':'~'}
# Explicit input profile. Each spelling denotes a single phoneme.
ROM = dict(zip(['a','i','u','R^i','L^i','e','o','ai','au','A','I','U','R^I','L^I'],V))
ROM.update(dict(zip(['k','kh','g','gh','~N','ch','Ch','j','jh','~n','T','Th','D','Dh','N','t','th','d','dh','n','p','ph','b','bh','m','y','r','l','v','sh','Sh','s','h','L'],C)))
ROM.update({'M':'M','H':'H','.N':'~','aa':'A','ii':'I','uu':'U','RRi':'f','RRI':'F','LLi':'x','LLI':'X','.m':'M','.n':'M','Sa':'INVALID'})
del ROM['Sa']
ROM['S']='z'
# Expand conjunct shortcuts to phoneme sequences. Match source directly.
ROM.update({'x':'kz','kSh':'kz','kS':'kz','GY':'jY','j~n':'jY'})
LEX = sorted(ROM, key=lambda x:(-len(x),x))
@dataclass(frozen=True)
class Event:
    start: int
    end: int
    symbols: str
    kind: str

def byte_offsets(text):
    out=[0]
    for c in text: out.append(out[-1]+len(c.encode('utf-8')))
    return out

def lex(text, profile='devanagari'):
    """Offsets are UTF-8 byte offsets into the unmodified original."""
    if profile not in ('devanagari','itrans53-core'):
        raise ValueError('unknown profile')
    offsets=byte_offsets(text)
    out=[]
    def emit(a,b,s,k):
        out.append(Event(offsets[a],offsets[b],s,k))
    i=0
    while i<len(text):
        c=text[i]
        if profile=='devanagari':
            if c in CON:
                # Consume the consonant and its vowel sign or virama together.
                s=CON[c]; j=i+1
                if j<len(text) and text[j]=='्': j+=1
                elif j<len(text) and text[j] in MATR: s+=MATR[text[j]]; j+=1
                else: s+='a'
                emit(i,j,s,'phoneme'); i=j; continue
            if c in VOW or c in MOD:
                emit(i,i+1,VOW.get(c,MOD.get(c,'')),'phoneme')
            elif c=='ॐ': emit(i,i+1,'','sacred-sign')
            elif c in '।॥' or c in '०१२३४५६७८९': emit(i,i+1,'','surface')
            elif c=='ऽ': emit(i,i+1,'','avagraha')
            elif c in '॒॑॓॔' or 0x1cd0 <= ord(c) <= 0x1cff or 0xa8e0 <= ord(c) <= 0xa8ff or 0x1cda <= ord(c) <= 0x1cda: emit(i,i+1,'','vedic-mark')
            elif c in MATR or c=='्': raise ValueError(f'orphan sign at byte {offsets[i]}')
            elif 0x0900 <= ord(c) <= 0x097f or 0xa8e0 <= ord(c) <= 0xa8ff:
                raise ValueError(f'unsupported Devanagari character at byte {offsets[i]}: {c!r}')
            elif unicodedata.category(c)[0] in 'LM':
                raise ValueError(f'unsupported letter or mark at byte {offsets[i]}: {c!r}')
            else: emit(i,i+1,'','surface')
            i+=1
        else:
            if c.isspace() or c in '|,;।॥':
                emit(i,i+1,'','surface'); i+=1; continue
            if c=='_':
                emit(i,i+1,'','barrier'); i+=1; continue
            if text.startswith('{}',i):
                emit(i,i+2,'','barrier'); i+=2; continue
            if text.startswith('.h',i):
                emit(i,i+2,'','virama'); i+=2; continue
            if text.startswith('.a',i):
                emit(i,i+2,'','avagraha'); i+=2; continue
            tok=next((t for t in LEX if text.startswith(t,i)),None)
            if tok is None: raise ValueError(f'unrecognized ITRANS at byte {offsets[i]}: {text[i:i+8]!r}')
            emit(i,i+len(tok),ROM[tok],'phoneme'); i+=len(tok)
    return out

def ids(events):
    return [IDS[s] for e in events for s in e.symbols]

def mask(symbols):
    return sum(1<<IDS[s] for s in set(symbols))

def open_db(path):
    db=sqlite3.connect(path)
    db.execute('PRAGMA foreign_keys=ON')
    db.executescript("""
    CREATE TABLE IF NOT EXISTS source(
      id INTEGER PRIMARY KEY, work TEXT NOT NULL, witness TEXT NOT NULL,
      locator TEXT NOT NULL, profile TEXT NOT NULL, ir_version TEXT NOT NULL,
      sha256 TEXT NOT NULL, original BLOB NOT NULL,
      UNIQUE(work,witness,locator,profile,ir_version,sha256));
    CREATE TABLE IF NOT EXISTS segment(
      source_id INTEGER NOT NULL REFERENCES source(id), ordinal INTEGER NOT NULL,
      start INTEGER NOT NULL, end INTEGER NOT NULL, symbols TEXT NOT NULL,
      kind TEXT NOT NULL, PRIMARY KEY(source_id,ordinal));
    CREATE INDEX IF NOT EXISTS segment_symbol ON segment(symbols);
    CREATE TABLE IF NOT EXISTS phoneme(
      source_id INTEGER NOT NULL REFERENCES source(id), position INTEGER NOT NULL,
      pid INTEGER NOT NULL, start INTEGER NOT NULL, end INTEGER NOT NULL,
      PRIMARY KEY(source_id,position));
    CREATE INDEX IF NOT EXISTS phoneme_pid ON phoneme(pid,source_id,position);
    """)
    return db

def ingest(db, raw, *, work, witness, locator, profile):
    if not isinstance(raw,bytes): raise TypeError('raw must be UTF-8 bytes')
    text=raw.decode('utf-8',errors='strict')
    events=lex(text,profile)
    digest=hashlib.sha256(raw).hexdigest()
    key=(work,witness,locator,profile,'sanskrit-ir-1',digest)
    with db:
        cur=db.execute('INSERT OR IGNORE INTO source(work,witness,locator,profile,ir_version,sha256,original) VALUES(?,?,?,?,?,?,?)',(*key,raw))
        sid=db.execute('SELECT id FROM source WHERE work=? AND witness=? AND locator=? AND profile=? AND ir_version=? AND sha256=?',key).fetchone()[0]
        if cur.rowcount:
            db.executemany('INSERT INTO segment VALUES(?,?,?,?,?,?)',
                ((sid,i,e.start,e.end,e.symbols,e.kind) for i,e in enumerate(events)))
            db.executemany('INSERT INTO phoneme VALUES(?,?,?,?,?)',
                ((sid,i,IDS[s],e.start,e.end)
                 for i,(s,e) in enumerate((s,e) for e in events for s in e.symbols)))
    return sid

def reconstruct(db,sid):
    row=db.execute('SELECT original FROM source WHERE id=?',(sid,)).fetchone()
    if row is None: raise KeyError(sid)
    raw=row[0]
    spans=db.execute('SELECT start,end FROM segment WHERE source_id=? ORDER BY ordinal',(sid,)).fetchall()
    cursor=0
    for a,b in spans:
        if a!=cursor or b<a: raise ValueError('invalid span coverage')
        cursor=b
    if cursor!=len(raw): raise ValueError('incomplete span coverage')
    return b''.join(raw[a:b] for a,b in spans)

# Each row is a Māheśvara sūtra with its final it marker stored separately.
SUTRAS = [
 ('aiu','R'), ('fx','k'), ('eo','G'), ('EO','c'),
 ('hyvr','w'), ('l','R'), ('YmNRn','m'), ('JB','Y'),
 ('GQD','z'), ('jbgqd','S'), ('KPCWTcwt','v'),
 ('kp','y'), ('Szs','r'), ('h','l')
]

def pratyahara(start, end_row, *, occurrence=0, savarna=False):
    """Compile from a start symbol to a specified it-marker row (zero based).

    Row index disambiguates repeated markers. Savarna expands the five
    homogeneous vowel families, where applicable. No consonant savarna
    expansion or grammatical context is inferred.
    """
    sequence=''.join(row[0] for row in SUTRAS[:end_row+1])
    if not 0 <= end_row < len(SUTRAS): raise ValueError('invalid end row')
    positions=[i for i,c in enumerate(sequence) if c==start]
    if occurrence<0 or occurrence>=len(positions): raise ValueError('start absent')
    members=sequence[positions[occurrence]:]
    if savarna:
        for family in ('aA','iI','uU','fF','xX'):
            if any(c in members for c in family): members+=family
    return mask(members)

def find_class(db, class_mask):
    """Yield indexed phoneme occurrences for a class mask."""
    if class_mask < 0 or class_mask >> len(SYMBOLS): raise ValueError('invalid mask')
    pids=[i for i in range(len(SYMBOLS)) if class_mask & (1<<i)]
    if not pids: return []
    placeholders=','.join('?' for _ in pids)
    return db.execute(
        f'SELECT source_id,position,pid,start,end FROM phoneme WHERE pid IN ({placeholders}) ORDER BY source_id,position',
        pids).fetchall()
