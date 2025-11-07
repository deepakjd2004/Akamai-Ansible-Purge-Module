#!/usr/bin/python

from ansible.module_utils.basic import AnsibleModule
import requests
from akamai.edgegrid import EdgeGridAuth, EdgeRc
from os.path import expanduser

def run_module():
    module_args = dict(
        auth_method=dict(type='str', choices=['edgerc', 'direct'], default='edgerc'),
        edgerc_path=dict(type='str', default="~/.edgerc"),
        section=dict(type='str', default="default"),
        host=dict(type='str', required=False),
        client_token=dict(type='str', required=False, no_log=True),
        client_secret=dict(type='str', required=False, no_log=True),
        access_token=dict(type='str', required=False, no_log=True),
        purge_type=dict(type='str', choices=['url', 'arl', 'cpcode'], default='url'),
        network=dict(tyoe='str',choices=['staging', 'production'], default='production'),
        objects=dict(type='list', required=True),
        action=dict(type='str', choices=['invalidate', 'delete'], default='invalidate'),
        timeout=dict(type='int', default=30)
    )

    result = dict(changed=False, response={})

    module = AnsibleModule(argument_spec=module_args, supports_check_mode=True)

    if module.check_mode:
        module.exit_json(changed=False, msg="Check mode: would purge", objects=module.params['objects'])

    auth_method = module.params['auth_method']
    session = requests.Session()

    # ----- Option 1: edgerc -----
    if auth_method == "edgerc":
        try:
            edgerc = EdgeRc(expanduser(module.params['edgerc_path']))
            section = module.params['section']
            baseurl = f"https://{edgerc.get(section, 'host')}"
            session.auth = EdgeGridAuth.from_edgerc(edgerc, section)
        except Exception as e:
            module.fail_json(msg=f"Failed to load .edgerc: {e}", **result)

    # ----- Option 2: direct -----
    elif auth_method == "direct":
        if not (module.params['host'] and module.params['client_token']
                and module.params['client_secret'] and module.params['access_token']):
            module.fail_json(msg="host, client_token, client_secret, access_token are required when auth_method=direct", **result)
        baseurl = module.params['host'].rstrip('/')
        session.auth = EdgeGridAuth(
            client_token=module.params['client_token'],
            client_secret=module.params['client_secret'],
            access_token=module.params['access_token']
        )

    # Build purge endpoint
       # Build purge endpoint
    endpoint = f"{baseurl}/ccu/v3/{module.params['action']}/{module.params['purge_type']}/{module.params['network']}"

    # Convert objects depending on purge type
    objects = module.params['objects']
    if module.params['purge_type'] == "cpcode":
        objects = [int(o) for o in objects]
    else:
        objects = [str(o) for o in objects]

    try:
        resp = session.post(endpoint,
                            json={"objects": objects},
                            timeout=module.params['timeout'])
        resp.raise_for_status()
        result['changed'] = True
        result['response'] = resp.json()
    except requests.exceptions.RequestException as e:
        module.fail_json(msg=f"HTTP request failed: {e}", **result)

    module.exit_json(**result)

def main():
    run_module()

if __name__ == '__main__':
    main()
