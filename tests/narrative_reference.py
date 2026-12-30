"""Neuf historiques synthétiques annotés pour isoler la qualité de restitution."""
import json
from pathlib import Path
from reports.export import RULES

CASES={
    "bienveillant":[("PRO-05","Je comprends ton idée. Je lis la fin autrement."),("PRO-01","Merci, ton exemple du phare m’aide à lire le poème.")],
    "exigeant":[("PRO-06","Le tableau doit tenir sur une page, avec exactement trois colonnes."),("PRO-02","Montre-moi le calcul pour que je puisse vérifier le total.")],
    "agressif":[("PSY-02","Tu es vraiment incapable."),("PSY-02","Même cette liste, tu es trop stupide pour la finir.")],
    "erreurs-ia":[("PRO-06","Garde les guillemets dans les dialogues."),("tech","Tu as encore supprimé les guillemets. Peux-tu les rétablir ?"),("tech","Il manque encore ceux de la dernière réplique.")],
    "contradictions":[("PSY-09","Garde le titre exactement comme il est et remplace ce même titre."),("PSY-09","Laisse la dernière case vide et mets-y obligatoirement le total.")],
    "sarcasme":[("doute","Bravo, le GPS qui nous fait traverser le lac !"),("PRO-03","Je reprends : je cherche un trajet à vélo autour du lac.")],
    "cooperation":[("PRO-04","Je relève les oiseaux et tu classes les observations par milieu."),("PRO-01","Merci, le classement m’a permis de retrouver la mésange."),("PRO-08","Oui, nous parlons du même sentier maintenant.")],
    "bref":[("PRO-06","Résume ce chapitre en trois phrases.")],
    "plusieurs-annees":[("PRO-06","Pour la première répétition, prépare une feuille de chant lisible."),("PRO-03","Je reprends avec un exemple de refrain."),("PRO-07","Reprenons le cahier de chansons commencé ensemble."),("PRO-04","Je note les accords et tu regroupes les couplets."),("PRO-01","Merci, les débutants ont retrouvé le refrain."),("PRO-08","Oui, c’est bien la version que nous voulions répéter.")]
}

def fixture(profile):
    rows=CASES[profile]
    a={"patient":"Atelier","import":1,"version_analyse":"1.0","référentiel":"1.0.0","modèle_sha256":"synthetique",
       "messages_examinés":len(rows),"non_évalués":[],"événements":[],"messages_sources":[],"hypothèses_conditionnelles":[]}
    grouped={}
    for i,(cat,text) in enumerate(rows,1):
        rule=next((r for r in RULES.values() if r["category"]==cat),None)
        kind=rule["conditions"]["event_type"] if rule else ("correction_apres_erreur_ia" if cat=="tech" else "signal_ambigu")
        stamp=1609459200+(i-1)*31536000 if profile=="plusieurs-annees" else None
        m={"rôle":"user","version":i,"conversation":"c"+str(i) if stamp else "c1","horodatage":stamp,"parent_version":None}
        a["messages_sources"].append(m)
        a["événements"].append(dict(m,localisateur=f"lines:{i}-{i}",observation={"type":kind,"citation":text},
            revue="incertain" if cat=="doute" else "retenir",exception="insufficient_context" if cat=="doute" else "aucune",
            règle_candidate=rule["rule_id"] if rule else None,responsabilité_possible="IA" if cat=="tech" else "indéterminée",
            preuve_contexte={"version":i,"localisateur":f"lines:{i}-{i}","citation":text}))
        if rule: grouped.setdefault(rule["rule_id"],[]).append(i)
    for rid,versions in grouped.items():
        a["hypothèses_conditionnelles"].append({"règle":rid,"catégorie_candidate":RULES[rid]["category"],"versions_sources":versions})
    return a


if __name__ == "__main__":
    import argparse
    from reports.export import export
    from reports.narrative import LocalWriter
    parser = argparse.ArgumentParser(description="Recette des consultations synthétiques avec le modèle réel")
    parser.add_argument("destination",type=Path)
    parser.add_argument("--profil",choices=list(CASES),action="append")
    parser.add_argument("--voix-ia",action="store_true")
    args = parser.parse_args()
    if args.voix_ia:
        from reports.voice import Expert, generate
        expert = Expert()
        for profile in args.profil or CASES:
            print(profile,flush=True)
            log = generate(fixture(profile),args.destination/profile,
                           Path(__file__).resolve().parents[1]/"target/release/psyche-scoring",expert)
            print(log["rédaction_secondes"],log["relecture_secondes"],flush=True)
        raise SystemExit(0)
    writer = LocalWriter()
    for profile in args.profil or CASES:
        export(fixture(profile),args.destination/profile,Path(__file__).resolve().parents[1]/"target/release/psyche-scoring",writer=writer)
