# unifi_os_cert

certmonger host certificate for the UniFi OS Server console.

Platforms: EL.

Variables: [`defaults/main.yml`](defaults/main.yml) (with comments), validated by [`meta/argument_specs.yml`](meta/argument_specs.yml) when the role starts.

Required (no default): `unifi_os_cert_fqdn`.

```yaml
- hosts: example
  roles:
    - thomashoell.homelab.unifi_os_cert
```
