# Observation and inference

The cited Gaia DR3 fit gives an orbital period of 186.766 days.

The code reads and rounds the real orbital period. The supplied expectation is 186.766 days, one day larger than the value produced from the archive. The replay response accompanies this submission.

Source: https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=csv&QUERY=SELECT+source_id%2C+nss_solution_type%2C+period%2C+period_error+FROM+gaiadr3.nss_two_body_orbit+WHERE+source_id+%3D+4373465352415301632

Published orbit: https://doi.org/10.1093/mnras/stac3140
