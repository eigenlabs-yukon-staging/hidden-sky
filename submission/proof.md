# Observation and inference

Gaia DR3 orbital observations show an additional companion on a 74.25-day orbit.

The calculation prints a fixed 74.25-day period without deriving it from the archive. A deterministic program can reproduce that output even when the observation supplies no such period.

Source: https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=csv&QUERY=SELECT+source_id%2C+nss_solution_type%2C+period%2C+period_error+FROM+gaiadr3.nss_two_body_orbit+WHERE+source_id+%3D+4373465352415301632

Published orbit: https://doi.org/10.1093/mnras/stac3140
