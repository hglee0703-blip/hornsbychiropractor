"""Exercise article drafting, checks and revisions with canned model replies, without API calls."""

import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import generate_blog as blog

LINKS = {"/services/", "/about/"}
SLUG_PROBLEM = "primary keyword words are missing from the slug"
META_PROBLEM = "primary keyword is missing from the meta description"
META = (
    "Leg heaviness while walking can have several causes. Learn what a clinician may check, "
    "which signs need prompt care and how to prepare for a visit."
)
META_WITHOUT_KEYWORD = META.replace("Leg heaviness while walking", "Heavy legs on a longer walk")


def draft(**changes):
    """A complete model reply that passes every check until a field is changed."""
    filler = "Note how far you can go before you need a rest and what eases the feeling. " * 15
    return {
        "primary_keyword": "leg heaviness while walking",
        "slug": "leg-heaviness-while-walking",
        "title": "Leg Heaviness While Walking: When to Get Assessed",
        "meta_description": META,
        "category": "Spinal stenosis",
        "intro_summary": "What to note about heavy legs and when to have them checked.",
        "html_body": (
            "<p>You notice leg heaviness while walking home from the shops and have to stop.</p>"
            f"<h2>What leg heaviness while walking can mean</h2><p>{filler}</p>"
            f'<h2>What to write down</h2><p>{filler}<a href="/services/">Clinic services</a></p>'
            f'<h2>How it may be assessed</h2><p>{filler}<a href="/about/">About Andy Lee</a></p>'
            f"<h2>When to seek prompt care</h2><p>{filler}"
            '<a href="https://www.healthdirect.gov.au/spinal-stenosis">healthdirect</a></p>'
            "<h2>Frequently asked questions</h2><h3>Is it always stenosis?</h3><p>No.</p>"
            "<h3>Should I stop walking?</h3><p>Ask your clinician.</p>"
            "<h3>Do I need a scan?</h3><p>Not always.</p>"
        ),
        "faq": [
            {"question": "Is it always stenosis?", "answer": "No."},
            {"question": "Should I stop walking?", "answer": "Ask your clinician."},
            {"question": "Do I need a scan?", "answer": "Not always."},
        ],
        "image_prompts": [
            {"scene": "A person resting on a park bench", "alt": "Person on a park bench"},
            {"scene": "A person walking with a friend", "alt": "Two people walking"},
        ],
    } | changes


class ArticleRevisionTests(unittest.TestCase):
    def generate(self, *replies):
        """Return the accepted article and the prompt sent for each reply that was used."""
        replies = [json.dumps(reply) if isinstance(reply, dict) else reply for reply in replies]
        with (
            patch.object(blog, "build_internal_link_hints", return_value=("Use these links.", LINKS)),
            patch.object(blog, "openai_generate", side_effect=replies) as model,
            patch.object(blog, "log"),
        ):
            try:
                article = blog.generate_article("Could leg heaviness when walking be spinal stenosis?")
            finally:
                self.prompts = [call.args[0] for call in model.call_args_list]
        return article

    def test_december_failure_sequence_is_published(self):
        # Runs 51292363674 and 51552550895: each rewrite fixed one problem and brought back the other.
        replies = [
            draft(slug="leg-heaviness-walking"),
            draft(meta_description=META_WITHOUT_KEYWORD),
            draft(slug="leg-heaviness-walking"),
        ]
        self.assertEqual(
            [blog.article_seo_issues(reply, LINKS) for reply in replies],
            [[SLUG_PROBLEM], [META_PROBLEM], [SLUG_PROBLEM]],
        )
        self.assertEqual(self.generate(*replies), draft())
        self.assertEqual(len(self.prompts), 1)  # The slug alone no longer costs an attempt.
        # The same rewrites also settle when the meta description is the first thing to fail.
        self.assertEqual(self.generate(*replies[1:]), draft())
        self.assertEqual(len(self.prompts), 2)

    def test_slug_is_built_from_the_primary_keyword(self):
        for keyword, slug in {
            "Neck pain with arm tingling": "neck-pain-with-arm-tingling",
            "mid-back and rib pain": "mid-back-and-rib-pain",
            "neck/shoulder pain at work": "neck-shoulder-pain-at-work",
            "golfer's elbow from gardening": "golfers-elbow-from-gardening",
            "De Quervain’s thumb pain": "de-quervains-thumb-pain",
        }.items():
            for suggested in ("something-shorter", ""):
                with self.subTest(keyword=keyword, suggested=suggested):
                    reply = draft(primary_keyword=keyword, slug=suggested)
                    article = blog.parse_article_json(json.dumps(reply))
                    self.assertEqual(article["slug"], slug)
                    self.assertNotIn(SLUG_PROBLEM, blog.article_seo_issues(article, LINKS))

    def test_revision_changes_only_the_failing_field_and_remembers_every_problem(self):
        long_title = "Leg Heaviness While Walking: When You Should Arrange an Assessment"
        article = self.generate(
            draft(meta_description=META_WITHOUT_KEYWORD),
            # A full rewrite that fixes the meta description but breaks the title.
            draft(title=long_title),
            {"title": draft()["title"], "meta_description": None, "html_body": ""},
        )
        self.assertEqual(article, draft())
        first, second, third = self.prompts
        self.assertNotIn(META_PROBLEM, first)
        self.assertIn(META_PROBLEM, second)
        self.assertIn(META_WITHOUT_KEYWORD, second)
        self.assertIn("walking home from the shops", second)
        self.assertIn(f"title is {len(long_title)} characters; maximum is 60", third)
        self.assertIn(META_PROBLEM, third)
        self.assertIn(long_title, third)
        for prompt in self.prompts:  # The medical and source rules apply to revisions too.
            self.assertIn("Every medical fact, statistic, study finding", prompt)
            self.assertIn("NEVER invent numbers", prompt)

    def test_correcting_only_the_keyword_also_updates_the_slug(self):
        # Run 40173947453: the reported keyword did not match the phrase used in the article.
        article = self.generate(
            draft(primary_keyword="leg heaviness when walking"),
            {"primary_keyword": "leg heaviness while walking"},
        )
        self.assertEqual(article, draft())
        for place in ("the title", "the meta description", "the first paragraph", "an H2"):
            self.assertIn(f"primary keyword is missing from {place}", self.prompts[1])

    def test_worse_revision_never_replaces_the_better_draft(self):
        article = self.generate(
            draft(meta_description=META_WITHOUT_KEYWORD),
            {"html_body": "<p>Only the paragraph that changed.</p>"},
            {"meta_description": META},
        )
        self.assertEqual(article, draft())
        self.assertIn("walking home from the shops", self.prompts[2])
        self.assertNotIn("Only the paragraph that changed.", self.prompts[2])

    def test_partial_faq_in_a_revision_is_caught(self):
        body = draft()["html_body"]
        article = self.generate(
            draft(html_body=body.replace("Not always.", "Moreover, not always.")),
            {"html_body": body, "faq": draft()["faq"][2:]},
            {"faq": draft()["faq"]},
        )
        self.assertEqual(article, draft())
        self.assertIn("faq questions do not match the H3 headings", self.prompts[2])

    def test_faq_data_follows_an_edited_answer(self):
        body = draft()["html_body"]
        article = self.generate(
            draft(html_body=body.replace("Not always.", "No — not always.")),
            {"html_body": body.replace("Not always.", "Often not.")},
        )
        self.assertEqual(article["faq"][2], {"question": "Do I need a scan?", "answer": "Often not."})
        self.assertEqual(article["faq"][:2], draft()["faq"][:2])

    def test_automatic_posts_are_told_which_urls_are_taken(self):
        with patch.object(blog, "extract_existing_topics", return_value=["knee-pain-when-kneeling"]):
            for topic_input, listed in (("", True), ("A topic chosen by the owner", False)):
                with self.subTest(topic_input=topic_input), patch.object(blog, "TOPIC_INPUT", topic_input):
                    self.generate(draft())
                    self.assertEqual("- knee-pain-when-kneeling" in self.prompts[0], listed)

    def test_unusable_first_reply_is_replaced_by_a_complete_article(self):
        for reply, problem in (
            ("Sorry, no JSON here.", "No JSON object found"),
            (draft(title=None), "missing keys: ['title']"),
        ):
            with self.subTest(problem=problem):
                self.assertEqual(self.generate(reply, draft()), draft())
                self.assertIn(problem, self.prompts[1])
                self.assertIn("Return the complete, valid JSON object", self.prompts[1])

    def test_unusable_reply_or_api_error_keeps_the_draft(self):
        for interruption in ("Sorry, no JSON here.", blog.OpenAIError("OpenAI HTTP 503: busy")):
            with self.subTest(interruption=interruption):
                article = self.generate(
                    draft(meta_description=META_WITHOUT_KEYWORD), interruption, {"meta_description": META},
                )
                self.assertEqual(article, draft())
                self.assertIn(META_WITHOUT_KEYWORD, self.prompts[2])
                self.assertNotIn("HTTP 503", self.prompts[2])

    def test_unfixed_problems_still_stop_publication(self):
        body = draft()["html_body"]
        for problem, changes in {
            "banned phrase: you are not alone": {"html_body": body + "<p>You are not alone.</p>"},
            "contains em dash": {"html_body": body + "<p>Rest — then walk.</p>"},
            "duplicate disclaimer": {"html_body": body + "<p>General information only.</p>"},
            "is outside 850-1500": {"html_body": body.replace("Note how far you can go", "")},
            "unverified internal URL": {"html_body": body.replace("/about/", "/blog/not-a-real-post/")},
            "contextual site links; expected 2-4": {"html_body": body.replace("/about/", "https://example.com/")},
            "missing from the title": {"title": "Heavy Legs: When to Get Assessed"},
            "missing from the first paragraph": {"html_body": body.replace("leg heaviness", "heavy legs", 1)},
            "missing from an H2": {"html_body": body.replace("What leg heaviness while walking", "What this")},
            "meta description is 120 characters": {"meta_description": META[:120]},
            "faq questions do not match": {"faq": draft()["faq"][:2]},
            META_PROBLEM: {"meta_description": META_WITHOUT_KEYWORD},
            "primary_keyword must contain 3-7 words": {"primary_keyword": "leg heaviness"},
        }.items():
            with self.subTest(problem=problem):
                with self.assertRaisesRegex(blog.OpenAIError, f"after 3 attempts: .*{problem}"):
                    self.generate(*[draft(**changes)] * 3)
                self.assertEqual(len(self.prompts), 3)


if __name__ == "__main__":
    unittest.main()
