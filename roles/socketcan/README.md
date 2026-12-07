# socketcan

SocketCAN interface via an MCP2515 SPI board on a Raspberry Pi.

Platforms: Debian.

Variables: [`defaults/main.yml`](defaults/main.yml) (with comments), validated by [`meta/argument_specs.yml`](meta/argument_specs.yml) when the role starts.

```yaml
- hosts: example
  roles:
    - thomashoell.homelab.socketcan
```
