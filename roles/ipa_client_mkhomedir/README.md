# ipa_client_mkhomedir

Home directories for IPA users on first login.

On Debian also: pam_mkhomedir via pam-auth-update, and the SSSD responder socket units off – the responders
run from `services =` in sssd.conf (as written by ipa-client-install), the sockets would fail next to them.

All platforms: with SSSD >= 2.10 (`/usr/bin/sss_ssh_knownhosts` present) `/etc/ssh/ssh_config.d/04-ipa.conf` is
rewritten to `KnownHostsCommand /usr/bin/sss_ssh_knownhosts %H` while it still uses the deprecated
`sss_ssh_knownhostsproxy` (outgoing SSH breaks with it) – otherwise left alone.

Platforms: Debian, EL, Fedora.

Variables: [`defaults/main.yml`](defaults/main.yml) (with comments), validated by [`meta/argument_specs.yml`](meta/argument_specs.yml) when the role starts.

```yaml
- hosts: example
  roles:
    - thomashoell.homelab.ipa_client_mkhomedir
```
