"""Lecture sans extraction. Ne jamais associer des tours de branches différentes."""

import hashlib
import json
import re
import zipfile
from collections import Counter
from pathlib import Path

from reports.voice import sha

MEMBER = re.compile(r"(?:.*/)?conversations(?:-\d+)?\.json$")
SIGNALS = {
    "reprise": r"\b(non|recommence|refais|manque|oublié|erreur|encore|corrige|au lieu|pas ça|demandé|trompé)\b",
    "accord": r"\b(merci|parfait|bravo|super|exactement|compris|valide|nickel|ça marche|bien vu)\b",
    "partage": r"\b(ensemble|on peut|je propose|tu proposes|à ton avis|ton avis|tu en penses|à nous|à toi|je garde)\b",
    "précision": r"\b(plutôt|seulement|précise|reformule|exemple|sans|garde|uniquement|contraintes|reprends)\b",
}
PRIVATE = re.compile(
    r"https?://|www\.|@|(?:\d[ .-]?){9}|[A-Za-z0-9_=-]{32}|\b(mot de passe|password|adresse|api.key|clé api|iban|téléphone|salaire|diagnostic|ordonnance)\b|/Users/|<\||\|>|\x00",
    re.I,
)


def segments(path):
    if zipfile.is_zipfile(path):
        with zipfile.ZipFile(path) as archive:
            members = [x for x in archive.infolist() if MEMBER.fullmatch(x.filename)]
            if (
                not members
                or len(members) > 10000
                or len({x.filename for x in members}) != len(members)
            ):
                raise ValueError("Segments manquants ou ambigus.")
            if sum(x.file_size for x in members) > 4 * 1024**3:
                raise ValueError("Archive trop volumineuse.")
            for item in sorted(members, key=lambda x: x.filename):
                yield item.filename, json.loads(archive.read(item))
    else:
        yield path.name, json.loads(path.read_bytes())


def active(conversation):
    nodes = conversation["mapping"]
    key = conversation.get("current_node")
    if not key:
        leaves = set(nodes) - {n.get("parent") for n in nodes.values()}
        if len(leaves) != 1:
            raise ValueError("Branche active indéterminée.")
        key = leaves.pop()
    seen, chain = set(), []
    while key is not None:
        if key in seen or key not in nodes:
            raise ValueError("Chaîne de parents invalide.")
        seen.add(key)
        node = nodes[key]
        chain.append((key, node.get("message")))
        key = node.get("parent")
    return reversed(chain)


def visible(conversation, counts):
    for key, message in active(conversation):
        if not message:
            continue
        role = message["author"]["role"]
        content = message.get("content") or {}
        kind = content.get("content_type")
        if kind in ("thoughts", "reasoning_recap", "user_editable_context") or (
            (message.get("metadata") or {}).get("is_visually_hidden_from_conversation")
            or message.get("channel") in ("analysis", "commentary")
            or message.get("recipient") not in (None, "all")
        ):
            counts["internes"] += 1
            continue
        if role not in ("assistant", "user"):
            continue
        parts = content.get("parts", []) if kind in ("text", "multimodal_text") else []
        # Un extrait doit tenir dans un seul fragment exact de la source.
        text = next((p for p in parts if isinstance(p, str) and p.strip()), "")
        counts[role if text else "sans_texte"] += 1
        yield key, role, text, message.get("create_time")


def excerpt(text, limit):
    t = text.strip()
    if len(t) <= limit:
        return t
    cuts = [m.end() for m in re.finditer(r"[.!?](?=\s)|\n", t[:limit])]
    if cuts and cuts[-1] >= 40:
        return t[: cuts[-1]].rstrip()
    return t[:limit].rsplit(" ", 1)[0].rstrip()


def read(path, *, letters=False, multilingual=True):
    path = Path(path)
    counts, exchanges = Counter(), []
    digest = sha(path)
    for member, conversations in segments(path):
        counts["segments"] += 1
        for position, conv in enumerate(conversations):
            counts["conversations"] += 1
            turns = list(visible(conv, counts))
            for i, (user_id, role, ask, stamp) in enumerate(turns[:-1]):
                reply_id, other, reply, _ = turns[i + 1]
                if (role, other) != ("user", "assistant") or not ask or not reply:
                    continue
                counts["paires"] += 1
                u, a = excerpt(ask, 350), excerpt(reply, 310)
                flags = [name for name, regex in SIGNALS.items() if re.search(regex, ask, re.I)]
                counts.update(flags)
                if (
                    PRIVATE.search(u + a)
                    or len(u) < 4
                    or len(a) < 10
                    or re.search(r"[\x00-\x08\x0b-\x1f]|[^\u0000-\uFFFF]|[\ue000-\uf8ff]", u + a)
                ):
                    continue
                exchanges.append(
                    {
                        "source": [member, position, user_id, reply_id],
                        "date": stamp,
                        "propriétaire": u,
                        "IA": a,
                        "indices": flags,
                        "partiel": [u != ask.strip(), a != reply.strip()],
                    }
                )
    if not exchanges:
        raise ValueError("Aucun dialogue vérifiable à citer.")
    counts["admissibles"] = len(exchanges)

    # Couvrir plusieurs gestes et conversations, sans attribuer d'intention.
    def key(e):
        text = e["propriétaire"] + e["IA"]
        return (
            sum(e["partiel"]),
            bool(re.search(r"[#*|{}]|\[.+?\]", text)),
            abs(len(e["propriétaire"]) - 105) + abs(len(e["IA"]) - 150),
            hashlib.sha256(text.encode()).hexdigest(),
        )

    ranked = sorted(exchanges, key=key)
    extra = {}
    chosen = []
    if letters:
        from psychology.verdict import decide, observe

        observations = observe(exchanges, multilingual=multilingual)
        if multilingual:
            extra["lexique"] = "multi1"
        ruling = decide(observations)
        extra["observations"] = observations
        # Réserver la place des deux preuves avant la présélection littéraire.
        chosen = [e for e in exchanges if e["source"] in ruling["preuves"]]
        if not chosen:
            complete = [e for e in ranked if not any(e["partiel"])]
            chosen = complete[:2]
    used = {tuple(e["source"][:2]) for e in chosen}
    for unique in (True, False):
        for tag in [*SIGNALS, None] * 4:
            if len(chosen) == 16:
                break
            for e in ranked:
                group = tuple(e["source"][:2])
                if unique and group in used or tag and tag not in e["indices"]:
                    continue
                if any(c["propriétaire"] == e["propriétaire"] for c in chosen):
                    continue
                chosen.append(e)
                used.add(group)
                break
    chosen.sort(key=lambda e: (e["date"] is None, e["date"] or 0))
    return {
        **extra,
        "archive": digest,
        "couverture": dict(counts),
        "échanges": {str(i): p for i, p in enumerate(chosen, 1)},
    }


def verify(path, history):
    if read(path, letters="observations" in history, multilingual="lexique" in history) != history:
        raise ValueError("L’historique ou les extraits ont changé.")
