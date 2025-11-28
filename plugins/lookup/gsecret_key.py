from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = """
    name: gsecret_key
    author:
      - tigattack (@tigattack)
      - ripplefcl (@ripplefcl)
    version_added: "1.0.0"
    requirements:
      - E(MIRROR_KEY_ACCESS_TOKEN) environment variable
      - E(MIRROR_KEY_CACHE_URL) environment variable
      - E(MIRROR_KEY_GSECRET_DEFAULT_CHAIN) environment variable (optional, can be overridden with chain parameter)
    short_description: Retrieve secrets from the Mirror Key GSecret API
    description:
      - Lookup a secret from the Mirror Key GSecret API by key.
      - The chain can be specified as a keyword argument or via the MIRROR_KEY_GSECRET_DEFAULT_CHAIN environment variable.
    options:
      _terms:
        description: Secret key to retrieve
        required: true
        type: str
      chain:
        description: Chain to use for the lookup. If not specified, uses MIRROR_KEY_GSECRET_DEFAULT_CHAIN environment variable.
        required: false
        type: str
"""

EXAMPLES = """
- name: Retrieve single secret by key with default chain
  ansible.builtin.debug:
    msg: >-
      {{ lookup('ripplefcl.mirrorkey.gsecret_key', 'my_key') }}

- name: Retrieve secret by key with chain as keyword argument
  ansible.builtin.debug:
    msg: >-
      {{ lookup('ripplefcl.mirrorkey.gsecret_key', 'my_secret_key', chain='my_chain') }}

- name: Retrieve multiple secrets with chain as keyword argument
  ansible.builtin.debug:
    msg: >-
      {{ lookup('ripplefcl.mirrorkey.gsecret_key', 'secret1', 'secret2', chain='my_chain') }}
"""

RETURN = """
  _raw:
    description: Retrieved secret
    type: str
    returned: success
    sample: '{"id": "01fae166-302b-4e75-b7a4-c6887ef7e3a8", "key": "my_secret_key", "value": "my_secret_value"}'
"""

import http.client  # noqa: E402
import json  # noqa: E402
import os  # noqa: E402
from urllib.parse import urlparse  # noqa: E402

from ansible.errors import (  # type: ignore # noqa: E402
    AnsibleLookupError,
    AnsibleUndefinedVariable,
)
from ansible.plugins.lookup import LookupBase  # type: ignore # noqa: E402
from ansible.utils.display import Display  # type: ignore # noqa: E402

display = Display()

REQUEST_TIMEOUT = 15


class GSecretKeyLookupException(AnsibleLookupError):
    pass


class MKGsecretKeySecretLookup:
    def __init__(self, default_chain: str | None) -> None:
        self.default_chain = default_chain
        self.token = os.environ.get("MIRROR_KEY_ACCESS_TOKEN")
        base_url = os.environ.get("MIRROR_KEY_CACHE_URL")

        # Normalise MIRROR_KEY_CACHE_URL
        if base_url and base_url.endswith("/"):
            self.base_url = base_url.rstrip("/")
        else:
            self.base_url = base_url

    def make_request(self, request_path: str, chain: str):
        """Perform an HTTP GET request to the gsecret key endpoint."""
        if not self.base_url:
            raise AnsibleUndefinedVariable("MIRROR_KEY_CACHE_URL environment variable must be set.")
        if not self.token:
            raise AnsibleUndefinedVariable("MIRROR_KEY_ACCESS_TOKEN environment variable must be set.")
        parsed_url = urlparse(self.base_url)
        conn = (
            http.client.HTTPSConnection(parsed_url.netloc, timeout=REQUEST_TIMEOUT)
            if parsed_url.scheme == "https"
            else http.client.HTTPConnection(parsed_url.netloc, timeout=REQUEST_TIMEOUT)
        )

        # Ensure endpoint starts with a slash
        if not request_path.startswith("/"):
            request_path = f"/gsecret/{chain}/key/{request_path}"

        try:
            request_url = f"{parsed_url.path}{request_path}"
            conn.request("GET", request_url, headers={"Authorization": f"Bearer {self.token}"})
            response = conn.getresponse()
            data = response.read()
            conn.close()

            if response.status == 200:
                return json.loads(data)
            raise GSecretKeyLookupException(f"Failed to retrieve secret: {response.status} - {data.decode()}")
        except (http.client.HTTPException, TimeoutError) as err:
            raise GSecretKeyLookupException(f"Error while querying gsecret key: {err}")

    def get_secret(self, secret_identifier: str, chain: str | None = None):
        """Get and return the secret with the given secret_key."""
        if chain is None:
            if self.default_chain is None:
                raise AnsibleLookupError("No chain specified and no default chain set. Set a default chain or provide one.")
            chain = self.default_chain
        if not self.token:
            raise AnsibleUndefinedVariable("MIRROR_KEY_ACCESS_TOKEN environment variable must be set.")

        return self.make_request(secret_identifier, chain)


class LookupModule(LookupBase):
    def run(self, terms: list[str], variables=None, **kwargs):  # type: ignore
        default_chain = os.environ.get("MIRROR_KEY_GSECRET_DEFAULT_CHAIN")
        gsec_key_client = MKGsecretKeySecretLookup(default_chain=default_chain)

        if len(terms) == 0:
            return []

        # Check if chain is provided as a keyword argument
        chain = kwargs.get("chain")

        return [gsec_key_client.get_secret(term, chain) for term in terms]
