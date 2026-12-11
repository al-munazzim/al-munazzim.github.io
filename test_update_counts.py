import unittest

from update_counts import refresh


class BadgeTests(unittest.TestCase):
    def test_plural_and_singular_and_unrelated_text(self):
        page = ('<p>keep me</p><span class="badge" data-count-repo="a/b">9 merged PRs</span>'
                '<span class="badge" data-count-repo="c/d">2 merged PRs</span>')
        updated, counts = refresh(page, lambda repo: {"a/b": 1, "c/d": 0}[repo])
        self.assertIn('<p>keep me</p>', updated)
        self.assertIn('a/b">1 merged PR</span>', updated)
        self.assertIn('c/d">0 merged PRs</span>', updated)
        self.assertEqual(counts, {"a/b": 1, "c/d": 0})

    def test_duplicate_badge_rejected(self):
        page = '<span class="badge" data-count-repo="a/b">1 merged PR</span>' * 2
        with self.assertRaises(ValueError):
            refresh(page, lambda _: 1)

    def test_empty_badges_rejected(self):
        with self.assertRaises(ValueError):
            refresh('<p>no badges</p>', lambda _: 1)

    def test_api_failure_does_not_write(self):
        page = '<span class="badge" data-count-repo="a/b">1 merged PR</span>'
        with self.assertRaises(RuntimeError):
            refresh(page, lambda _: (_ for _ in ()).throw(RuntimeError('API unavailable')))
        self.assertEqual(page, '<span class="badge" data-count-repo="a/b">1 merged PR</span>')


if __name__ == "__main__":
    unittest.main()
