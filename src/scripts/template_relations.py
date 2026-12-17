"""
Relations used in the CL_KG ROBOT templates, and helpers to write their template columns.

The templates link one class to another (marker set -> gene, CL term -> marker set,
protein -> GO term / taxon). These links must be written as existential restrictions
(``SC 'has part' some %``), not as IRI annotations (``AI BFO:0000051``): an ``AI`` column makes
ROBOT declare the RO/BFO property as an owl:AnnotationProperty, while RO, CL and GO declare it as
an owl:ObjectProperty. A property declared as both is not OWL 2 DL, and downstream tools then
read the triples as object property assertions, which turns both ends into individuals
(CL_KG issue #92: CL terms both Classes and Individuals).

ROBOT only resolves a property in a class expression as an object property when it is
referenced by label and declared in the template's ``--input`` ontology. Pass
``src/templates/cl_kg/template_relations.ofn`` (written from RELATION_LABELS below) as input
to every template that uses these columns.
"""

import os

TEMPLATE_RELATIONS_PATH = os.path.join(
    os.path.dirname(os.path.realpath(__file__)), "../templates/cl_kg/template_relations.ofn"
)

# CURIE -> rdfs:label, as in RO. Object properties only: RO:0002175 (present in taxon) is an annotation
# property in RO/CL/Uberon, so templates keep it as an AI column.
RELATION_LABELS = {
    "BFO:0000050": "part of",
    "BFO:0000051": "has part",
    "RO:0001025": "located in",
    "RO:0002162": "in taxon",
    "RO:0002263": "acts upstream of",
    "RO:0002264": "acts upstream of or within",
    "RO:0002325": "colocalizes with",
    "RO:0002326": "contributes to",
    "RO:0002327": "enables",
    "RO:0002331": "involved in",
    "RO:0002432": "is active in",
    "RO:0004032": "acts upstream of or within, positive effect",
    "RO:0004033": "acts upstream of or within, negative effect",
    "RO:0004034": "acts upstream of, positive effect",
    "RO:0004035": "acts upstream of, negative effect",
    "RO:0015004": "has characterizing marker set",
}

PREFIXES = {
    "BFO": "http://purl.obolibrary.org/obo/BFO_",
    "RO": "http://purl.obolibrary.org/obo/RO_",
}


def some(curie, kind="SC", split=None):
    """
    ROBOT template string for an existential restriction on ``curie``.

    Args:
        curie: relation CURIE, a key of RELATION_LABELS.
        kind: ``SC`` (subclass of, for classes) or ``TI`` (type, for individuals).
        split: optional SPLIT separator.
    Returns:
        e.g. ``SC 'has part' some %``
    """
    if curie not in RELATION_LABELS:
        raise ValueError(f"No label for relation {curie}: add it to RELATION_LABELS")
    column = f"{kind} '{RELATION_LABELS[curie]}' some %"
    if split:
        column += f" SPLIT={split}"
    return column


def to_iri(curie):
    prefix, local_id = curie.split(":", 1)
    return PREFIXES[prefix] + local_id


def relations_ofn():
    """Functional-syntax ontology declaring every relation as a labelled object property."""
    lines = [
        "Prefix(rdfs:=<http://www.w3.org/2000/01/rdf-schema#>)",
        "",
        "Ontology(",
    ]
    for curie, label in RELATION_LABELS.items():
        lines.append(f"Declaration(ObjectProperty(<{to_iri(curie)}>))")
        lines.append(f'AnnotationAssertion(rdfs:label <{to_iri(curie)}> "{label}")')
    lines.append(")")
    return "\n".join(lines) + "\n"


def write_relations_ofn(path=TEMPLATE_RELATIONS_PATH):
    with open(path, "w", encoding="utf-8") as out:
        out.write(relations_ofn())


if __name__ == "__main__":
    write_relations_ofn()
