# unifi_os_backup

Daily off-box backup of the UniFi Network application to S3.

Platforms: EL.

Variables: [`defaults/main.yml`](defaults/main.yml) (with comments), validated by [`meta/argument_specs.yml`](meta/argument_specs.yml) when the role starts.

Required (no default): `unifi_os_backup_api`, `unifi_os_backup_bucket`, `unifi_os_backup_region`, `unifi_os_backup_on_calendar`, and the secrets `unifi_os_backup_access_key_id`, `unifi_os_backup_secret_access_key`, `unifi_os_backup_username`, `unifi_os_backup_password`.

```yaml
- hosts: example
  roles:
    - thomashoell.homelab.unifi_os_backup
```
