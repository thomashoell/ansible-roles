# garage

Garage S3 object store (Podman quadlet) behind nginx with TLS (Let's Encrypt via Route53 DNS-01).

Platforms: Fedora.

Variables: [`defaults/main.yml`](defaults/main.yml) (with comments), validated by [`meta/argument_specs.yml`](meta/argument_specs.yml) when the role starts.

Required (no default): `garage_fqdn`, `garage_backing_dir`, `garage_s3_sources`, `garage_admin_sources`, and the secrets `garage_rpc_secret`, `garage_admin_token`, `garage_metrics_token`, `garage_acme_access_key_id`, `garage_acme_secret_access_key`.

```yaml
- hosts: example
  roles:
    - thomashoell.homelab.garage
```
