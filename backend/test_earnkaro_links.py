"""Product URLs must be clean before they become affiliate links."""

import unittest

from earnkaro import clean_product_url


class CleanProductUrlTest(unittest.TestCase):
    def test_drops_google_fragment_from_ajio_links(self):
        page = "https://www.ajio.com/campus-men-running-shoes/p/702688501_grey"
        self.assertEqual(clean_product_url(page + "#gmf"), page)

    def test_keeps_product_params_and_drops_tracking(self):
        self.assertEqual(
            clean_product_url("https://www.flipkart.com/x/p/itm1?pid=ABC&utm_source=g#top"),
            "https://www.flipkart.com/x/p/itm1?pid=ABC",
        )


if __name__ == "__main__":
    unittest.main()
