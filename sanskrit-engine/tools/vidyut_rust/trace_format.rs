use serde_json::{json, Value};
use crate::{Prakriya, Rule};

pub(crate) fn branches(prakriyas: &[Prakriya]) -> Value {
    Value::Array(prakriyas.iter().map(|p| {
        let steps: Vec<Value> = p.history().iter().map(|s| {
            let rule = s.rule();
            let source = match rule {
                Rule::Ashtadhyayi(_) => "Ashtadhyayi",
                Rule::Varttika(_) => "Varttika",
                Rule::Dhatupatha(_) => "Dhatupatha",
                Rule::Unadipatha(_) => "Unadipatha",
                Rule::Linganushasana(_) => "Linganushasana",
                Rule::Phit(_) => "Phit",
                Rule::Kashika(_) => "Kashika",
                Rule::Kaumudi(_) => "Kaumudi",
            };
            json!([source, rule.code(), s.result().iter().map(|t| t.text()).collect::<Vec<_>>()])
        }).collect();
        json!([p.text(), steps])
    }).collect())
}

// Used only in the patched, temporary upstream survey build.
pub(crate) fn capture<T: serde::Serialize + ?Sized>(
    kind: &str, args: &T, p: &[Prakriya], chandasi: bool, svaras: bool, nlp: bool,
) {
    use std::io::Write;
    use std::sync::{Mutex, OnceLock};
    static WRITER: OnceLock<Mutex<std::io::BufWriter<std::fs::File>>> = OnceLock::new();
    let Ok(path) = std::env::var("KHAGOLA_TRACE_CAPTURE") else { return; };
    if p.is_empty() || p.iter().all(|x| x.history().is_empty()) { return; }
    let thread = std::thread::current();
    let test = thread.name().unwrap_or("");
    let record = json!({
        "test": test,
        "request": {"kind": format!("rust_{}", kind), "args": args,
                    "options": {"chandasi": chandasi, "svaras": svaras, "nlp": nlp}},
        "branches": branches(p),
    });
    let writer = WRITER.get_or_init(|| {
        let file = std::fs::OpenOptions::new().create(true).append(true).open(path).unwrap();
        Mutex::new(std::io::BufWriter::new(file))
    });
    let mut out = writer.lock().unwrap();
    serde_json::to_writer(&mut *out, &record).unwrap();
    out.write_all(b"\n").unwrap();
    out.flush().unwrap();
}
