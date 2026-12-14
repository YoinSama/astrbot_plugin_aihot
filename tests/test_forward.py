from __future__ import annotations

import unittest

from forward import build_forward_nodes, split_forward_text


class ForwardTextTests(unittest.TestCase):
    def test_empty_text_has_no_nodes(self) -> None:
        self.assertEqual(split_forward_text(" \n "), [])
        with self.assertRaises(ValueError):
            build_forward_nodes("", uin="10001")

    def test_split_preserves_order_and_respects_line_limit(self) -> None:
        text = "first\n\nsecond\nthird\nfourth"
        chunks = split_forward_text(text, max_chars=100, max_lines=2)
        self.assertEqual(chunks, ["first\n", "second\nthird", "fourth"])
        self.assertEqual("\n".join(chunks), text)

    def test_split_respects_character_limit_and_hard_wraps_long_lines(self) -> None:
        chunks = split_forward_text("abcdefghijkl", max_chars=5, max_lines=2)
        self.assertEqual(chunks, ["abcde", "fghij", "kl"])
        self.assertTrue(all(len(chunk) <= 5 for chunk in chunks))

    def test_split_combines_character_and_line_boundaries(self) -> None:
        chunks = split_forward_text("aaaa\nbbbb\ncc", max_chars=9, max_lines=3)
        self.assertEqual(chunks, ["aaaa\nbbbb", "cc"])

    def test_forward_sender_and_positive_limits_are_required(self) -> None:
        with self.assertRaises(ValueError):
            build_forward_nodes("content", uin=" ")
        with self.assertRaises(ValueError):
            split_forward_text("content", max_chars=0)
        with self.assertRaises(ValueError):
            split_forward_text("content", max_lines=0)


if __name__ == "__main__":
    unittest.main()
