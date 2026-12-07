# stiebel_exporter

stiebel_exporter (heat pump via CAN bus) from its GitHub release.

Platforms: Debian.

Variables: [`defaults/main.yml`](defaults/main.yml) (with comments), validated by [`meta/argument_specs.yml`](meta/argument_specs.yml) when the role starts.

```yaml
- hosts: example
  roles:
    - thomashoell.homelab.stiebel_exporter
```
