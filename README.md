# Ansible Akamai Purge Module

This repository contains a custom Ansible module that integrates with the Akamai Fast Purge API to automate cache purging.  
It supports purging by **URL, ARL, CPCode, and Cache Tag**, and can authenticate via:

- `.edgerc` file
- Ansible Vault
- HashiCorp Vault

---

## Features

- Purge by `url`, `arl`, `cpcode`, or `tag`
- Support for `staging` and `production` networks
- Secure authentication using `.edgerc` or external secret managers
- Easy integration into Ansible playbooks

---

## Requirements

- Python 3.8+
- Ansible 2.9
- Required Python libraries:
  - `requests`
  - `akamai-edgegrid`
  - `ansible.module_utils.basic`

## Install dependencies:

```bash
pip install requests akamai-edgegrid
```

## Setup

- Clone this repository and copy the module into your Ansible modules path:

```bash
mkdir -p ~/.ansible/plugins/modules
cp akamai_purge.py ~/.ansible/plugins/modules/
```

- Ensure your .edgerc is configured:

```bash
[default]
client_token = your_client_token
client_secret = your_client_secret
access_token = your_access_token
host = akab-xxxxxxxx.luna.akamaiapis.net
```

## Usage

Example playbook for e.g. purge.yml:

```bash
- name: Purge via .edgerc
  hosts: localhost
  tasks:

  - name: Purge Operation
    akamai_purge:
    auth_method: edgerc
    edgerc_path: "~/.edgerc"
    section: "default"
    purge_type: url
    network: production
    objects: - "https://www.gunrealestate.online/" - "https://www.gunrealestate.online/services.html"
    register: purge_result

  - name: Show Akamai purge API response
    debug:
    var: purge_result.response
```

Running the playbook

```bash
ansible-playbook purge.yml
```

Example Output

```bash
TASK [Purge Operation] ******************************\*\*\*\*******************************
changed: [localhost]

TASK [Show Akamai purge API response] ************************\*************************
ok: [localhost] => {
"purge_result.response": {
"detail": "Request accepted",
"estimatedSeconds": 5,
"httpStatus": 201,
"purgeId": "eiup-LxpiE7XMnPkqh1WCgzUoi3",
"supportId": "eiup-LxpiE7XMnPkqh1WCgzUoi3"
}
}
```

## Security Options

- .edgerc file (default)

- Ansible Vault – store credentials securely and decrypt during runtime

- HashiCorp Vault – fetch credentials dynamically
