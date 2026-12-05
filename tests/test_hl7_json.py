import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import hl7_json  # noqa: E402

# Supplements submitted to FHIR/packages (fhir.tx.support).
PACKAGE_SUPPLEMENTS = ("CodeSystem-icd10-da.json", "CodeSystem-icpc2E-DK.json")


class LayoutTests(unittest.TestCase):
    def test_arrays_of_objects_open_on_the_key_line(self):
        resource = {
            "resourceType": "CodeSystem",
            "jurisdiction": [{"coding": [{"system": "urn:iso:std:iso:3166", "code": "DK"}]}],
            "property": [{"code": "a"}, {"code": "b"}],
            "meta": {"profile": ["http://example.org/p1", "http://example.org/p2"]},
            "title": "Æblegrød",
        }
        self.assertEqual(hl7_json.dumps(resource), (
            '{\n'
            '  "resourceType" : "CodeSystem",\n'
            '  "jurisdiction" : [{\n'
            '    "coding" : [{\n'
            '      "system" : "urn:iso:std:iso:3166",\n'
            '      "code" : "DK"\n'
            '    }]\n'
            '  }],\n'
            '  "property" : [{\n'
            '    "code" : "a"\n'
            '  },\n'
            '  {\n'
            '    "code" : "b"\n'
            '  }],\n'
            '  "meta" : {\n'
            '    "profile" : ["http://example.org/p1", "http://example.org/p2"]\n'
            '  },\n'
            '  "title" : "Æblegrød"\n'
            '}\n'))

    def test_round_trips_through_a_json_parser(self):
        resource = {"a": [{"b": [1, 2, 3], "c": None, "d": True}], "e": {"f": "g"}}
        self.assertEqual(json.loads(hl7_json.dumps(resource)), resource)


class PublishedSupplementTests(unittest.TestCase):
    def test_committed_supplements_are_in_hl7_layout(self):
        # A regenerated file must not show a reformatting diff against what is submitted to FHIR/packages.
        for name in PACKAGE_SUPPLEMENTS:
            with self.subTest(name):
                text = (ROOT / "fhir" / name).read_text(encoding="utf-8")
                self.assertEqual(hl7_json.dumps(json.loads(text)), text)

    def test_committed_supplements_state_neither_case_sensitivity_nor_count(self):
        # The validator rejects caseSensitive on a supplement, and checks a stated count against the base system.
        for name in PACKAGE_SUPPLEMENTS:
            with self.subTest(name):
                resource = json.loads((ROOT / "fhir" / name).read_text(encoding="utf-8"))
                self.assertNotIn("caseSensitive", resource)
                self.assertNotIn("count", resource)
                self.assertEqual(resource["content"], "supplement")


if __name__ == "__main__":
    unittest.main()
