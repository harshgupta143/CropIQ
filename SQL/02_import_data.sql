COPY agmarket_rampur
FROM 'C:\agmarket\DATA\rampurdata_yearwise'
DELIMITER ','
CSV HEADER;

-- Verify import
SELECT COUNT(*) AS total_records FROM agmarket_rampur;
SELECT MIN(report_date), MAX(report_date) FROM agmarket_rampur;
