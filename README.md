# DataProject1Ds2022: Bike Sharing ETL Pipeline

Containerized ETL pipeline that cleans daily bike-rental counts and saves total rentals per month.

## Data source
UCI Bike Sharing Dataset, `day.csv` (Capital Bikeshare, 2011–2012). The fixed sample `data/day_sample.csv` has 12 real rows plus a duplicate, a blank count, and a negative count for testing.

## Architecture
![Architecture](assets/architecture.png)

## Commands
```bash
# Build
docker build -t dataproject1ds2022 .

# Run pipeline
docker run --rm -v "$(pwd)/output:/app/output" dataproject1ds2022

# Run tests
docker run --rm dataproject1ds2022 pytest -v
```

## Configuration
None required.

## Output
`output/monthly_rentals.csv` on the host (persists after the container exits). Expected result (`expected/monthly_rentals.csv`):

| year_month | total_rentals |
|---|---|
| 2011-01 | 4697 |
| 2011-02 | 6144 |
| 2011-03 | 7614 |

## Credits
Data: Fanaee-T, H. (2013). *Bike Sharing*. UCI Machine Learning Repository. https://doi.org/10.24432/C5W894
