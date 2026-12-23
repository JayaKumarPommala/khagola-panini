"""SQLite persistence for versioned rules, analyses and ordered derivations.

One run represents one hypothesis for a sentence. Alternative hypotheses use
separate runs. All offsets and source bytes remain in the source index.
"""
import json
import sqlite3
import re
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

def register_rule(db, rule: Rule):
    values = (rule.version,rule.rule_id,rule.text,rule.edition,rule.locator,
              rule.commentary,rule.evidence)
    with db:
        row = db.execute("SELECT * FROM panini_rules WHERE version=? AND rule_id=?",
                         values[:2]).fetchone()
        if row and row != values:
            raise ValueError("rule version is immutable")
        db.execute("INSERT OR IGNORE INTO panini_rules VALUES(?,?,?,?,?,?,?)",values)

def add_scope(db, version, child, parent):
    """Reject cycles and missing references before recording inheritance."""
    with db:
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
