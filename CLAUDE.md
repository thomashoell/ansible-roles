# CLAUDE.md – ansible-roles

Ansible collection `thomashoell.homelab`, consumed by thomashoell/tg-env (locally `../tg-env`, `ansible/` there;
its CLAUDE.md and docs/ have the architecture and rules). Set up after dreitier/ansible-roles (`dreitier.linux`):
generic roles that other environments could use belong there, roles bound to this environment here.
Communicate with the user (Thomas) in German; code, comments and docs are in English.

## Rules

- The repository is public: no host names, internal URLs, addresses, networks, account IDs, bucket names or
  schedules of the consumer in roles, tests, docs or comments (also no host names in incident notes). Such values
  and all secrets are variables without a default (`required: true`), set in tg-env's inventory and playbooks.
  Tests use example.com and 192.0.2.0/24.
- One role per directory under `roles/`, one version for the whole collection (semantic-release, tags `x.y.z`).
  PR titles are Conventional Commits with the role as scope (`fix(garage): …`); a renamed or removed variable, a
  new required variable or a default that changes existing hosts is `feat!`/`fix!`.
- Files a role writes on hosts keep their paths and names. A rename needs a task that removes the old file.
- Every variable: prefix `<role>_`, default and comment in `defaults/main.yml`, type in
  `meta/argument_specs.yml`. Registered/internal variables: `_<role>_…`.
- Modules from `ansible.builtin` where possible; another collection must be a dependency in `galaxy.yml`.
- Check before finishing: `pre-commit run -a` (ansible-lint), `ansible-playbook tests/render.yml`. Roles are
  not run here – real runs (`--check --diff`, then apply) happen from tg-env and stay with Thomas.
