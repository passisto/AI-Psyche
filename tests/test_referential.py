"""Interpréteur de recette pour annotations synthétiques déjà contextualisées."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load(path):
    return json.loads((ROOT / path).read_text())


CATALOG = load("psychology/referential.json")
RULES = CATALOG["rules"]
CHECKS = set(CATALOG["checks"])
EXAMPLES = load("tests/fixtures/annotations.json")


def validate(test, value, schema):
    """Sous-ensemble du JSON Schema employé par le référentiel."""
    if "const" in schema:
        test.assertIs(type(value), type(schema["const"]))
        test.assertEqual(value, schema["const"])
    if "enum" in schema:
        test.assertIn(value, schema["enum"])
    kind = schema.get("type")
    if kind:
        types = {"object": dict, "array": list, "string": str,
                 "integer": int, "boolean": bool}
        test.assertIs(type(value), types[kind])
    if kind == "object":
        test.assertTrue(set(schema["required"]) <= value.keys())
        if not schema["additionalProperties"]:
            test.assertTrue(value.keys() <= schema["properties"].keys())
        for key, child in value.items():
            validate(test, child, schema["properties"][key])
    elif kind == "array":
        test.assertGreaterEqual(len(value), schema.get("minItems", 0))
        if schema.get("uniqueItems"):
            test.assertEqual(len(value), len({json.dumps(x, sort_keys=True) for x in value}))
        for child in value:
            validate(test, child, schema["items"])
    elif kind == "string":
        test.assertGreaterEqual(len(value.strip()), schema.get("minLength", 0))
    elif kind == "integer":
        test.assertGreaterEqual(value, schema["minimum"])


def candidates(messages, events):
    findings = {}
    for rule in sorted(RULES, key=lambda r: (-r["priority"], r["rule_id"])):
        if not rule["enabled"]:
            continue
        condition = rule["conditions"]
        evidence = set()
        for event in events:
            key = event["source"]
            if (event["type"] != condition["event_type"] or key not in messages
                    or not event["quote"] or event["quote"] not in messages[key]
                    or set(rule["exceptions"]).intersection(event["contexts"])
                    or not set(rule["required_checks"]) <= event["checks"]):
                continue
            if any(key in findings.get(other, ()) for other in rule["conflicts_with"]):
                continue
            evidence.add(key)
        if (len(evidence) >= condition["minimum_occurrences"]
                and len({conv for conv, msg in evidence}) >= condition["minimum_distinct_conversations"]):
            findings[rule["rule_id"]] = evidence
    return findings


def scenario(example, count):
    messages, events = {}, []
    for i in range(count):
        source = (f"conversation-{i}", "message-1")
        messages[source] = example["text"]
        events.append({"source": source, "quote": example["text"], "type": example["event_type"],
                       "contexts": set(), "checks": CHECKS.copy()})
    return messages, events


class ReferentialTests(unittest.TestCase):
    def test_schema_and_references(self):
        validate(self, CATALOG, load("psychology/schemas/referential.schema.json"))
        expected = {f"PSY-{i:02}" for i in range(1, 19)} | {f"PRO-{i:02}" for i in range(1, 11)}
        for records, key in [(CATALOG["categories"], "id"), (RULES, "category"),
                             (EXAMPLES, "category")]:
            self.assertCountEqual([row[key] for row in records], expected)
        by_id = {r["rule_id"]: r for r in RULES}
        self.assertEqual(len(by_id), len(RULES))
        self.assertEqual(len({p["id"] for p in CATALOG["protocols"]}), 10)
        for rule in RULES:
            self.assertEqual(set(rule["required_checks"]), CHECKS)
            self.assertTrue(set(rule["exceptions"]) <= CATALOG["exceptions"].keys())
            for winner in rule["conflicts_with"]:
                self.assertGreater(by_id[winner]["priority"], rule["priority"])

    def test_all_rules_and_limits(self):
        examples = {x["category"]: x for x in EXAMPLES}
        for rule in RULES:
            with self.subTest(rule=rule["rule_id"]):
                count = rule["conditions"]["minimum_occurrences"]
                messages, events = scenario(examples[rule["category"]], count)
                self.assertEqual(candidates(messages, events), {rule["rule_id"]: set(messages)})
                self.assertFalse(candidates(messages, events[:-1] * 2))
                for exception in rule["exceptions"]:
                    self.assertFalse(candidates(messages, [dict(e, contexts={exception}) for e in events]))
                for check in rule["required_checks"]:
                    self.assertFalse(candidates(messages, [dict(e, checks=CHECKS-{check}) for e in events]))

    def test_unknown_or_fabricated_evidence(self):
        messages, events = scenario(EXAMPLES[1], 1)
        self.assertFalse(candidates({}, events))
        self.assertFalse(candidates(messages, [dict(events[0], quote="Texte inventé")]))

    def test_chronic_requires_separate_conversations(self):
        messages, events = scenario(EXAMPLES[5], 3)
        single = {}
        for i, event in enumerate(events):
            event["source"] = ("même conversation", str(i))
            single[event["source"]] = event["quote"]
        self.assertFalse(candidates(single, events))

    def test_conflict_only_suppresses_shared_evidence(self):
        messages, events = scenario(EXAMPLES[8], 1)
        general = dict(events[0], type=EXAMPLES[3]["event_type"])
        self.assertEqual(set(candidates(messages, [general, *events])), {"RULE-PSY-009"})
        independent = dict(general, source=("autre", "1"), quote=EXAMPLES[3]["text"])
        messages[independent["source"]] = independent["quote"]
        self.assertEqual(candidates(messages, [general, independent, *events])["RULE-PSY-004"],
                         {independent["source"]})

    def test_contextual_dialogues(self):
        for case in load("tests/fixtures/dialogues.json"):
            with self.subTest(case=case["name"]):
                messages = {(case["name"], str(i)): m["text"] for i, m in enumerate(case["messages"])}
                events = [dict(e, source=(case["name"], str(e["index"])), checks=CHECKS)
                          for e in case["annotations"]]
                self.assertEqual(sorted(candidates(messages, events)), case["expected"])
