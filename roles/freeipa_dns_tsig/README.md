# freeipa_dns_tsig

TSIG key and named include for external-dns updates on the FreeIPA server.

Platforms: EL.

Variables: [`defaults/main.yml`](defaults/main.yml) (with comments), validated by [`meta/argument_specs.yml`](meta/argument_specs.yml) when the role starts.

Required (no default; secrets – keep them in a vault): `freeipa_dns_tsig_key_name`, `freeipa_dns_tsig_algorithm`, `freeipa_dns_tsig_secret`.

```yaml
- hosts: example
  roles:
    - thomashoell.homelab.freeipa_dns_tsig
```
