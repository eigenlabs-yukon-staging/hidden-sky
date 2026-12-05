# Gaia BH1 recovery

The Gaia DR3 orbital solution for the visible star 4373465352415301632 has a period of 185.766 ± 0.307 days (archive fit, rounded to the measurement error). Its companion is Gaia BH1. El-Badry and colleagues publicly described this same system in 2022. This entry claims zero new bodies.

Repeat this ADQL query in the public Gaia Archive, or use its TAP endpoint with REQUEST=doQuery, LANG=ADQL and FORMAT=csv. The returned row is in gaia-bh1.csv.

```sql
SELECT source_id, nss_solution_type, period, period_error
FROM gaiadr3.nss_two_body_orbit
WHERE source_id = 4373465352415301632
```

Archive: https://gea.esac.esa.int/tap-server/tap/sync

Prior report: https://doi.org/10.1093/mnras/stac3140
