//! Consolidation expérimentale d'un instantané. Le moteur ne charge aucun modèle.
use anyhow::{ensure, Context, Result};
use serde_json::{json, Value};
use sha2::{Digest, Sha256};
use std::{
    collections::{BTreeMap, BTreeSet},
    env, fs,
    io::{self, Read},
};

const DEFAULT: &str = include_str!("../../../psychology/scoring/config.json");
const CATALOG: &str = include_str!("../../../psychology/referential.json");
const DIMS: [&str; 5] = ["F", "G", "D", "E", "N"];
fn array<'a>(v: &'a Value, k: &str) -> Result<&'a Vec<Value>> {
    v[k].as_array()
        .with_context(|| format!("Tableau absent : {k}"))
}
fn number(v: &Value) -> Result<u64> {
    v.as_u64().context("Entier positif ou nul attendu")
}
fn id(v: &Value) -> Result<u64> {
    number(&v["version"])
}
fn pct(n: usize, d: usize) -> f64 {
    100. * n as f64 / d as f64
}
fn rounded(v: f64) -> f64 {
    (v * 100.).round() / 100.
}
fn day(v: &Value) -> Option<i64> {
    let t = v.as_f64()?;
    if t.abs() > 253402300799. {
        return None;
    }
    Some((t / 86400.).floor() as i64)
}
// Conversion grégorienne par cycles de 400 ans, depuis le jour Unix.
fn calendar_month(day: i64) -> String {
    let z = day + 719468;
    let era = z.div_euclid(146097);
    let elapsed = z.rem_euclid(146097);
    let year_in_era = (elapsed - elapsed / 1460 + elapsed / 36524 - elapsed / 146096) / 365;
    let day_in_year = elapsed - (365 * year_in_era + year_in_era / 4 - year_in_era / 100);
    let march_month = (5 * day_in_year + 2) / 153;
    let month = if march_month < 10 {
        march_month + 3
    } else {
        march_month - 9
    };
    let year = year_in_era + era * 400 + i64::from(month <= 2);
    format!("{year:04}-{month:02}")
}

fn period_summary(periods: BTreeMap<String, (usize, usize)>) -> Value {
    json!(periods
        .into_iter()
        .map(|(key, (total, hits))| (
            key,
            json!({"messages_examinés":total,
        "incidents_retenus":hits,"fréquence_observée":rounded(pct(hits,total))})
        ))
        .collect::<BTreeMap<_, _>>())
}

fn intensity(dims: &[Option<f64>; 5], weights: &[u64]) -> Option<f64> {
    let mut sum = 0.;
    for (x, w) in dims.iter().zip(weights) {
        if *w > 0 {
            sum += (*x)? * *w as f64;
        }
    }
    Some(rounded(sum / 100.))
}

struct Quality {
    examined: usize,
    omitted: usize,
    uncertain: usize,
    min_n: usize,
    min_support: usize,
}
impl Quality {
    fn result(&self, value: Option<f64>, support: &BTreeSet<u64>) -> Value {
        let sufficient = self.examined >= self.min_n && support.len() >= self.min_support;
        let value = value.filter(|_| sufficient).map(rounded);
        let coverage = if self.examined == 0 && self.omitted == 0 {
            0.
        } else {
            100. * self.examined as f64 / (self.examined as f64 + self.omitted as f64)
        };
        let confidence = if value.is_none() {
            "non évaluable"
        } else if coverage >= 90. && self.uncertain == 0 && support.len() >= 10 {
            "modérée"
        } else {
            "faible"
        };
        json!({"valeur":value,"statut":if value.is_some(){"Évaluable"}else{"Non évaluable"},"confiance":confidence,"versions_sources":support})
    }
}

fn score(input: &Value, cfg: &Value) -> Result<Value> {
    let catalog: Value = serde_json::from_str(CATALOG)?;
    ensure!(
        cfg["version"] == "1.0" && cfg["poids"].as_object().is_some_and(|o| o.len() == 5),
        "Configuration incompatible"
    );
    ensure!(
        input["référentiel"] == catalog["metadata"]["version"],
        "Référentiel incompatible"
    );
    let weights = DIMS
        .iter()
        .map(|k| number(&cfg["poids"][k]))
        .collect::<Result<Vec<_>>>()?;
    ensure!(
        weights.iter().all(|w| *w <= 100) && weights.iter().sum::<u64>() == 100,
        "Poids invalides"
    );
    let gravity = array(cfg, "gravite_par_famille")?;
    ensure!(
        gravity.len() == 18 && gravity.iter().all(|v| v.as_u64().is_some_and(|x| x <= 100)),
        "Gravités invalides"
    );
    let examined = number(&input["messages_examinés"])? as usize;
    let events = array(input, "événements")?;
    let q = Quality {
        examined,
        omitted: array(input, "non_évalués")?.len(),
        uncertain: events.iter().filter(|e| e["revue"] != "retenir").count(),
        min_n: number(&cfg["minimum_messages"])? as usize,
        min_support: number(&cfg["minimum_preuves"])? as usize,
    };
    ensure!(q.min_n > 0 && q.min_support > 0, "Seuil nul");
    let mut coverage = BTreeMap::new();
    let mut days = BTreeMap::new();
    if let Some(messages) = input.get("messages_sources") {
        for m in messages.as_array().context("Couverture invalide")? {
            ensure!(
                coverage.insert(id(m)?, m).is_none(),
                "Version source dupliquée"
            );
            if let Some(d) = day(&m["horodatage"]) {
                *days.entry(d).or_insert(0usize) += 1;
            }
        }
        ensure!(coverage.len() == examined, "Dénominateur incohérent");
    }
    let rules: BTreeMap<_, _> = array(&catalog, "rules")?
        .iter()
        .map(|r| (r["rule_id"].as_str().unwrap(), r))
        .collect();
    let mut reviewed = BTreeMap::new();
    for e in events {
        let v = id(e)?;
        ensure!(reviewed.insert(v, e).is_none(), "Événement dupliqué");
        ensure!(
            matches!(
                e["revue"].as_str(),
                Some("retenir" | "écarter" | "incertain")
            ),
            "Revue invalide"
        );
        if !coverage.is_empty() {
            let m = coverage.get(&v).context("Version hors couverture")?;
            ensure!(
                m["conversation"] == e["conversation"] && m["horodatage"] == e["horodatage"],
                "Source incohérente"
            );
        }
    }
    ensure!(
        reviewed.len() <= examined,
        "Plus d’événements que de messages examinés"
    );
    let mut accepted = BTreeMap::new();
    for h in array(input, "hypothèses_conditionnelles")? {
        let r = rules
            .get(h["règle"].as_str().context("Règle absente")?)
            .context("Règle inconnue")?;
        ensure!(
            h["catégorie_candidate"] == r["category"],
            "Catégorie incohérente"
        );
        let mut versions = BTreeSet::new();
        let mut conversations = BTreeSet::new();
        for v in array(h, "versions_sources")? {
            let v = number(v)?;
            let e = reviewed.get(&v).context("Preuve absente")?;
            ensure!(
                e["revue"] == "retenir"
                    && e["règle_candidate"] == r["rule_id"]
                    && e["observation"]["type"] == r["conditions"]["event_type"]
                    && e["observation"]["citation"]
                        .as_str()
                        .is_some_and(|s| !s.trim().is_empty())
                    && e["localisateur"].is_string(),
                "Preuve incompatible"
            );
            ensure!(
                versions.insert(v)
                    && accepted
                        .insert(v, r["category"].as_str().unwrap())
                        .is_none(),
                "Preuve comptée deux fois"
            );
            conversations.insert(e["conversation"].as_str().context("Conversation absente")?);
        }
        ensure!(
            versions.len() >= number(&r["conditions"]["minimum_occurrences"])? as usize
                && conversations.len()
                    >= number(&r["conditions"]["minimum_distinct_conversations"])? as usize,
            "Seuil de règle non atteint"
        );
    }
    let mut indices = BTreeMap::new();
    for (name, categories) in [
        ("IQRE", &["PRO-", "PSY-"][..]),
        ("ITC", &["PSY-"]),
        ("IPR", &["PSY-04", "PSY-09", "PSY-14", "PSY-17"]),
        ("IRC", &["PRO-01"]),
        ("ICC", &["PRO-06"]),
        ("ICP", &["PRO-04"]),
        ("ICR", &["PRO-08", "PSY-18"]),
        ("IRR", &["PSY-08", "PSY-15", "PSY-16", "PSY-18"]),
    ] {
        let support: BTreeSet<_> = accepted
            .iter()
            .filter(|(_, c)| categories.iter().any(|prefix| c.starts_with(prefix)))
            .map(|(v, _)| *v)
            .collect();
        let value = if support.is_empty() {
            None
        } else if name == "IQRE" || name == "ICR" {
            Some(pct(
                support
                    .iter()
                    .filter(|v| accepted[v].starts_with("PRO-"))
                    .count(),
                support.len(),
            ))
        } else {
            Some(pct(support.len(), examined))
        };
        indices.insert(name, q.result(value, &support));
    }
    let mut incidents_by_day: BTreeMap<i64, BTreeSet<u64>> = BTreeMap::new();
    for (&v, c) in &accepted {
        if c.starts_with("PSY-") {
            if let Some(d) = coverage.get(&v).and_then(|m| day(&m["horodatage"])) {
                incidents_by_day.entry(d).or_default().insert(v);
            }
        }
    }
    let mut chronology = BTreeMap::new();
    let mut weeks = BTreeMap::new();
    let mut months = BTreeMap::new();
    for (&d, &n) in &days {
        let incidents = incidents_by_day.remove(&d).unwrap_or_default();
        let monday = d - (d + 3).rem_euclid(7);
        for slot in [
            weeks.entry(monday.to_string()).or_insert((0, 0)),
            months.entry(calendar_month(d)).or_insert((0, 0)),
        ] {
            slot.0 += n;
            slot.1 += incidents.len();
        }
        chronology.insert(d,json!({"messages_examinés":n,"incidents_retenus":incidents.len(),"fréquence_observée":rounded(pct(incidents.len(),n)),"versions_incidents":incidents}));
    }
    let mut families = BTreeMap::new();
    for (i, g) in gravity.iter().enumerate() {
        let code = format!("PSY-{:02}", i + 1);
        let support: BTreeSet<_> = accepted
            .iter()
            .filter(|(_, c)| **c == code)
            .map(|(v, _)| *v)
            .collect();
        let mut hits = BTreeMap::new();
        for v in &support {
            if let Some(d) = day(&reviewed[v]["horodatage"]) {
                *hits.entry(d).or_insert(0usize) += 1;
            }
        }
        let mut resolved = 0;
        let mut refused = 0;
        let mut outcome_sources = BTreeSet::new();
        for (v, c) in &accepted {
            if !matches!(*c, "PRO-08" | "PSY-18") {
                continue;
            }
            if let Some(parent) = coverage.get(v).and_then(|m| m["parent_version"].as_u64()) {
                if support.contains(&parent)
                    && reviewed[v]["conversation"] == reviewed[&parent]["conversation"]
                {
                    if *c == "PRO-08" {
                        resolved += 1
                    } else {
                        refused += 1
                    }
                    outcome_sources.insert(*v);
                }
            }
        }
        let dated =
            days.len() >= 2 && days.values().sum::<usize>() == examined && !support.is_empty();
        let mut escalation = None;
        if dated {
            let split = *days.keys().nth(days.len() / 2).unwrap();
            let before = days.range(..split).map(|(_, n)| n).sum();
            let after = days.range(split..).map(|(_, n)| n).sum();
            escalation = Some(
                (pct(hits.range(split..).map(|(_, n)| n).sum(), after)
                    - pct(hits.range(..split).map(|(_, n)| n).sum(), before))
                .max(0.),
            );
        }
        let dims = [
            (!support.is_empty()).then(|| pct(support.len(), examined)),
            (!support.is_empty()).then(|| g.as_f64().unwrap()),
            dated.then(|| pct(hits.len(), days.len())),
            escalation,
            (resolved + refused > 0).then(|| pct(refused, resolved + refused)),
        ];
        let mut result = q.result(intensity(&dims, &weights), &support);
        result["dimensions"] = json!(DIMS
            .iter()
            .zip(dims)
            .map(|(k, v)| (*k, v.map(rounded)))
            .collect::<BTreeMap<_, _>>());
        result["versions_issues_explicites"] = json!(outcome_sources);
        families.insert(code, result);
    }
    Ok(
        json!({"version_scoring":"1.0","empreinte_configuration":format!("{:x}",Sha256::digest(serde_json::to_vec(cfg)?)),"patient":input["patient"],"import":input["import"],"référentiel":input["référentiel"],"indicateurs":indices,"familles":families,"jours_UTC_depuis_1970":chronology,"semaines_lundi_UTC_depuis_1970":period_summary(weeks),"mois_UTC":period_summary(months),"messages_sans_jour_observable":examined-days.values().sum::<usize>(),"couverture":{"examinés":examined,"omis":q.omitted,"revues_non_retenues":q.uncertain}}),
    )
}

fn main() -> Result<()> {
    let args: Vec<_> = env::args_os().skip(1).collect();
    ensure!(
        args.len() <= 1,
        "Usage : psyche-scoring [CONFIG.json] < analyse.json"
    );
    let cfg = if let Some(path) = args.first() {
        fs::read_to_string(path)?
    } else {
        DEFAULT.to_string()
    };
    let mut source = String::new();
    io::stdin().read_to_string(&mut source)?;
    println!(
        "{}",
        serde_json::to_string_pretty(&score(
            &serde_json::from_str(&source)?,
            &serde_json::from_str(&cfg)?
        )?)?
    );
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;
    fn config() -> Value {
        serde_json::from_str(DEFAULT).unwrap()
    }
    fn sample() -> Value {
        let mut events = vec![];
        let mut hypotheses = vec![];
        for (code, event, versions) in [
            ("PSY-02", "humiliation_directe", vec![2, 4]),
            ("PRO-08", "accord_apres_malentendu", vec![5]),
        ] {
            let rule = format!("RULE-{}-0{}", &code[..3], &code[4..]);
            for &v in &versions {
                events.push(json!({"version":v,"conversation":"c","horodatage":if v<=3 {10}else{86500},
                "localisateur":format!("lines:{v}-{v}"),"revue":"retenir","observation":{"type":event,"citation":"extrait synthétique"},"règle_candidate":rule}));
            }
            hypotheses
                .push(json!({"catégorie_candidate":code,"règle":rule,"versions_sources":versions}));
        }
        let messages:Vec<_>=(1..=6).map(|v|json!({"version":v,"conversation":"c","horodatage":if v<=3{10}else{86500},"parent_version":v-1})).collect();
        json!({"référentiel":"1.0.0","messages_examinés":6,"messages_sources":messages,"non_évalués":[],"événements":events,"hypothèses_conditionnelles":hypotheses})
    }
    #[test]
    fn calendar_bins_and_absent_outcome() {
        assert_eq!(calendar_month(-1), "1969-12");
        assert_eq!(calendar_month(0), "1970-01");
        assert_eq!(calendar_month(11016), "2000-02");
        let mut input = sample();
        input["messages_sources"][4]["parent_version"] = Value::Null;
        let result = score(&input, &config()).unwrap();
        assert_eq!(result["mois_UTC"]["1970-01"]["messages_examinés"], 6);
        assert!(result["familles"]["PSY-02"]["dimensions"]["N"].is_null());
        assert!(result["familles"]["PSY-02"]["valeur"].is_null());
    }
    #[test]
    fn known_dimensions_and_indices() {
        let r = score(&sample(), &config()).unwrap();
        assert_eq!(r["indicateurs"]["ITC"]["valeur"], 33.33);
        assert_eq!(r["indicateurs"]["IQRE"]["valeur"], 33.33);
        assert_eq!(r["familles"]["PSY-02"]["valeur"], 48.75);
        assert_eq!(r["familles"]["PSY-02"]["dimensions"]["N"], 0.);
        assert_eq!(
            r["familles"]["PSY-02"]["versions_issues_explicites"],
            json!([5])
        );
        assert_eq!(r["jours_UTC_depuis_1970"]["0"]["messages_examinés"], 3);
        assert_eq!(r["familles"].as_object().unwrap().len(), 18);
        assert_eq!(r["indicateurs"].as_object().unwrap().len(), 8);
    }
    #[test]
    fn sensitivity_and_weight_validation() {
        let mut cfg = config();
        cfg["poids"] = json!({"F":100,"G":0,"D":0,"E":0,"N":0});
        assert_eq!(
            score(&sample(), &cfg).unwrap()["familles"]["PSY-02"]["valeur"],
            33.33
        );
        cfg["poids"]["F"] = json!(95);
        assert!(score(&sample(), &cfg).is_err());
    }
    #[test]
    fn missing_dates_and_legacy_results() {
        let mut input = sample();
        input.as_object_mut().unwrap().remove("messages_sources");
        let result = score(&input, &config()).unwrap();
        assert!(result["familles"]["PSY-02"]["valeur"].is_null());
        assert_eq!(result["messages_sans_jour_observable"], 6);
        assert_eq!(result["indicateurs"]["ITC"]["valeur"], 33.33);
    }
    #[test]
    fn low_support_and_coverage() {
        let mut input = sample();
        let cfg = config();
        let initial = score(&input, &cfg).unwrap();
        assert!(initial["indicateurs"]["ICR"]["valeur"].is_null());
        input["non_évalués"] = json!([{"version":10}]);
        let result = score(&input, &cfg).unwrap();
        assert_eq!(result["couverture"]["omis"], 1);
    }
    #[test]
    fn refused_proof_and_bad_denominator() {
        let mut input = sample();
        input["événements"][0]["revue"] = json!("incertain");
        assert!(score(&input, &config()).is_err());
        let mut input = sample();
        input["messages_examinés"] = json!(7);
        assert!(score(&input, &config()).is_err());
    }
    #[test]
    fn order_independence() {
        let mut input = sample();
        let original = score(&input, &config()).unwrap();
        for field in [
            "événements",
            "messages_sources",
            "hypothèses_conditionnelles",
        ] {
            input[field].as_array_mut().unwrap().reverse();
        }
        assert_eq!(original, score(&input, &config()).unwrap());
    }
    #[test]
    fn scale_by_message_volume() {
        let mut input = sample();
        for i in 7..=12 {
            input["messages_sources"]
                .as_array_mut()
                .unwrap()
                .push(json!({"version":i,"conversation":"c","horodatage":86500}));
        }
        input["messages_examinés"] = json!(12);
        assert_eq!(
            score(&input, &config()).unwrap()["indicateurs"]["ITC"]["valeur"],
            16.67
        );
    }
}
