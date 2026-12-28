"""Guard the scope of the summary and review instructions, not prose quality."""
import unittest
from pathlib import Path


RUNTIME = Path(__file__).resolve().parents[1] / "plugins/prompt-maker-3-5/runtime"


def contents(filename):
    return (RUNTIME / filename).read_text(encoding="utf-8")


class SummaryReviewTests(unittest.TestCase):
    def test_select_argument_only_in_summary_contract(self):
        text = contents("04_MODULES_AND_PRODUCTS_v3_5.yaml")
        summary = text.split("\n    document_summary:\n", 1)[1].split("\n  patch_protocol:", 1)[0]
        self.assertIn("preserve_source_claim_boundaries_and_qualifications", summary)
        self.assertIn("distinguish_summary_from_institutional_implication", summary)
        self.assertIn("compression_removes_background_and_repetition_before_evidence", summary)
        question = "Before drafting an analytical summary"
        self.assertEqual(text.count(question), 1)
        self.assertIn(question, summary)
        self.assertIn("which link in its explanation", summary)
        self.assertIn("Check your selection against the source.", summary)
        self.assertNotIn("compare the finished text with the source’s conclusion", text)

    def test_measure_and_analysis_comparison_share_a_condition(self):
        text = contents("07_QA_RENDER_v3_5.yaml")
        review = text.split("\n  editorial_acceptance:\n", 1)[1]
        recipient, other = review.split("\n    protected_meaning:", 1)
        start = "When a measure of success is requested or proposed"
        self.assertEqual(text.count(start), 1)
        check = " ".join(recipient.split(start, 1)[1].split())
        for phrase in ("intended result gets worse", "miss a real improvement",
                       "narrow the claim or choose a measure",
                       "When reviewing such a measure in a document based on an analysis",
                       "compare the finished text with that analysis",
                       "Keep any qualification whose omission would change",
                       "when to act, or what the evidence supports"):
            self.assertIn(phrase, check)
        self.assertNotIn("When working from an analysis, compare", text)
        self.assertIn("Challenge unexplained omissions and lost qualifications", other)
        self.assertIn("avoid adding advice to a facts-only brief", recipient)
        self.assertIn("Withhold acceptance if that depends on private notes", recipient)
