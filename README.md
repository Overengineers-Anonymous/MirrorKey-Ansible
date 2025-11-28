# Ansible Collection - ripplefcl.mirrorkey

This collection provides lookup plugins for querying Mirror Key GSecret API.

## Installation

```
ansible-galaxy collection install ripplefcl.mirrorkey
```

## Requirements

The following environment variables must be set:
- `MIRROR_KEY_ACCESS_TOKEN` - Access token for Mirror Key API
- `MIRROR_KEY_CACHE_URL` - URL of the Mirror Key cache service
- `MIRROR_KEY_GSECRET_DEFAULT_CHAIN` (optional) - Default chain to use for lookups

## Usage

### gsecret_id - Lookup secrets by ID

**Lookup single secret by ID with default chain:**

```yml
- name: Get secret by ID
  ansible.builtin.debug:
    msg: "{{ lookup('ripplefcl.mirrorkey.gsecret_id', '01fae166-302b-4e75-b7a4-c6887ef7e3a8') }}"

# Returns: {"id": "01fae166-302b-4e75-b7a4-c6887ef7e3a8", "key": "my_secret_key", "value": "my_secret_value"}
```

**Lookup secret by ID with chain as keyword argument:**

```yml
- name: Get secret by ID with specific chain
  ansible.builtin.debug:
    msg: "{{ lookup('ripplefcl.mirrorkey.gsecret_id', '01fae166-302b-4e75-b7a4-c6887ef7e3a8', chain='my_chain') }}"
```

**Lookup multiple secrets by ID:**

```yml
- name: Get multiple secrets
  ansible.builtin.debug:
    msg: "{{ lookup('ripplefcl.mirrorkey.gsecret_id', '01fae166-302b-4e75-b7a4-c6887ef7e3a8', '02abc123-456d-7e89-f0a1-b2c3d4e5f6a7', chain='my_chain') }}"
```

**Access only the secret value:**

```yml
- name: Get secret value only
  ansible.builtin.debug:
    msg: "{{ lookup('ripplefcl.mirrorkey.gsecret_id', '01fae166-302b-4e75-b7a4-c6887ef7e3a8', chain='my_chain').value }}"

# Returns: "my_secret_value"
```

### gsecret_key - Lookup secrets by key

**Lookup single secret by key with default chain:**

```yml
- name: Get secret by key
  ansible.builtin.debug:
    msg: "{{ lookup('ripplefcl.mirrorkey.gsecret_key', 'my_secret_key') }}"

# Returns: {"id": "01fae166-302b-4e75-b7a4-c6887ef7e3a8", "key": "my_secret_key", "value": "my_secret_value"}
```

**Lookup secret by key with chain as keyword argument:**

```yml
- name: Get secret by key with specific chain
  ansible.builtin.debug:
    msg: "{{ lookup('ripplefcl.mirrorkey.gsecret_key', 'my_secret_key', chain='my_chain') }}"
```

**Lookup multiple secrets by key:**

```yml
- name: Get multiple secrets
  ansible.builtin.debug:
    msg: "{{ lookup('ripplefcl.mirrorkey.gsecret_key', 'secret1', 'secret2', chain='my_chain') }}"
```

**Access only the secret value:**

```yml
- name: Get secret value only
  ansible.builtin.debug:
    msg: "{{ lookup('ripplefcl.mirrorkey.gsecret_key', 'my_secret_key', chain='my_chain').value }}"

# Returns: "my_secret_value"
```
