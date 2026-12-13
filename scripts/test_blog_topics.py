"""Exercise topic selection and duplicate checks without API or publishing calls."""

from collections import Counter
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import generate_blog as blog


class BlogTopicTests(unittest.TestCase):
    def test_legacy_titles_match_specific_intent_before_body_part_or_card_label(self):
        examples = {
            "TMJ clicking and headache": "Jaw pain",
            "Rib and mid-back pain when twisting": "Mid-back",
            "Return to running after an ankle sprain": "Ankle sprains",
            "Sacroiliac joint and lower back pain": "Pelvic girdle",
            "Pelvic pain during pregnancy": "Pregnancy",
            "Postpartum neck pain": "Pregnancy",
            "Shin splints and return to sport": "Sports injuries",
            "Lumbar spinal stenosis": "Spinal stenosis",
            "Degenerative lumbar spondylolisthesis": "Spondylolisthesis",
            "Knee osteoarthritis and stairs": "Osteoarthritis",
            "What does a chiropractor do?": "Chiropractic assessment",
            "Achilles tendon and heel pain": "Achilles tendon",
            "Activity pacing for persistent pain": "Persistent pain",
            "Return to work after a back injury": "Workplace ergonomics",
            "Falls prevention at home": "Balance",
            "Headache with neck pain": "Headaches",
            "Herniated disc and foot numbness": "Disc-related",
        }
        for title, expected in examples.items():
            with self.subTest(title=title):
                item = {"slug": blog.slugify(title), "title": title, "category": "Lower back pain"}
                self.assertTrue(blog._post_cluster(item).startswith(expected))

    def test_rotation_reaches_all_areas_and_preserves_priorities(self):
        self.assertEqual(len(blog.TOPICS_BY_NAME), 24)
        for start in ([], [{"focus": blog.PRIORITY_TOPICS[0]["name"]}] * 20):
            history = list(start)
            for _ in range(3):
                cycle = Counter()
                for _ in range(42):
                    name = blog.choose_focus_cluster(history)["name"]
                    if history:
                        self.assertNotEqual(name in blog.PRIORITY_NAMES, history[0]["focus"] in blog.PRIORITY_NAMES)
                    history.insert(0, {"focus": name})
                    cycle[name] += 1
                self.assertEqual([cycle[c["name"]] for c in blog.PRIORITY_TOPICS], [9, 6, 6])
                self.assertEqual([cycle[c["name"]] for c in blog.ROTATING_TOPICS], [1] * 21)

    def test_topic_briefs_reach_the_model_and_links_exist(self):
        with patch.object(blog, "TOPIC_INPUT", ""), patch.object(blog, "log"), patch.object(
            blog, "openai_generate", return_value="A patient question"
        ) as generate:
            for cluster in blog.CORE_TOPIC_CLUSTERS:
                with self.subTest(name=cluster["name"]):
                    blog.pick_topic(["existing-question"], focus=cluster)
                    prompt = generate.call_args.args[0]
                    self.assertIn(cluster["brief"], prompt)
                    self.assertIn(cluster["name"], prompt)
                    self.assertIn("existing-question", prompt)
                    self.assertGreater(generate.call_args.kwargs["max_output_tokens"], 256)
                    self.assertTrue((blog.REPO_ROOT / cluster["url"].strip("/") / "index.html").is_file())
        hints, _ = blog.build_internal_link_hints("hip osteoarthritis")
        self.assertEqual(hints.count("- /services/ :"), 1)

    def test_secondary_body_region_keeps_its_service_link(self):
        with patch.object(blog, "_rank_related_posts", return_value=[]):
            related = blog.build_related_articles_html({"title": "Lower back pain in pregnancy"})
            self.assertIn('href="/services/lower-back-pain-treatment-hornsby/"', related)
            general = blog.build_related_articles_html({"title": "TMJ clicking with chewing"})
            self.assertIn('href="/services/"', general)

    def test_manual_topic_bypasses_automatic_selection(self):
        with patch.object(blog, "TOPIC_INPUT", "A specific question"), patch.object(
            blog, "openai_generate"
        ) as generate:
            self.assertEqual(blog.pick_topic([]), ("A specific question", False))
            generate.assert_not_called()

    def test_token_limit_never_accepts_a_partial_response(self):
        data = {"output": [{"type": "message", "content": [{"type": "output_text", "text": "partial"}]}]}
        for output in ([], data["output"]):
            with self.assertRaisesRegex(blog.OpenAIError, "max_output_tokens"):
                blog._response_text({"incomplete_details": {"reason": "max_output_tokens"}, "output": output})
        self.assertEqual(blog._response_text(data), "partial")

    def test_selected_focus_survives_writing_and_reading_mixed_title(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(blog, "BLOG_DIR", Path(folder)):
            post = {
                "slug": "return-to-work-with-neck-pain", "title": "Neck pain and return to work",
                "category": "Neck pain", "html_body": "<p>A practical question.</p>",
                "meta_description": "Workload and neck pain", "focus": blog.PRIORITY_TOPICS[2]["name"],
            }
            path = blog.write_post_page(post, [], "<header></header>")
            record = blog._post_record(path)
            self.assertEqual(blog._post_cluster(record), post["focus"])
            self.assertNotIn(blog.choose_focus_cluster([record])["name"], blog.PRIORITY_NAMES)
            record["focus"] = "retired category"
            self.assertTrue(blog._post_cluster(record).startswith("Workplace"))

    def test_automatic_duplicates_stop_before_images_and_writes(self):
        body = " ".join(f"sentence number {i} in a test article." for i in range(100))
        with tempfile.TemporaryDirectory() as folder, patch.object(blog, "BLOG_DIR", Path(folder)):
            old = Path(folder) / "old-article"
            old.mkdir()
            (old / "index.html").write_text(
                f'<article class="post-article"><h1>Original Title</h1><p>{body}</p></article>',
                encoding="utf-8",
            )
            article = {"title": "New title", "slug": "new-article", "html_body": "<p>A different subject.</p>"}
            self.assertIsNone(blog.duplicate_post_slug(article, ["old-article"]))
            for change in (
                {"title": "Original title!"},
                {"slug": "old-article"},
                {"html_body": f"<p>New introductory sentences.</p><p>{body.upper()}</p>"},
            ):
                with (
                    self.subTest(field=next(iter(change))),
                    patch.object(blog, "TOPIC_INPUT", ""),
                    patch.object(blog, "pick_topic", return_value=("A topic", True)),
                    patch.object(blog, "generate_article", return_value=article | change),
                    patch.object(blog, "build_generated_images") as images,
                    patch.object(blog, "write_post_page") as write,
                    patch.object(blog, "log"),
                ):
                    with self.assertRaisesRegex(ValueError, "duplicates /blog/old-article/"):
                        blog.run_pipeline()
                    images.assert_not_called()
                    write.assert_not_called()


if __name__ == "__main__":
    unittest.main()
