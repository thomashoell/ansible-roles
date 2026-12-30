# freeipa_backup

Regular full `ipa-backup` of a FreeIPA server, encrypted for a GPG public key and uploaded to S3.

The IPA services are down while the data is copied. A failed or hanging `ipa-backup` starts them again.

Platforms: EL, Fedora.

Variables: [`defaults/main.yml`](defaults/main.yml) (with comments), validated by [`meta/argument_specs.yml`](meta/argument_specs.yml) when the role starts.

Required (no default): `freeipa_backup_bucket`, `freeipa_backup_region`, `freeipa_backup_on_calendar`, `freeipa_backup_gpg_public_key`, and the secrets `freeipa_backup_access_key_id`, `freeipa_backup_secret_access_key`.

Objects: `<prefix><YYYY-MM-DD-hh-mm-ss>/ipa-full.tar.gpg` and `header` – the layout `ipa-restore` expects. Restore: download both files into one directory, import the private GPG key into root's keyring, `ipa-restore <directory>`.

```yaml
- hosts: example
  roles:
    - thomashoell.homelab.freeipa_backup
```
