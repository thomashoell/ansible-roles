# kvm_host

Base configuration of a KVM host: network bridge, firewall, NFS, storage, textfile collectors, VM autostart.

Platforms: Fedora.

Variables: [`defaults/main.yml`](defaults/main.yml) (with comments), validated by [`meta/argument_specs.yml`](meta/argument_specs.yml) when the role starts.

Required (no default): `kvm_host_hostname`, `kvm_host_ntp_server`, `kvm_host_bridge`.

```yaml
- hosts: example
  roles:
    - thomashoell.homelab.kvm_host
```
