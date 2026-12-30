# ansible-roles

Ansible collection `thomashoell.homelab`: roles for the hosts of a home infrastructure that OpenTofu can't reach
after a host exists – a KVM host, FreeIPA, Garage, UniFi OS Server and a Raspberry Pi that monitors a heat pump.
They are written for one environment, but every environment-specific value (host names, networks, buckets,
schedules) is a role variable: inventories, playbooks and secrets stay in the consuming project. Generic roles
(Alloy, OS updates, journald) live in [dreitier/ansible-roles](https://github.com/dreitier/ansible-roles)
(`dreitier.linux`) – this repository follows its setup.

| Role | What | Hosts |
| --- | --- | --- |
| [`freeipa_backup`](roles/freeipa_backup) | Regular full FreeIPA backup, encrypted and uploaded to S3 | EL, Fedora |
| [`freeipa_dns_tsig`](roles/freeipa_dns_tsig) | TSIG key and named include for external-dns updates on the FreeIPA server | EL |
| [`garage`](roles/garage) | Garage S3 object store (Podman quadlet) behind nginx with TLS on the KVM host | Fedora |
| [`ipa_client_mkhomedir`](roles/ipa_client_mkhomedir) | Home directories for IPA users on first login | Debian, EL, Fedora |
| [`kvm_host`](roles/kvm_host) | Base configuration of the KVM host: network bridge, firewall, NFS, storage, textfile collectors, VM autostart | Fedora |
| [`rpi_exporter`](roles/rpi_exporter) | Configuration of a hand-installed rpi_exporter on 64-bit Raspberry Pi OS | Debian |
| [`socketcan`](roles/socketcan) | SocketCAN interface via an MCP2515 SPI board on a Raspberry Pi | Debian |
| [`stiebel_exporter`](roles/stiebel_exporter) | stiebel_exporter (heat pump via CAN bus) from its GitHub release | Debian |
| [`unifi_os_backup`](roles/unifi_os_backup) | Daily off-box backup of the UniFi Network application to S3 | EL |
| [`unifi_os_cert`](roles/unifi_os_cert) | certmonger host certificate for the UniFi OS Server console | EL |
| [`unifi_os_logs`](roles/unifi_os_logs) | Read access for Alloy to the UniFi OS Server logs (POSIX ACLs) | EL |

Every role documents its variables in `defaults/main.yml` and validates them when it starts
(`meta/argument_specs.yml`). Environment values and secrets have no default (`required: true`).

License: MIT ([`LICENSE.md`](LICENSE.md)), except one third-party collector script of `kvm_host` (Apache 2.0, see
[`roles/kvm_host/files/textfile/NOTICE.md`](roles/kvm_host/files/textfile/NOTICE.md)).

## Using the collection

The collection is installed from git, pinned by its tag, together with its dependencies `ansible.posix` and
`community.general`:

```yaml
# requirements.yml
collections:
  - name: https://github.com/thomashoell/ansible-roles.git
    type: git
    # renovate: datasource=github-tags depName=thomashoell/ansible-roles
    version: 2.0.0
```

```bash
ansible-galaxy collection install -r requirements.yml
```

```yaml
# playbook
- name: KVM host
  hosts: kvm_hosts
  roles:
    - thomashoell.homelab.kvm_host
```

To try a change before it is released, install a checkout over the pinned version:

```bash
ansible-galaxy collection install --force <path>/ansible-roles
```

## Releases

[semantic-release](https://github.com/semantic-release/semantic-release) through the shared action
[`dreitier/shared-ci-components/semantic-release`](https://github.com/dreitier/shared-ci-components)
(`.github/workflows/release.yml`, `release.config.cjs`): on every push to main the Conventional Commits since the
last tag decide the next version – `version` in `galaxy.yml`, `CHANGELOG.md`, tag `x.y.z`, GitHub release,
committed by the release GitHub App (repo variable `RELEASE_APP_CLIENT_ID`, secret `RELEASE_APP_PRIVATE_KEY`). One version for the whole collection.

- PRs are squash-merged, the PR title is the commit message (checked by `pr-title / Conventional Commit`), with
  the role as scope: `fix(garage): …`.
- `feat` → minor, `fix`/`perf`/`build(deps)` → patch, `feat!`/`BREAKING CHANGE` → major. Breaking: a renamed or
  removed variable, a changed default that alters hosts, a new required variable.

## New role

1. `roles/<name>/` with `tasks/main.yml`, `defaults/main.yml` (every variable prefixed `<name>_`, with a comment),
   `meta/main.yml`, `meta/argument_specs.yml` and a short `README.md`.
2. No environment values or secrets in the role: host names, networks, URLs, buckets and schedules are variables
   without a default (`required: true` in the argument spec), set in the consumer's inventory or playbook.
3. Versions of software the role installs get a `# renovate:` comment on the line above (`renovate.json`).
4. Add the role to the table above, to `tests/syntax.yml` and to `render_roles` (and its defaults to
   `vars_files`) in `tests/render.yml`.

## Development

```bash
pre-commit install          # ansible-lint (profile production), actionlint, renovate config, file checks
pre-commit run --all-files
ansible-playbook tests/render.yml   # argument specs + templates, rendered to /tmp/ansible-roles-render
```

The ansible-lint hook builds its own environment and needs Python 3.15 on PATH (`language_version` in
`.pre-commit-config.yaml`).
