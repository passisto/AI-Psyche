import os
from pathlib import Path
import tempfile
import unittest
from reports.export import Document, apply_review, html_document, export
from reports.narrative import compose, dossier, SUMMARY, register
from narrative_reference import CASES, fixture


def analysis():
    return {"patient":"synthetique","import":1,"modèle_sha256":"test","version_analyse":"1",
            "référentiel":"1.0.0","messages_examinés":1,"non_évalués":[],
            "événements":[{"version":1,"conversation":"c","revue":"retenir",
            "règle_candidate":"RULE-PRO-001","observation":{"type":"retour_constructif","citation":"Merci"},
            "localisateur":"lines:1-1","horodatage":None,"preuve_contexte":None,
            "responsabilité_possible":"indéterminée","exception":"aucune"}],
            "hypothèses_conditionnelles":[{"règle":"RULE-PRO-001","catégorie_candidate":"PRO-01","versions_sources":[1]}]}


def review():
    return dict(patient="synthetique",**{"import":1,"modèle_sha256":"test",
            "version_analyse":"1","contestations":[{"version":1,"citation":"Merci","contexte":"Extrait cité."}]})


class ReportsTests(unittest.TestCase):
    @staticmethod
    def writer(prompt,data,schema,budget):
        if prompt.endswith("review"):
            return {"corrections":[]}
        return {key:"Lecture de la consultation sur ce thème. "+title for key,title in data["rubriques"].items()}

    def test_editorial_correction_before_publication(self):
        def writer(prompt,data,schema,budget):
            if prompt.endswith("review"):
                return {"corrections":[{"numéro":1,"texte":"La demande est précise."}]}
            return {"1":"Non évaluable"}
        result=compose(writer,{"messages_examinés":1,"passages":[]},["Une lecture"],False,False)
        self.assertEqual(result,["La demande est précise."])

    def test_jargon_refused(self):
        def writer(prompt,data,schema,budget):
            return {"corrections":[]} if prompt.endswith("review") else {"1":"Non évaluable"}
        with self.assertRaises(ValueError):
            compose(writer,{"messages_examinés":1,"passages":[]},["Une lecture"],False,False)

    def test_nine_reference_dossiers(self):
        from reports.export import LABELS
        self.assertEqual(len(CASES),9)
        for profile in CASES:
            a=fixture(profile)
            case=dossier(a,{"mois_UTC":{}},LABELS)
            self.assertEqual(case["passages"][0]["passage"],CASES[profile][0][1])
        self.assertEqual(register("Comment va ton IA ?", True),"Comment va votre IA ?")

    def test_external_text_only(self):
        doc = Document("<img>",{"patient":"</p>","import":1})
        doc.add("quote",'<script>alert("test")</script>',[2])
        page = html_document(doc, False)
        self.assertNotIn("<script>", page)
        self.assertIn("&lt;script&gt;",page)
        self.assertIn('href="detail.html#preuve-2"',page)

    def test_contestation_retracts_finding(self):
        src = analysis()
        updated = apply_review(src,review())
        self.assertEqual(updated["hypothèses_conditionnelles"],[])
        self.assertEqual(updated["événements"][0]["revue"],"écarter")
        self.assertEqual(src["événements"][0]["revue"],"retenir")

    def test_wrong_snapshot_refused(self):
        wrong = review()
        wrong["import"] = 4
        with self.assertRaises(ValueError):
            apply_review(analysis(), wrong)

    @unittest.skipUnless(os.environ.get("AI_PSYCHE_PDF_TEST"), "Recette PDF avec le runtime documenté")
    def test_four_exports_and_recalculation(self):
        from pypdf import PdfReader
        root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)/"sortie"
            export(analysis(),out,root/"target/release/psyche-scoring",review=review(),writer=self.writer)
            self.assertEqual({p.name for p in out.iterdir()},
                             {"detail.pdf","detail.html","synthese.html","synthese.pdf","annexe.html","annexe.pdf"})
            detail = (out/"detail.html").read_text()
            self.assertEqual(detail.count("<h2"),12)
            self.assertEqual((out/"synthese.html").read_text().count("<h2"),8)
            self.assertNotIn("SHA-256",detail)
            detail=(out/"annexe.html").read_text()
            self.assertIn("Extrait cité.",detail)
            self.assertNotIn("Aucune attribution documentée",detail)
            pdf = PdfReader(out/"annexe.pdf")
            self.assertIn("Extrait cité.", " ".join(page.extract_text() for page in pdf.pages))
            with self.assertRaises(FileExistsError):
                export(analysis(),out,root/"target/release/psyche-scoring")

class NarrativeGuardTests(unittest.TestCase):
    def test_title_echo_is_rejected(self):
        def writer(prompt, data, schema, budget):
            if prompt.endswith("review"):
                return {"corrections":[]}
            return data["rubriques"]
        with self.assertRaises(ValueError):
            compose(writer, {"messages_examinés":2,"passages":[]}, ["Les moments de notre échange"],False,False)

    def test_formal_headings(self):
        from reports.narrative import DETAIL
        formal = [register(t,True) for t in SUMMARY+DETAIL]
        for heading in formal:
            self.assertNotRegex(heading.lower(),r"\b(ton|toi|tu|te)\b")

    def test_appendix_keeps_scores_and_contested_excerpt(self):
        from reports.export import technical_annex
        a=apply_review(analysis(),review())
        indices={k:{"valeur":None,"versions_sources":[],"confiance":"non évaluable"} for k in
                 ("IQRE","ITC","IPR","IRC","ICC","ICP","ICR","IRR")}
        doc=technical_annex(a,{"mois_UTC":{},"indicateurs":indices,"version_scoring":"1",
                               "empreinte_configuration":"test","familles":{}})
        html=html_document(doc,True)
        self.assertIn('id="preuve-1"',html)
        self.assertIn("Extrait cité.",html)
        self.assertIn("IRC",html)
