import warnings
from importlib.metadata import version

from pephubclient.constants import DEPRECATION_MESSAGE
from pephubclient.helpers import is_registry_path, save_pep
from pephubclient.pephubclient import PEPHubClient

__app_name__: str = "pephubclient"
__version__: str = version(__app_name__)
__author__: str = "Oleksandr Khoroshevskyi, Rafal Stepien"


__all__ = [
    "PEPHubClient",
    "__app_name__",
    "__author__",
    "__version__",
    "is_registry_path",
    "save_pep",
]

warnings.warn(DEPRECATION_MESSAGE, DeprecationWarning, stacklevel=2)
