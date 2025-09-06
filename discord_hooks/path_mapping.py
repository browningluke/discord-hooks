from .utils import is_docker

_LOCAL_DATA_DIR = "./_local/data/"
_LOCAL_CONFIG_DIR = "./_local/hooks/config"
_LOCAL_PLUGINS_DIR = "./_local/hooks/plugins"

_DOCKER_DATA_DIR = "/data"
_DOCKER_CONFIG_DIR = "/hooks/config"
_DOCKER_PLUGINS_DIR = "/hooks/plugins"

DATA_DIR = _DOCKER_DATA_DIR if is_docker() else _LOCAL_DATA_DIR
CONFIG_DIR = _DOCKER_CONFIG_DIR if is_docker() else _LOCAL_CONFIG_DIR
PLUGINS_DIR = _DOCKER_PLUGINS_DIR if is_docker() else _LOCAL_PLUGINS_DIR
