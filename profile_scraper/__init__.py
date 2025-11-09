from os.path import dirname, basename, isfile
from .person import Person
from .objects import Institution, Experience, Education, Contact
from . import actions
# from .company import Company  # Module not available
# from .jobs import Job  # Module not available
# from .job_search import JobSearch  # Module not available
from .anti_detection import (
    setup_chrome_options,
    get_random_user_agent,
    random_delay,
    random_long_delay,
    ProxyRotator,
    format_proxy,
    get_custom_headers,
    USER_AGENTS,
)         

__version__ = "2.11.5"

import glob
modules = glob.glob(dirname(__file__)+"/*.py")
__all__ = [ basename(f)[:-3] for f in modules if isfile(f) and not f.endswith('__init__.py')]
