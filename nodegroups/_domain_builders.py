"""Shared construction of domain variants without extra node groups."""
from nodebpy import geometry as g


DOMAINS = (("Point", "point"), ("Edge", "edge"), ("Face", "face"), ("Spline", "spline"), ("Instance", "instance"))


def store_float_by_domain(geometry, selection, domain, name, value, step=1):
    with g.Frame(f"{step}. Store the field on the selected domain"):
        variants = {label: getattr(g.StoreNamedAttribute, key).float(geometry, selection, name, value) for label, key in DOMAINS}
        return g.MenuSwitch.geometry(domain, variants).o.output


def delete_by_domain(geometry, selection, domain, step=1):
    with g.Frame(f"{step}. Delete selected elements on the chosen domain"):
        variants = {label: getattr(g.DeleteGeometry, key)(geometry, selection) for label, key in DOMAINS}
        return g.MenuSwitch.geometry(domain, variants).o.output
