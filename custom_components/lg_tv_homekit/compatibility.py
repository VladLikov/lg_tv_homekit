"""Check the HomeKit calls used by the TV extension before registration."""

from inspect import iscoroutinefunction, signature

from pyhap.characteristic import Characteristic
from pyhap.service import Service


def unsupported_method(tv_class):
    """Return the first incompatible method, or None when the calls are supported."""
    # Core calls our overrides and our overrides call super() with these arguments.
    overrides = {
        "_get_ordered_source_list_from_state": ("self", "state"),
        "_async_update_input_state": ("self", "hk_state", "new_state"),
        "set_input_source": ("self", "value"),
        "run": ("self",),
        "async_stop": ("self",),
    }
    for name, parameters in overrides.items():
        method = getattr(tv_class, name, None)
        try:
            sig = signature(method)
            sig.bind(*parameters)
        except (TypeError, ValueError):
            return name
        if tuple(sig.parameters) != parameters or iscoroutinefunction(method):
            return name

    # For PyHAP we only call these methods, so additional optional arguments are fine.
    calls = (
        (tv_class, "add_preload_service", (None, "Lightbulb", []), {"unique_id": ""}),
        (
            Service,
            "configure_char",
            (None, "On"),
            {
                "value": False,
                "getter_callback": None,
                "setter_callback": None,
            },
        ),
        (Service, "add_linked_service", (None, None), {}),
        (Characteristic, "set_value", (None, 0), {}),
    )
    for owner, name, args, kwargs in calls:
        method = getattr(owner, name, None)
        try:
            signature(method).bind(*args, **kwargs)
        except (TypeError, ValueError):
            return name
        if iscoroutinefunction(method):
            return name
    return None
