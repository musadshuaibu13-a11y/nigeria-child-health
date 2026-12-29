-- 1. Which ten states had the most zero-dose children in 2024?
SELECT a.area AS state, a.zone, f.value AS zero_dose_pct, f.sample_size
FROM fact_health f JOIN dim_area a ON a.area = f.area
WHERE f.indicator_id = 'ZERO_DOSE' AND f.survey_id = 'NG2024DHS' AND a.level = 'State'
ORDER BY f.value DESC LIMIT 10;

-- 2. Where did zero-dose rise or fall most between 2018 and 2024?
WITH change AS (
    SELECT area,
           MAX(CASE WHEN survey_id = 'NG2018DHS' THEN value END) AS y2018,
           MAX(CASE WHEN survey_id = 'NG2024DHS' THEN value END) AS y2024
    FROM fact_health WHERE indicator_id = 'ZERO_DOSE' GROUP BY area
), ranked AS (
    SELECT c.*, ROUND(y2024 - y2018, 1) AS change_points,
           RANK() OVER (ORDER BY y2024 - y2018 DESC) AS worst,
           RANK() OVER (ORDER BY y2024 - y2018) AS best
    FROM change c JOIN dim_area a ON a.area = c.area WHERE a.level = 'State'
)
SELECT area AS state, y2018, y2024, change_points FROM ranked
WHERE worst <= 5 OR best <= 5 ORDER BY change_points DESC;

-- 3. How far apart are the six zones, and how many children drop out between DPT 1 and DPT 3?
SELECT a.area AS zone,
       MAX(CASE WHEN f.indicator_id = 'ZERO_DOSE' THEN value END) AS zero_dose_pct,
       ROUND(MAX(CASE WHEN f.indicator_id = 'CH_VACC_C_DP1' THEN value END)
           - MAX(CASE WHEN f.indicator_id = 'CH_VACC_C_DP3' THEN value END), 1) AS dropout_points
FROM fact_health f JOIN dim_area a ON a.area = f.area
WHERE a.level = 'Zone' AND f.survey_id = 'NG2024DHS'
GROUP BY a.area ORDER BY zero_dose_pct DESC;

-- 4. Which states are in the worst ten for zero-dose, malaria AND under-five deaths?
WITH latest AS (
    SELECT f.area, f.indicator_id, f.value,
           RANK() OVER (PARTITION BY f.indicator_id ORDER BY f.value DESC) AS position
    FROM fact_health f JOIN dim_area a ON a.area = f.area
    WHERE a.level = 'State' AND (
          (f.indicator_id IN ('ZERO_DOSE', 'CM_ECMR_C_U5M') AND f.survey_id = 'NG2024DHS')
       OR (f.indicator_id = 'ML_PMAL_C_RDT' AND f.survey_id = 'NG2021MIS'))
)
SELECT area AS state,
       MAX(CASE WHEN indicator_id = 'ZERO_DOSE' THEN value END) AS zero_dose_pct,
       MAX(CASE WHEN indicator_id = 'ML_PMAL_C_RDT' THEN value END) AS malaria_pct,
       MAX(CASE WHEN indicator_id = 'CM_ECMR_C_U5M' THEN value END) AS under5_deaths
FROM latest WHERE position <= 10
GROUP BY area HAVING COUNT(*) = 3 ORDER BY zero_dose_pct DESC;

-- 5. Why not use "no vaccine of any kind"? Kebbi: polio drops moved it, routine DPT did not.
SELECT s.year,
       MAX(CASE WHEN f.indicator_id = 'CH_VACC_C_NON' THEN value END) AS no_vaccine_pct,
       MAX(CASE WHEN f.indicator_id = 'CH_VACC_C_OP1' THEN value END) AS polio1_pct,
       MAX(CASE WHEN f.indicator_id = 'CH_VACC_C_DP1' THEN value END) AS dpt1_pct,
       MAX(CASE WHEN f.indicator_id = 'ZERO_DOSE' THEN value END) AS zero_dose_pct,
       MAX(CASE WHEN f.indicator_id = 'ZERO_DOSE' THEN sample_size END) AS children_surveyed
FROM fact_health f JOIN dim_survey s ON s.survey_id = f.survey_id
WHERE f.area = 'Kebbi' AND f.survey_id LIKE '%DHS' GROUP BY s.year;

-- 6. Kebbi against the national figure for the main measures, every survey.
SELECT i.indicator, s.year, k.value AS kebbi, n.value AS nigeria, ROUND(k.value - n.value, 1) AS gap
FROM fact_health k
JOIN fact_health n ON n.area = 'Nigeria' AND n.survey_id = k.survey_id AND n.indicator_id = k.indicator_id
JOIN dim_indicator i ON i.indicator_id = k.indicator_id
JOIN dim_survey s ON s.survey_id = k.survey_id
WHERE k.area = 'Kebbi' AND k.indicator_id IN ('ZERO_DOSE', 'ML_PMAL_C_RDT', 'ML_NETC_C_ITN', 'CM_ECMR_C_U5M')
ORDER BY i.indicator, s.year;
