import logging
from .defaults import LOGGER_NAME, PLUGINS_DIR

logger = logging.getLogger(LOGGER_NAME)


CONTEXT = {}


def _load_plugin(filename, context):
    source = open(filename).read()
    code = compile(source, filename, "exec")
    exec(code, context)
    return (context["setup"], context["run"])


def load_plugin(name, context={}):
    logger.warning(f"Loading plugin: {name}")
    return _load_plugin(f"{PLUGINS_DIR}/{name}/plugin.py", CONTEXT | context)
