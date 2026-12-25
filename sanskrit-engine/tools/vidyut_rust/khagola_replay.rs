// JSONL replay of typed, serialized Vidyut inputs. No traces are stored here.
use std::io::{self, BufRead, Write};
use serde_json::{json, Value};
use vidyut_prakriya::{Prakriya, Rule, Vyakarana};
use vidyut_prakriya::args::*;

fn branches(prakriyas: &[Prakriya]) -> Value {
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

fn run(req: Value) -> Result<Value, String> {
    let obj = req.as_object().ok_or("request must be an object")?;
    if obj.len() != 3 || !obj.contains_key("kind") || !obj.contains_key("args") || !obj.contains_key("options") {
        return Err("expected kind, args, options".into());
    }
    let opts = obj["options"].as_object().ok_or("options must be an object")?;
    if opts.len() != 3 { return Err("expected three options".into()); }
    let flag = |k| opts.get(k).and_then(Value::as_bool).ok_or_else(|| format!("bad option {k}"));
    let v = Vyakarana::builder().log_steps(true).is_chandasi(flag("chandasi")?)
            .use_svaras(flag("svaras")?).nlp_mode(flag("nlp")?).build();
    let args = obj["args"].clone();
    macro_rules! call {
        ($type:ty, $method:ident) => {{
            let a: $type = serde_json::from_value(args).map_err(|e| e.to_string())?;
            v.$method(&a)
        }};
    }
    let ps = match obj["kind"].as_str().ok_or("missing kind")? {
        "rust_dhatu" => call!(Dhatu, derive_dhatus),
        "rust_tinanta" => call!(Tinanta, derive_tinantas),
        "rust_subanta" => call!(Subanta, derive_subantas),
        "rust_krdanta" => call!(Krdanta, derive_krdantas),
        "rust_taddhitanta" => call!(Taddhitanta, derive_taddhitantas),
        "rust_pratipadika" => call!(Pratipadika, derive_pratipadikas),
        "rust_stryanta" => call!(Pratipadika, derive_stryantas),
        "rust_samasa" => call!(Samasa, derive_samasas),
        "rust_vakya" => call!(Vec<Pada>, derive_vakyas),
        _ => return Err("unknown Rust request kind".into()),
    };
    Ok(branches(&ps))
}

fn main() {
    if std::env::args().nth(1).as_deref() == Some("--version") {
        println!("khagola-vidyut-replay py-0.4.0 protocol-1");
        return;
    }
    let stdin = io::stdin();
    let mut stdout = io::BufWriter::new(io::stdout().lock());
    for line in stdin.lock().lines() {
        let response = match line {
            Ok(line) => match serde_json::from_str::<Value>(&line) {
                Ok(req) => match std::panic::catch_unwind(|| run(req)) {
                    Ok(Ok(branches)) => json!({"branches": branches}),
                    Ok(Err(error)) => json!({"error": error}),
                    Err(_) => json!({"error": "backend panicked"}),
                },
                Err(e) => json!({"error": e.to_string()}),
            },
            Err(e) => json!({"error": e.to_string()}),
        };
        serde_json::to_writer(&mut stdout, &response).unwrap();
        writeln!(stdout).unwrap();
        stdout.flush().unwrap();
    }
}
