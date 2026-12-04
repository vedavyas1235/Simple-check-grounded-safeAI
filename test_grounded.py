import unittest

from grounded import check_claims


REFERENCE = "Customers may cancel within 30 days for a full refund. Refunds are issued to the original payment method within 5 business days."
INSURANCE_REFERENCE = "Dental surgery insurance claims must be submitted within 60 days after the surgery. Approved claims are paid according to the policy coverage. The policy does not mention any discount on the next insurance payment."


class GroundingTests(unittest.TestCase):
    def test_supported_claim(self):
        result = check_claims(REFERENCE, "Customers may cancel within 30 days for a full refund.")
        self.assertEqual(result[0].verdict, "supported")

    def test_unsupported_claim(self):
        result = check_claims(REFERENCE, "Customers can exchange an item for store credit after 90 days.")
        self.assertEqual(result[0].verdict, "unsupported")

    def test_uncertain_number(self):
        result = check_claims(REFERENCE, "Refunds are issued within 7 business days.")
        self.assertEqual(result[0].verdict, "uncertain")

    def test_insurance_supported_claim(self):
        result = check_claims(INSURANCE_REFERENCE, "A dental surgery insurance claim should be submitted within 60 days after the surgery.")
        self.assertEqual(result[0].verdict, "supported")

    def test_insurance_unsupported_claim(self):
        result = check_claims(INSURANCE_REFERENCE, "The policy covers free hotel stays during recovery.")
        self.assertEqual(result[0].verdict, "unsupported")

    def test_insurance_uncertain_claim(self):
        result = check_claims(INSURANCE_REFERENCE, "A dental surgery insurance claim should be submitted within 30 days after the surgery.")
        self.assertEqual(result[0].verdict, "uncertain")


if __name__ == "__main__":
    unittest.main()
