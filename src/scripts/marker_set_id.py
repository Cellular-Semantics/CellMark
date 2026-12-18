"""
Deterministic IDs for the CL_KG marker sets generated from external marker sources (CellxGene, CellMarker).

A marker set is identified by its source and the (CL term, tissue, species) it describes. The source must be part of
the seed: without it, a CellxGene and a CellMarker marker set for the same cell type, tissue and species get the same
IRI, and CL_KG merges them into one node carrying both sources' genes (CL_KG issue #88).
"""

import uuid


def marker_set_id(source: str, cl_term: str, uberon_uri: str, taxon_uri: str) -> str:
    """
    Return the deterministic UUID of a marker set.

    Args:
        source: Short name of the marker source, e.g. ``"cellxgene"`` or ``"cellmarker"``.
        cl_term: CL term the marker set characterizes.
        uberon_uri: Tissue IRI, or ``""`` when the source gives none.
        taxon_uri: NCBITaxon IRI.

    Returns:
        The UUID as a string; templates write it as ``CLM:<uuid>``.
    """
    if not source:
        raise ValueError("source is required: marker sets of different sources must not share IDs")
    return str(uuid.uuid5(uuid.NAMESPACE_URL, f"{source}|{cl_term}|{uberon_uri}|{taxon_uri}"))
