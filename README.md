# auto_odoo_update
Repositorium for testing the .yaml for automatically updating the odoo
# push test

## Empty Odoo 18 module

`auto_odoo_update/` contains a minimal installable addon with no models, views, or data.

To install it, add this repository directory to Odoo's `addons_path`, restart Odoo,
and update the Apps list in developer mode. Remove the default Apps filter, search
for **Auto Odoo Update**, and install it.
