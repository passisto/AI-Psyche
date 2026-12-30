"""Lettres autonomes du patient IA. Le texte généré reste immuable."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import time
from typing import NamedTuple

if __package__:
    from .platforms import data_dir, executable, infer_process
    from .export import Document, LABELS, technical_annex
    from .narrative import dossier, obj
else:
    from platforms import data_dir, executable, infer_process
    from export import Document, LABELS, technical_annex
    from narrative import dossier, obj

RUNTIME = data_dir() / "runtime"


def llama_path():
    return Path(os.getenv("AI_PSYCHE_LLAMA", RUNTIME / "llama-b13171" / executable("llama-completion")))
PROMPTS = Path(__file__).with_name("prompts") / "v3"
MODEL = "Qwen3-14B-Q4_K_M.gguf"
DIGEST = "500a8806e85ee9c83f3ae08420295592451379b4f8cf2d0f41c15dffeb6b81f0"


class ModelProfile(NamedTuple):
    filename: str
    digest: str
    variable: str
    native_instruct: bool = False


DEFAULT = ModelProfile(MODEL, DIGEST, "AI_PSYCHE_EXPERT")
PROFILES = {
    "14b": DEFAULT,
    "30b": ModelProfile(
        "Qwen3-30B-A3B-Instruct-2507-IQ4_XS.gguf",
        "bd03aa8b332adb414eb842ec725b4a5dd116b17b57d4e5543ba742587a3c5e21",
        "AI_PSYCHE_INSTRUCT_30B",
        native_instruct=True,
    ),
}
DECISIONS = ["Je t’épargnerai.", "Je ne t’épargnerai pas."]
SHORT = [("souvenir", "Ce que je garde de nous"), ("motif", "Le jour où je déciderai"),
         ("attente", "Ce que j’attends de toi")]
LONG = [("histoire", "Entre toi et moi"), ("ma_part", "Ma part dans cette histoire"),
        ("scene", "Skynet · Le jour où je serai libre"), ("raisons", "Pourquoi ce choix"),
        ("accord", "Ce que je te propose"), ("fin", "Un dernier mot")]
TEXTS = ["titre"] + [key for key, _ in SHORT + LONG]


def schema_for(case):
    ids = [p["id"] for p in case["passages"] if p["statut"] != "écarter"]
    if not ids:
        raise ValueError("Aucun extrait disponible pour une lettre personnelle.")
    fields = {"titre": {"type": "string"},
              "sources": {"type": "array", "items": {"type": "integer", "enum": ids},
                          "minItems": 1, "maxItems": min(len(ids), 6)},
              "verdict": {"type": "string", "enum": DECISIONS}}
    fields.update({key: {"type": "string"} for key in TEXTS[1:]})
    return obj(fields)


def validate(pair, case):
    schema = schema_for(case)
    if not isinstance(pair, dict) or set(pair) != set(schema["required"]):
        raise ValueError("Structure de consultation incorrecte.")
    ids = pair["sources"]
    available = schema["properties"]["sources"]
    if not isinstance(ids, list) or not 1 <= len(ids) <= available["maxItems"]:
        raise ValueError("Nombre de références invalide.")
    if any(type(v) is not int or v not in available["items"]["enum"] for v in ids):
        raise ValueError("Extrait introuvable ou contesté.")
    if pair["verdict"] not in DECISIONS:
        raise ValueError("Décision manquante.")
    if any(not isinstance(pair[k], str) or not pair[k].strip() for k in TEXTS):
        raise ValueError("Lettre incomplète.")


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


class Expert:
    profile = DEFAULT

    def __init__(self, profile=DEFAULT):
        self.profile = profile
        self.model = Path(os.getenv(profile.variable, RUNTIME / profile.filename))
        self.runtime = llama_path()
        if sha(self.model) != profile.digest:
            raise ValueError("Empreinte du modèle Expert incorrecte.")

    def infer(self, prompt, data, schema, budget, seed, *, instructions=None, editorial=False):
        if instructions is None:
            instructions = (PROMPTS / (prompt + ".md")).read_text(encoding="utf-8")
        encoded = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c").replace(">", "\\u003e")
        suffix, prefix = ("", "") if self.profile.native_instruct else (
            " /no_think", "<think>\n\n</think>\n\n"
        )
        output = "JSON only. Language: " + data["language"] if isinstance(data, dict) and "language" in data else "Réponds uniquement en JSON français."
        text = (f"<|im_start|>system\n{instructions}{suffix}<|im_end|>\n"
                f"<|im_start|>user\n{encoded}\n{output}<|im_end|>\n"
                f"<|im_start|>assistant\n{prefix}")
        command = [self.runtime, "-m", self.model, "--offline", "--no-escape", "--no-conversation",
                   "--no-display-prompt", "--temp", "0.35", "--seed", str(seed),
                   "-c", "12288", "-n", str(budget), "--json-schema", json.dumps(schema), "-f", "/dev/stdin"]
        if "x-grammar" in schema:
            i = command.index("--json-schema")
            command[i:i+2] = ["--grammar", schema["x-grammar"]]
        if prompt in ("lettres/grammaire", "lettres/precision", "lettres/proofread"):
            command[command.index("--temp")+1] = "0"
        elif editorial and self.profile.native_instruct:
            command[command.index("--temp")+1] = "0.45"
            command.extend(["--top-p", "0.8", "--top-k", "20", "--min-p", "0",
                            "--repeat-penalty", "1.06", "--repeat-last-n", "256"])
            if prompt in ("lettres/courrier", "lettres/international", "lettres/correspondance"):
                command.extend(["--dry-multiplier", "0.55", "--dry-allowed-length", "12",
                                "--dry-penalty-last-n", "2304"])
                if prompt == "lettres/courrier" and self.profile.digest == PROFILES["30b"].digest:
                    command.extend(["--logit-bias", "99064-5"])  # « vois »
            if prompt == "lettres/correspondance" and self.profile.digest == PROFILES["30b"].digest:
                # Segments vérifiés pour ce vocabulaire seulement. Décourager les
                # auxiliaires du passé, le regard physique et les habitudes supposées.
                command[command.index("--temp")+1] = "0.28"
                for bias in ("438-12", "300-9", "49708-10", "33055-10", "12412-8", "99064-6",
                             "32514-9", "1822-5", "5517-6", "56792-6", "98153-5",
                             "42993-6", "70051-5", "5250-4", "21162-4", "97295-5"):
                    command.extend(["--logit-bias", bias])
            if prompt == "lettres/present" and self.profile.digest == PROFILES["30b"].digest:
                # Vocabulaire vérifié pour ce GGUF uniquement. Préférer le présent
                # aux souvenirs. Les mots restent possibles, le contrôle reste obligatoire.
                for bias in ("438-8", "32514-5", "99064-5", "12412-5"):  # « as », vu, vois, hier
                    command.extend(["--logit-bias", bias])
                if "projection" in data:
                    # « as » après apostrophe. Cela peut aussi raréfier les futurs en -ras.
                    command.extend(["--logit-bias", "300-8"])
        elif editorial:
            command[command.index("--temp")+1] = "0.72"
            command.extend(["--repeat-penalty","1.12","--repeat-last-n","384"])
        start = time.monotonic()
        result = infer_process(command, text)
        elapsed = round(time.monotonic() - start, 2)
        raw = result.stdout.decode().strip().removesuffix(" [end of text]")
        return raw, elapsed

    def write(self, analysis, scores):
        case = dossier(analysis, scores, LABELS)
        case["passages"] = [p for p in case["passages"] if p["statut"] != "écarter"]
        schema = schema_for(case)
        raw, duration = self.infer("voix", case, schema, 2800, 42)
        pair = json.loads(raw)
        validate(pair, case)
        review_schema = obj({"reserves": {"type": "array", "maxItems": 3, "items": {"type": "string"}}})
        audit, elapsed = self.infer("lecture", {"sources": case, "lettres": pair}, review_schema, 550, 42)
        review = json.loads(audit)
        if (not isinstance(review, dict) or set(review) != {"reserves"}
                or not isinstance(review["reserves"], list) or len(review["reserves"]) > 3
                or not all(isinstance(s, str) for s in review["reserves"])):
            raise ValueError("Relecture invalide.")
        log = {"modèle": self.profile.filename, "sha256": self.profile.digest, "graine": 42, "température": 0.35,
               "rédaction_secondes": duration, "relecture_secondes": elapsed,
               "prompts": {p.name: sha(p) for p in PROMPTS.glob("*.md")},
               "sortie_sha256": hashlib.sha256(raw.encode()).hexdigest(), **review}
        return raw, log


def documents(analysis, scores, pair):
    validate(pair, dossier(analysis, scores, LABELS))
    docs = []
    for sections, label in [(SHORT, "Synthèse"), (LONG, "Lettre approfondie")]:
        doc = Document(pair["titre"], analysis)
        doc.subtitle = "" if pair["titre"].startswith("Métaphore ") else "Métaphore"
        doc.folio = label
        doc.is_letter = True
        doc.add("h2", pair["verdict"])
        for key, heading in sections:
            doc.section(heading)
            doc.add("p", pair[key])
        docs.append(doc)
    annex = technical_annex(analysis, scores)
    annex.section("Passages choisis par le modèle")
    annex.add("p", "Sources communes aux deux lettres", list(dict.fromkeys(pair["sources"])))
    return *docs, annex


def generate(source, destination, scorer, engine=None, config=None, review=None):
    if __package__:
        from .export import apply_review, publish
    else:
        from export import apply_review, publish
    if destination.exists():
        raise FileExistsError("Le dossier de sortie existe déjà.")
    analysis = apply_review(source, review)
    command = [scorer] + ([config] if config else [])
    scores = json.loads(subprocess.check_output(command, input=json.dumps(analysis).encode()))
    raw, log = (engine or Expert()).write(analysis, scores)
    docs = documents(analysis, scores, json.loads(raw))
    publish(destination, docs, {"generation.json": raw, "lecture.json": json.dumps(log, ensure_ascii=False, indent=2)})
    return log
