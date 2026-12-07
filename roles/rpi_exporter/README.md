# rpi_exporter

Configuration of a hand-installed rpi_exporter on 64-bit Raspberry Pi OS.

Platforms: Debian.

Variables: [`defaults/main.yml`](defaults/main.yml) (with comments), validated by [`meta/argument_specs.yml`](meta/argument_specs.yml) when the role starts.

```yaml
- hosts: example
  roles:
    - thomashoell.homelab.rpi_exporter
```
