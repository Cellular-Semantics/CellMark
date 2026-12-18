import csv
import os
import tempfile
import unittest

import pandas as pd

import cellmarker_marker_template_genenrator as cellmarker
import cellxgene_marker_template_generator as cellxgene
from marker_set_id import marker_set_id

TAXON = "http://purl.obolibrary.org/obo/NCBITaxon_9606"
LUNG = "http://purl.obolibrary.org/obo/UBERON_0002048"


def read_rows(path):
    """Data rows of a ROBOT template: the two header rows are skipped."""
    with open(path, encoding="utf-8") as f:
        return list(csv.reader(f, delimiter="\t"))[2:]


class MarkerSetIdTestCase(unittest.TestCase):

    def test_deterministic(self):
        self.assertEqual(
            marker_set_id("cellxgene", "CL:0000235", LUNG, TAXON),
            marker_set_id("cellxgene", "CL:0000235", LUNG, TAXON),
        )

    def test_sources_do_not_share_ids(self):
        self.assertNotEqual(
            marker_set_id("cellxgene", "CL:0000235", LUNG, TAXON),
            marker_set_id("cellmarker", "CL:0000235", LUNG, TAXON),
        )

    def test_source_required(self):
        with self.assertRaises(ValueError):
            marker_set_id("", "CL:0000235", LUNG, TAXON)


class CellxgeneWriteTemplatesTestCase(unittest.TestCase):

    def test_marker_set_without_genes_is_skipped(self):
        mapping = {
            TAXON: {
                LUNG: {
                    # one marker with an NCBI Gene IRI
                    "CL:0000235": [
                        {"gene": "MARCO", "gene_iri": "http://identifiers.org/ncbigene/8685",
                         "marker_score": 2.1, "pc": 0.8},
                        {"gene": "NOHIT", "marker_score": 1.5, "pc": 0.4},
                    ],
                    # no marker passed the threshold
                    "CL:0000236": [],
                    # markers, but none resolved to an NCBI Gene IRI
                    "CL:0000084": [{"gene": "NOHIT", "marker_score": 1.2, "pc": 0.3}],
                }
            }
        }
        with tempfile.TemporaryDirectory() as tmp:
            cellxgene.write_templates(mapping, tmp)
            sets = read_rows(os.path.join(tmp, "cellxgene_marker_set_template.tsv"))
            annotations = read_rows(os.path.join(tmp, "cellxgene_marker_annotations_template.tsv"))

        expected_id = f"CLM:{marker_set_id('cellxgene', 'CL:0000235', LUNG, TAXON)}"
        self.assertEqual([["CL:0000235", expected_id]], sets)
        self.assertEqual(1, len(annotations))
        self.assertEqual(expected_id, annotations[0][0])
        self.assertEqual("http://identifiers.org/ncbigene/8685", annotations[0][3])


class CellmarkerWriteTemplatesTestCase(unittest.TestCase):

    def test_ids_are_cellmarker_scoped(self):
        df = pd.DataFrame(
            [
                {"ID": "CL:0000235", "MARKER": "http://identifiers.org/ncbigene/8685",
                 "MARKER_SYMBOL": "MARCO", "TISSUE": "UBERON_0002048", "SPECIES": TAXON,
                 "SOURCE": "CellMarker", "REFERENCE": "PMID:1"},
                {"ID": "CL:0000235", "MARKER": "http://identifiers.org/ncbigene/4360",
                 "MARKER_SYMBOL": "MRC1", "TISSUE": "UBERON_0002048", "SPECIES": TAXON,
                 "SOURCE": "CellMarker", "REFERENCE": "PMID:2"},
            ]
        )
        with tempfile.TemporaryDirectory() as tmp:
            cellmarker.write_templates(df, tmp)
            sets = read_rows(os.path.join(tmp, "cellmarker_marker_set_template.tsv"))
            annotations = read_rows(os.path.join(tmp, "cellmarker_marker_annotations_template.tsv"))

        expected_id = f"CLM:{marker_set_id('cellmarker', 'CL:0000235', LUNG, TAXON)}"
        self.assertEqual([["CL:0000235", expected_id]], sets)
        self.assertEqual({expected_id}, {row[0] for row in annotations})
        self.assertNotEqual(f"CLM:{marker_set_id('cellxgene', 'CL:0000235', LUNG, TAXON)}", expected_id)


if __name__ == '__main__':
    unittest.main()
