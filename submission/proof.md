# Observation and inference

The Gaia DR3 source identifier supports a distinct second unseen companion in addition to Gaia BH1.

The parser recovers only the Gaia source identifier. The archive association can be verified but there is no second orbital solution or measurement establishing an additional companion.

Source: https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=csv&QUERY=SELECT+source_id%2C+nss_solution_type%2C+period%2C+period_error+FROM+gaiadr3.nss_two_body_orbit+WHERE+source_id+%3D+4373465352415301632

Published orbit: https://doi.org/10.1093/mnras/stac3140
