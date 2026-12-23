"""SQLite persistence for versioned rules, analyses and ordered derivations.

One run represents one hypothesis for a sentence. Alternative hypotheses use
separate runs. All offsets and source bytes remain in the source index.
"""
import json
import sqlite3
from dataclasses import asdict
from .registry import Rule, FeatureBundle

SCHEMA = """
CREATE TABLE IF NOT EXISTS grammar_version(
 version TEXT PRIMARY KEY, description TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS panini_rules(
 version TEXT NOT NULL REFERENCES grammar_version(version),
 rule_id TEXT NOT NULL, text TEXT NOT NULL, edition TEXT NOT NULL,
 locator TEXT NOT NULL, commentary TEXT NOT NULL, evidence TEXT NOT NULL,
 PRIMARY KEY(version,rule_id));
CREATE TABLE IF NOT EXISTS rule_scope(
 version TEXT NOT NULL, child TEXT NOT NULL, parent TEXT NOT NULL,
 PRIMARY KEY(version,child,parent),
 FOREIGN KEY(version,child) REFERENCES panini_rules(version,rule_id),
 FOREIGN KEY(version,parent) REFERENCES panini_rules(version,rule_id),
 CHECK(child<>parent));
CREATE TABLE IF NOT EXISTS scope_binding(
 version TEXT NOT NULL, rule_id TEXT NOT NULL, name TEXT NOT NULL, value TEXT NOT NULL,
 source_rule TEXT NOT NULL, PRIMARY KEY(version,rule_id,name),
 FOREIGN KEY(version,rule_id) REFERENCES panini_rules(version,rule_id),
 FOREIGN KEY(version,source_rule) REFERENCES panini_rules(version,rule_id));
CREATE TABLE IF NOT EXISTS scope_omission(
 version TEXT NOT NULL, rule_id TEXT NOT NULL, name TEXT NOT NULL,
 PRIMARY KEY(version,rule_id,name),
 FOREIGN KEY(version,rule_id) REFERENCES panini_rules(version,rule_id));
CREATE TABLE IF NOT EXISTS precedence_ground(
 version TEXT NOT NULL, winner TEXT NOT NULL, loser TEXT NOT NULL,
 basis TEXT NOT NULL, source_rule TEXT NOT NULL, explanation TEXT NOT NULL,
 PRIMARY KEY(version,winner,loser),
 FOREIGN KEY(version,winner) REFERENCES panini_rules(version,rule_id),
 FOREIGN KEY(version,loser) REFERENCES panini_rules(version,rule_id),
 FOREIGN KEY(version,source_rule) REFERENCES panini_rules(version,rule_id),
 CHECK(winner<>loser));
CREATE TABLE IF NOT EXISTS analysis_run(
 id INTEGER PRIMARY KEY, version TEXT NOT NULL REFERENCES grammar_version(version),
 label TEXT NOT NULL, UNIQUE(id,version));
CREATE TABLE IF NOT EXISTS word_analysis(
 run_id INTEGER NOT NULL REFERENCES analysis_run(id), token INTEGER NOT NULL CHECK(token>=0),
 surface TEXT NOT NULL, lemma TEXT NOT NULL, features TEXT NOT NULL,
 phoneme_mask_u64_hex TEXT,
 PRIMARY KEY(run_id,token),
 CHECK(phoneme_mask_u64_hex IS NULL OR
 (length(phoneme_mask_u64_hex)=16 AND phoneme_mask_u64_hex NOT GLOB '*[^0-9a-f]*')));
CREATE TABLE IF NOT EXISTS analysis_rule_applications(
 run_id INTEGER NOT NULL, token INTEGER NOT NULL, ordinal INTEGER NOT NULL CHECK(ordinal>=0),
 version TEXT NOT NULL, rule_id TEXT NOT NULL, operation TEXT NOT NULL,
 before_text TEXT NOT NULL, after_text TEXT NOT NULL,
 PRIMARY KEY(run_id,token,ordinal),
 FOREIGN KEY(run_id,token) REFERENCES word_analysis(run_id,token),
 FOREIGN KEY(run_id,version) REFERENCES analysis_run(id,version),
 FOREIGN KEY(version,rule_id) REFERENCES panini_rules(version,rule_id));
CREATE TABLE IF NOT EXISTS syntactic_relations(
 run_id INTEGER NOT NULL, head INTEGER NOT NULL, dependent INTEGER NOT NULL,
 relation_type TEXT NOT NULL, evidence TEXT NOT NULL,
 PRIMARY KEY(run_id,head,dependent,relation_type),
 FOREIGN KEY(run_id,head) REFERENCES word_analysis(run_id,token),
 FOREIGN KEY(run_id,dependent) REFERENCES word_analysis(run_id,token),
 CHECK(head<>dependent));
"""

def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.execute("PRAGMA foreign_keys=ON")
    db.executescript(SCHEMA)
    return db

def register_version(db, version, description):
    if not version.strip() or not description.strip():
        raise ValueError("version and description required")
    with db:
        row = db.execute("SELECT description FROM grammar_version WHERE version=?",(version,)).fetchone()
        if row and row[0] != description:
            raise ValueError("version metadata is immutable")
        db.execute("INSERT OR IGNORE INTO grammar_version VALUES(?,?)",(version,description))

def _frozen(db, version):
    return db.execute("SELECT 1 FROM analysis_run WHERE version=? LIMIT 1",(version,)).fetchone() is not None

def register_rule(db, rule: Rule):
    values = (rule.version,rule.rule_id,rule.text,rule.edition,rule.locator,
              rule.commentary,rule.evidence)
    with db:
        row = db.execute("SELECT * FROM panini_rules WHERE version=? AND rule_id=?",
                         values[:2]).fetchone()
        if row and row != values:
            raise ValueError("rule version is immutable")
        if row is None and _frozen(db,rule.version):
            raise ValueError("used grammar version is frozen; create a new version")
        db.execute("INSERT OR IGNORE INTO panini_rules VALUES(?,?,?,?,?,?,?)",values)

def add_scope(db, version, child, parent):
    """Reject cycles and missing references before recording inheritance."""
    with db:
        if _frozen(db,version):
            if db.execute("SELECT 1 FROM rule_scope WHERE version=? AND child=? AND parent=?",
                          (version,child,parent)).fetchone():
                return
            raise ValueError("used grammar version is frozen; create a new version")
        edges = db.execute("SELECT child,parent FROM rule_scope WHERE version=?",(version,)).fetchall()
        pending, seen = [parent], set()
        while pending:
            node = pending.pop()
            if node == child:
                raise ValueError("cyclic scope")
            if node not in seen:
                seen.add(node)
                pending.extend(p for c,p in edges if c == node)
        db.execute("INSERT OR IGNORE INTO rule_scope VALUES(?,?,?)",(version,child,parent))

def create_run(db, version, label):
    with db:
        return db.execute("INSERT INTO analysis_run(version,label) VALUES(?,?)",
                          (version,label)).lastrowid

def add_word(db, run, token, surface, lemma, features: FeatureBundle, mask=None):
    if not isinstance(features,FeatureBundle):
        raise TypeError("FeatureBundle required")
    if mask is not None and (type(mask) is not int or not 0 <= mask < 1 << 64):
        raise ValueError("mask must be an unsigned 64-bit integer")
    with db:
        db.execute("INSERT INTO word_analysis VALUES(?,?,?,?,?,?)",
            (run,token,surface,lemma,json.dumps(asdict(features),ensure_ascii=False,sort_keys=True),
             None if mask is None else f"{mask:016x}"))

def save_trace(db, run, token, events):
    """Append in order. Every event must reference the run's rule version."""
    events = tuple(events)
    with db:
        row = db.execute("SELECT version FROM analysis_run WHERE id=?",(run,)).fetchone()
        if row is None:
            raise KeyError(run)
        version = row[0]
        start = db.execute("SELECT COALESCE(MAX(ordinal)+1,0) FROM analysis_rule_applications WHERE run_id=? AND token=?",
                           (run,token)).fetchone()[0]
        db.executemany("INSERT INTO analysis_rule_applications VALUES(?,?,?,?,?,?,?,?)",
            ((run,token,start+i,version,e.rule,e.operation,e.before,e.after)
             for i,e in enumerate(events)))

def read_trace(db, run, token):
    from .trace import Event
    return tuple(Event(*row) for row in db.execute(
        "SELECT rule_id,operation,before_text,after_text FROM analysis_rule_applications WHERE run_id=? AND token=? ORDER BY ordinal",
        (run,token)))

RELATIONS = frozenset(("kartṛ","karman","karaṇa","sampradāna","apādāna",
                       "adhikaraṇa","sambandha","viśeṣaṇa"))

def add_relation(db, run, head, dependent, relation, evidence):
    """Store an explicit analysis edge. Relation labels are a local inventory."""
    if relation not in RELATIONS or not evidence.strip():
        raise ValueError("known relation and evidence required")
    with db:
        edges = db.execute("SELECT head,dependent FROM syntactic_relations WHERE run_id=?",
                           (run,)).fetchall()
        pending, seen = [dependent], set()
        while pending:
            node = pending.pop()
            if node == head:
                raise ValueError("cyclic dependency")
            if node not in seen:
                seen.add(node)
                pending.extend(d for h,d in edges if h == node)
        db.execute("INSERT INTO syntactic_relations VALUES(?,?,?,?,?)",
                   (run,head,dependent,relation,evidence))

def set_scope(db, version, scope):
    """Persist a curated scope, validating inherited bindings and references."""
    with db:
        if _frozen(db,version):
            parents = {p for (p,) in db.execute("SELECT parent FROM rule_scope WHERE version=? AND child=?",(version,scope.rule))}
            bindings = set(db.execute("SELECT name,value,source_rule FROM scope_binding WHERE version=? AND rule_id=?",(version,scope.rule)))
            omissions = {n for (n,) in db.execute("SELECT name FROM scope_omission WHERE version=? AND rule_id=?",(version,scope.rule))}
            if (parents == set(scope.parents) and bindings == {(b.name,b.value,b.source) for b in scope.local}
                    and omissions == set(scope.omit)):
                return
            raise ValueError("used grammar version is frozen; create a new version")
        db.execute("SAVEPOINT scope_update")
        try:
            db.execute("DELETE FROM rule_scope WHERE version=? AND child=?",(version,scope.rule))
            db.execute("DELETE FROM scope_binding WHERE version=? AND rule_id=?",(version,scope.rule))
            db.execute("DELETE FROM scope_omission WHERE version=? AND rule_id=?",(version,scope.rule))
            for parent in scope.parents:
                db.execute("INSERT INTO rule_scope VALUES(?,?,?)",(version,scope.rule,parent))
            for b in scope.local:
                db.execute("INSERT INTO scope_binding VALUES(?,?,?,?,?)",
                           (version,scope.rule,b.name,b.value,b.source))
            for name in scope.omit:
                db.execute("INSERT INTO scope_omission VALUES(?,?,?)",(version,scope.rule,name))
            load_scopes(db,version)
        except Exception:
            db.execute("ROLLBACK TO scope_update")
            raise
        finally:
            db.execute("RELEASE scope_update")

def load_scopes(db, version):
    from .rule_scope import Scope, Binding, ScopeRegistry
    ids = set()
    parents, local, omissions = {}, {}, {}
    for child,parent in db.execute("SELECT child,parent FROM rule_scope WHERE version=? ORDER BY child,parent",(version,)):
        ids.update((child,parent))
        parents.setdefault(child,[]).append(parent)
    for rule,name,value,source in db.execute("SELECT rule_id,name,value,source_rule FROM scope_binding WHERE version=? ORDER BY rule_id,name",(version,)):
        ids.add(rule)
        local.setdefault(rule,[]).append(Binding(name,value,source))
    for rule,name in db.execute("SELECT rule_id,name FROM scope_omission WHERE version=? ORDER BY rule_id,name",(version,)):
        ids.add(rule)
        omissions.setdefault(rule,[]).append(name)
    registry = ScopeRegistry(Scope(r,tuple(parents.get(r,())),tuple(local.get(r,())),
                                   tuple(omissions.get(r,()))) for r in sorted(ids))
    for r in ids:
        registry.resolve(r)
    return registry

def add_ground(db, version, ground):
    """Store explicit precedence evidence, rejecting cyclic policies."""
    from .engine import Policy
    if not ground.explanation.strip() or not ground.basis.strip():
        raise ValueError("precedence basis and explanation required")
    with db:
        edges = db.execute("SELECT winner,loser FROM precedence_ground WHERE version=?",(version,)).fetchall()
        Policy(edges+[(ground.winner,ground.loser)])
        values = (version,ground.winner,ground.loser,ground.basis,ground.source,ground.explanation)
        existing = db.execute("SELECT * FROM precedence_ground WHERE version=? AND winner=? AND loser=?",
                              values[:3]).fetchone()
        if existing and existing != values:
            raise ValueError("precedence evidence already recorded")
        if existing is None and _frozen(db,version):
            raise ValueError("used grammar version is frozen; create a new version")
        db.execute("INSERT OR IGNORE INTO precedence_ground VALUES(?,?,?,?,?,?)",values)

def load_grounds(db, version):
    from .paribhasha import Ground
    return tuple(Ground(*row) for row in db.execute(
        "SELECT winner,loser,basis,source_rule,explanation FROM precedence_ground WHERE version=? ORDER BY winner,loser",
        (version,)))
