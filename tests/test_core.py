import unittest
from corpusseal.core import scan, normalize


class ScanTests(unittest.TestCase):
    def test_exact_near_and_conflicting_label(self):
        train = [{"id":"tr1","text":"How can I change my PIN?","label":"pin"},{"id":"tr2","text":"Refund my order","label":"refund"}]
        test = [{"id":"te1","text":"how can i change my pin","label":"pin"},{"id":"te2","text":"Refund my orders","label":"other"}]
        result = scan(train, test, 0.6)
        self.assertEqual(result["leak_pairs"], 2)
        self.assertEqual([x["kind"] for x in result["findings"]], ["exact", "near"])
        self.assertEqual(result["label_conflicts"], 1)

    def test_no_shared_grams_and_unicode_normalization(self):
        self.assertEqual(normalize("ＦＯＯ!"), "foo")
        self.assertEqual(scan([{"id":"a","text":"banana","label":"x"}], [{"id":"b","text":"zebra","label":"y"}])["leak_pairs"], 0)

    def test_threshold_validation(self):
        with self.assertRaises(ValueError):
            scan([], [], 0)


if __name__ == "__main__":
    unittest.main()
