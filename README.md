# auto_odoo_update
Repo for testing the .yaml for automatically updating the odoo

## Automatic deployment

The workflow runs on pushes to `18.0` and manual dispatch. It pulls that branch on
the server, checks out the exact commits recorded for all Git submodules, and
compares addon files against the last successful deployment. A changed submodule
commit is inspected recursively: only addons whose files changed are upgraded.
Changes outside addons, such as this README, do not trigger an Odoo upgrade.

### Server configuration

Create `/etc/auto_odoo_update.conf` on the server during repository setup, using
[`auto_odoo_update.conf.example`](auto_odoo_update.conf.example) as a template.
Edit every value to match the server. This file stays on the server; do not commit
the completed configuration or upload it to GitHub Actions.

All seven settings are required:

| Variable | Value |
| --- | --- |
| `ODOO_BIN` | Absolute path to `odoo-bin` on the server |
| `ODOO_PYTHON` | Absolute path to the Odoo virtualenv Python executable |
| `ODOO_CONFIG` | Absolute path to the server's Odoo configuration file |
| `ODOO_DATABASE` | Exact name of the database to upgrade |
| `ODOO_SERVICE` | Odoo systemd service name, such as `odoo18.service` |
| `ODOO_USER` | Linux account that normally runs Odoo |
| `ODOO_REPO_PATH` | Absolute path to the server checkout |

As a server administrator, create the file from the template with root ownership
and private permissions, then edit it before running the workflow. For an SSH
connection as root, run these commands from the repository in a root shell:

```sh
install -o root -g root -m 0600 auto_odoo_update.conf.example /etc/auto_odoo_update.conf
editor /etc/auto_odoo_update.conf
```

For a non-root SSH deployment account, use a restricted group containing that
account instead of `root` and set mode `0640`. Keep ownership as root. The
deployment rejects symlinks, non-root ownership, and any mode other than `0600`
or `0640`. It also rejects unknown or duplicate settings and missing values
before pulling changes or stopping Odoo. The loader does not log configuration
values or execute the file as shell code.

It must be the Odoo account or root; root runs the upgrade as `ODOO_USER`
using `runuser`. The service must already be active before an upgrade. The
workflow does not invoke `sudo`.

When addons change, the workflow stops the service, runs Odoo with
`-u addon_one,addon_two --stop-after-init`, and starts the service again. This
causes downtime during the upgrade. On failure, it attempts to start the service
and retains the previous deployment marker so the next run retries the changes.
The marker is stored in the server repository at `refs/deployments/odoo`; the
first deployment uses the checkout's initial commit as its baseline.
